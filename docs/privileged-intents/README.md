# Somsiad privileged-intent demonstrations

## Why interactions do not replace the image index

Image9000 answers two questions about images already shared in a server: **“Has this image appeared here before?”** and **“Which earlier image contains these words?”** It computes perceptual hashes and OCR text when ordinary image attachments arrive, before anyone decides to search for them.

| Suggested alternative | What it provides | What remains unavailable |
| --- | --- | --- |
| Slash-command attachment | The image the user wants to search for | Other members' earlier ordinary image attachments, which form the search corpus |
| Message context-menu command | The one message selected by the user | Earlier matching posts the user has not located or selected |
| Mentions and replies with a bot ping | Images deliberately addressed to the app | Ordinary image posts that do not invoke the app |
| DMs | Images sent directly to the app | The server's ordinary image posts |
| Buttons, select menus and modals | Search parameters and explicit submissions | Earlier attachments that were not submitted through an interaction |
| Fetching a message or channel history over REST | Message objects subject to the same Message Content restrictions | Gated attachment fields; REST is not an alternative permission path |

Requiring every original poster to submit every image to the app would create a manually curated image collection. That would not preserve the existing feature of locating earlier ordinary image posts. Changing the later query invocation to a slash command would leave the indexing dependency intact.

This is a request to review the necessity of the implemented image-indexing use case, not a claim that prefix commands themselves justify access. The app's other features and data practices are disclosed separately in the application.

Discord's [alternatives guide](https://docs.discord.com/developers/gateway/you-might-not-need-a-privileged-intent) describes the attachment-field restriction on both Gateway and REST responses and the limited message-context exceptions. [The implementation](../../plugins/imaging.py) separates `Imaging.on_message` (indexing) from `Imaging.robot9000` (querying).

## Live demonstration: 2 December 2026

This controlled demonstration used the **verified production Somsiad app**, not Somsiad X, in Somsiad Labs #piwnica. The developer posted a harmless test card containing the words **ORCHARD LANTERN 4729**. The steps and results below were observed live; the screenshots are unaltered.

1. **02:24 Warsaw time:** post image A as an ordinary attachment, with no bot mention, reply, or command. The words being searched for appear inside the image, not in the message caption.
2. Send `!bylo ORCHARD LANTERN 4729`. Somsiad finds A with **100% text similarity**. This demonstrates that it had extracted and indexed text from the ordinary attachment.
3. **02:25:** upload the same image again as ordinary post B.
4. Send `!bylo`. **At 02:26**, Somsiad returns A as an earlier occurrence, with **100% visual and text similarity**, after comparing against **311 indexed server images**. The result links to the original 02:24 post.

![Ordinary image A followed by successful OCR search](live-ocr-search-2026-12-02.png)

![Later image B followed by successful duplicate detection linking to A](live-duplicate-search-2026-12-02.png)

[Original test card](image9000-review-card.png) · [Original post A in Discord (server access required)](https://discord.com/channels/479458694354960385/517422572615499777/1577495540751409332)

The public screenshots do not require Discord server membership. Reviewers can reproduce the sequence using another distinct test image. Both later queries could use an interaction interface; neither would supply the earlier ordinary attachment A for indexing. The observed result is evidence of the current indexing and search behavior; the explanation of behavior without Message Content follows from Discord's documented attachment restrictions and the linked source code.

## Historical demonstrations

These original screenshots show existing Somsiad features in Discord. The dates below are the dates of the demonstrated conversations; the screenshots were captured in November 2026. They are historical examples, not newly staged demonstrations.

## Message Content: Image9000

![Image9000 finding a previously posted image](image9000-demo.png)

**14 November 2024, Somsiad Labs #piwnica.** The lower response is from the verified **Somsiad** app. It reports one earlier occurrence with 100% visual and text similarity after searching 290 indexed server images. The upper response is from **Somsiad X**, a separate test bot with an eight-image index.

Image9000 indexes image attachments from ordinary server messages using local perceptual hashing and OCR. Later, users can search for earlier occurrences, visually similar images, or words extracted from images. The privileged-intent dependency is access to the ordinary image attachments used to build that index. A slash-command attachment or message context menu can provide a query image, but does not supply the earlier ordinary posts to search against. Prefix-command parsing is not the basis of the request.

Implementation: [`Imaging.on_message` and `Imaging.robot9000`](../../plugins/imaging.py).

## Guild Members: role membership counts

![Somsiad reporting roles and member counts](members-roles.png)

**3 October 2020, Somsiad Labs #testy.** The verified Somsiad app lists server roles and their member counts in response to `!Role`.

This screenshot demonstrates member-aware output. Somsiad also uses the Guild Members intent for automatic member join/leave records; those events are implemented in [`plugins/moderation.py`](../../plugins/moderation.py) and are not shown in this screenshot.

## Guild Presences: Spotify current activity

![Somsiad sharing a member's current Spotify track](presence-spotify.png)

**7 August 2021, Somsiad Labs #testy.** The verified Somsiad app responds to `!spotify` with the member's current track, artist, album, duration and listening links. The current Spotify activity comes from Discord presence updates; changing the command invocation to a slash command would not supply that activity data.

Implementation: [`plugins/spotify.py`](../../plugins/spotify.py).
