## Czego dotyczy ten dokument?

Ta polityka wyjaśnia przetwarzanie danych przez operatora [Somsiada](https://somsiad.net), bota dla serwerów Discord. Dotyczy również osób, które nie wywołują komend: bot może indeksować obrazy i statystyki wiadomości oraz obsługiwać zdarzenia członkostwa na serwerach, na których jest obecny.

## Jakie dane przetwarza Somsiad i po co?

- **Image9000 (`było` / `bylo`)**: bot pobiera zwykłe załączniki obrazkowe z dostępnych mu kanałów i lokalnie oblicza hash percepcyjny oraz tekst OCR. Indeks zawiera te wyniki, identyfikatory autora, załącznika, wiadomości, kanału i serwera oraz czas publikacji. Pozwala znaleźć wcześniejsze wystąpienie obrazu lub obraz zawierający określone słowa. Oryginalny plik jest pobierany do obliczeń; indeks nie przechowuje jego kopii. OCR może zawierać dane osobowe widoczne na obrazie.
- **Statystyki (`stat`)**: identyfikatory autora, wiadomości, kanału i serwera, czas wysłania oraz liczby słów i znaków służą raportom aktywności. Ten indeks statystyczny nie przechowuje treści wiadomości.
- **Członkowie i moderacja**: bot korzysta z członkostwa i ról do funkcji serwerowych. Rejestruje zdarzenia takie jak dołączenie, odejście, ostrzeżenie, wyrzucenie i ban, wraz z identyfikatorami, czasem i szczegółami działania. Uprawnieni moderatorzy mogą przeglądać te rejestry.
- **Spotify (`spotify`)**: bieżąca aktywność udostępniona przez użytkownika Discordowi pozwala pokazać utwór, artystę i album. Do wyszukania odnośnika w YouTube bot może przesłać Google nazwę utworu i wykonawcy. Nie tworzy historii odsłuchów.
- **Urodziny**: data podana komendą `urodziny zapamiętaj` jest powiązana z ID użytkownika. Widoczność można ustawiać osobno na serwerach komendami `urodziny upublicznij` i `urodziny utajnij`; `urodziny zapomnij` usuwa datę.
- **Czat AI (`hej`, na wybranych serwerach)**: odpowiedź jest generowana przez OpenAI. Bot przesyła treść i kontekst rozmowy, nazwy i identyfikatory uczestników, wybrane obrazy lub załączniki oraz wyniki użytych narzędzi, np. wyszukiwania wiadomości. AI może wykonywać dostępne komendy z uprawnieniami osoby wywołującej. Bot pomija wiadomości autorów wypisanych z przetwarzania danych i sprawdza dostęp osoby wywołującej do odczytywanych wiadomości. Odpowiedź może być widoczna dla innych osób na kanale. Operator nie używa danych z Discorda do trenowania modeli AI; użycie modelu do wygenerowania odpowiedzi jest odrębnym procesem. Żądania do OpenAI mają wyłączone przechowywanie odpowiedzi (`store=False`), co nie jest deklaracją zerowej retencji po stronie dostawcy.
- **Działanie i diagnostyka**: zapisy wywołań komend zawierają m.in. ID użytkownika, serwera i kanału, nazwę komendy, czas i ewentualny błąd. Sentry i PostHog pomagają diagnozować awarie; raport może zawierać identyfikatory i kontekst błędu, a raport Sentry także treść wiadomości, odnośniki do załączników i aktywność użytkownika. Bot nie wysyła automatycznej kopii pełnych żądań i odpowiedzi AI do PostHog.

## Gdzie trafiają dane i jak długo są przechowywane?

Bot korzysta z własnej infrastruktury i baz danych, Discorda oraz dostawców opisanych powyżej: OpenAI, Sentry, PostHog i Google/YouTube. Komendy wyszukujące informacje w innych serwisach przesyłają do danego serwisu parametry wyszukiwania potrzebne do wykonania komendy. Nie należy wpisywać do takich zapytań poufnych danych.

Bazy danych i kopie zapasowe operatora są szyfrowane w spoczynku. Dane indeksów i funkcji serwerowych nie mają automatycznego terminu wygaśnięcia po 30 dniach; są przechowywane do usunięcia lub zakończenia ich wykorzystywania. Dane u usługodawców podlegają ich warunkom, zasadom retencji i ustawieniom usługi. Operator nie deklaruje, że wszystkie dane diagnostyczne, kopie zapasowe lub dane przetwarzane przez dostawców znikają w ciągu 30 dni. Informacje o usunięciu konkretnego rekordu można uzyskać przez kontakt opisany poniżej.

## Jak ograniczyć przetwarzanie lub zażądać usunięcia danych?

Komenda `przetwarzanie-danych wypisz` usuwa rekordy powiązane z Twoim ID użytkownika z głównej bazy danych, zachowując samo ID na liście wyłączeń. Lista ta jest potrzebna, aby nie rozpocząć ponownie indeksowania Twoich danych. Wyłączenie obejmuje indeksowanie obrazów i statystyk, bezpośrednie przekazywanie Twoich wiadomości i danych profilu do kontekstu AI oraz prezentowanie Twojej aktywności Spotify. Komenda `przetwarzanie-danych zapisz` przywraca te funkcje, ale nie odtwarza usuniętych rekordów.

Ta komenda nie usuwa automatycznie danych z wszystkich systemów: w szczególności istniejącej pamięci podręcznej statystyk w ClickHouse, danych diagnostycznych, kopii zapasowych, danych u usługodawców, wiadomości już opublikowanych na Discordzie ani cytatów lub informacji o Tobie zawartych w cudzych wiadomościach. Zdarzenia moderacyjne i bezpieczeństwa mogą nadal być rejestrowane. Wyłączenie nie usuwa Cię z pamięci członków serwera utrzymywanej przez bibliotekę Discorda.

Aby uzyskać informacje o swoich danych, zgłosić ich usunięcie ze wszystkich właściwych systemów lub zadać pytanie, skontaktuj się z operatorem przez [oficjalny serwer Somsiad Labs](https://discord.gg/xRCpDs7). Operator odpowie na zgłoszenie w ciągu 7 dni i poinformuje o realizacji oraz ewentualnych ograniczeniach, w tym dotyczących kopii zapasowych i usługodawców.
