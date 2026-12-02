"""Regression tests for opt-out persistence and AI/presence disclosure boundaries.

Uses an isolated SQLite database and fake Discord objects; no external API calls.
"""

# ruff: noqa: E402 -- test configuration must precede application imports

import datetime as dt
import os
import unittest
from types import SimpleNamespace as NS
from unittest.mock import AsyncMock, Mock, patch

for key, value in {
    'DISCORD_TOKEN': 'test',
    'DATABASE_URL': 'sqlite://',
    'REDIS_URL': 'redis://localhost:6379',
    'CLICKHOUSE_URL': 'http://localhost',
    'CLICKHOUSE_USER': 'test',
    'CLICKHOUSE_PASSWORD': 'test',
    'OPENAI_API_KEY': 'test',
}.items():
    os.environ.setdefault(key, value)

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

import data
from core import DataProcessingOptOut, is_user_opted_out_of_data_processing
from plugins.birthday import BirthdayPublicnessLink, BornPerson
from plugins.chat import Chat
from plugins.data_processing import DataProcessing
from plugins.spotify import Spotify
from somsiad import Somsiad


class PrivacyTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.engine = create_engine('sqlite://')
        for model in (data.Server, DataProcessingOptOut, BornPerson, BirthdayPublicnessLink):
            model.__table__.create(self.engine)
        self.session_patch = patch.object(data, 'Session', sessionmaker(bind=self.engine))
        self.session_patch.start()
        self.registry_patch = patch.object(data, 'USER_RELATED_MODELS', [DataProcessingOptOut, BornPerson])
        self.registry_patch.start()
        is_user_opted_out_of_data_processing.cache_clear()
        self.bot = Mock(send=AsyncMock(), get_prefix=AsyncMock(return_value=['!']))
        self.chat = Chat(self.bot)
        self.author = NS(id=1)
        self.guild = NS(id=10, me=NS(id=99))
        self.channel = NS(name='test', permissions_for=lambda _: NS(view_channel=True, read_message_history=True))
        self.ctx = NS(author=self.author, guild=self.guild, channel=self.channel)

    def tearDown(self):
        self.registry_patch.stop()
        self.session_patch.stop()
        is_user_opted_out_of_data_processing.cache_clear()
        self.engine.dispose()

    def exclude(self, user_id):
        with data.session(commit=True) as session:
            session.add(DataProcessingOptOut(user_id=user_id))
        is_user_opted_out_of_data_processing.cache_clear()

    def message(self, user_id=2, **overrides):
        values = dict(
            author=NS(id=user_id, display_name='Excluded Person'),
            guild=self.guild,
            channel=self.channel,
            clean_content='private words',
            reference=None,
            attachments=[],
            embeds=[],
            created_at=dt.datetime(2026, 12, 2),
        )
        values.update(overrides)
        return NS(**values)

    async def test_opt_out_keeps_preference_deletes_data_and_invalidates_cache(self):
        with data.session(commit=True) as session:
            session.add(BornPerson(user_id=1, birthday=dt.date(2000, 1, 1)))
            self.assertFalse(is_user_opted_out_of_data_processing(session, 1))
        await DataProcessing.data_processing_opt_out.callback(DataProcessing(self.bot), self.ctx)
        with data.session() as session:
            self.assertTrue(is_user_opted_out_of_data_processing(session, 1))
            self.assertIsNone(session.query(BornPerson).get(1))
        await DataProcessing.data_processing_opt_in.callback(DataProcessing(self.bot), self.ctx)
        with data.session() as session:
            self.assertFalse(is_user_opted_out_of_data_processing(session, 1))

    async def test_opted_out_author_and_attachments_not_serialized(self):
        self.exclude(2)
        msg = self.message(attachments=[NS(url='https://cdn.discordapp.com/private.png')])
        self.assertIsNone(await self.chat.message_to_text(self.ctx, msg))
        self.assertFalse(getattr(self.ctx, '_ai_allowed_attachment_urls', set()))

    async def test_opted_out_reply_author_not_quoted(self):
        self.exclude(2)
        msg = self.message(3, clean_content='ordinary text', reference=NS(cached_message=self.message()))
        self.assertEqual(await self.chat.message_to_text(self.ctx, msg, for_tool=True), 'ordinary text')

    async def test_unreadable_channel_excluded(self):
        hidden = NS(permissions_for=lambda _: NS(view_channel=False, read_message_history=True))
        self.assertIsNone(await self.chat.message_to_text(self.ctx, self.message(channel=hidden)))
        self.assertIsNone(await self.chat.message_to_text(self.ctx, self.message(guild=NS(id=11))))

    async def test_empty_search_does_not_reveal_filtered_author(self):
        self.exclude(2)

        async def history(**kwargs):
            yield self.message()

        self.channel.history = history
        result = await self.chat._tool_search_messages(self.ctx, [], {'query': ''})
        self.assertNotIn('Excluded Person', result)
        self.assertNotIn('private words', result)

    async def test_unknown_attachment_does_not_make_http_request(self):
        result = await self.chat._tool_read_attachment(self.ctx, [], {'url': 'https://cdn.discordapp.com/private.png'})
        self.assertIn('nie pochodzi', result)
        self.bot.session.get.assert_not_called()

    async def test_allowed_message_registers_attachment(self):
        url = 'https://cdn.discordapp.com/allowed.png'
        msg = self.message(attachments=[NS(url=url, filename='allowed.png', size=12, content_type='image/png')])
        self.assertIn(url, await self.chat.message_to_text(self.ctx, msg, for_tool=True))
        self.assertIn(url, self.ctx._ai_allowed_attachment_urls)

    async def test_member_tools_exclude_opted_out_member(self):
        self.exclude(2)
        member = NS(id=2)
        self.guild.members = [member]
        self.assertEqual(await self.chat._tool_list_members(self.ctx, [], {}), 'Liczba członków: 0\n')
        with patch.object(self.chat, '_resolve_member', return_value=member):
            self.assertIn('wyłączone', await self.chat._tool_get_user_info(self.ctx, [], {'user_id': '2'}))

    async def test_spotify_does_not_read_opted_out_activity(self):
        self.exclude(2)
        # No activities attribute: accessing it would fail this test.
        await Spotify.spotify.callback(Spotify(self.bot), self.ctx, NS(id=2))
        self.bot.send.assert_awaited_once()
        self.bot.youtube_client.search.assert_not_called()

    async def test_error_reporting_does_not_transmit_opted_out_context(self):
        self.exclude(1)
        with patch('somsiad.sentry_sdk.capture_exception') as sentry, patch(
            'somsiad.posthog.capture_exception'
        ) as posthog:
            Somsiad.register_error(self.bot, 'on_command_error', ValueError('secret'), self.ctx)
            sentry.assert_not_called()
            posthog.assert_not_called()


if __name__ == '__main__':
    unittest.main()
