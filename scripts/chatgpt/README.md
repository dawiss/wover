# Wover + ChatGPT na macOS

Wymagany jest Python 3.9+ i aktualny Codex CLI zalogowany przez ChatGPT. Program sprawdza najpierw CLI z aplikacji ChatGPT w katalogu Aplikacje, następnie instalację z PATH. Starsza wersja CLI może nie obsługiwać wymaganych flag. Integracja używa limitu planu ChatGPT. Jeśli CLI zgłasza logowanie kluczem API, program odmawia tłumaczenia.

## Uruchomienie

Z głównego folderu projektu wykonaj bez sudo

~~~sh
python3 scripts/chatgpt/install.py --test
python3 scripts/chatgpt/install.py
~~~

Pierwsza komenda wysyła testowe zdanie o logach do Codex. Oczekiwany wynik zawiera polskie tłumaczenie oraz hasło „tamper with”. Druga komenda instaluje niewielki program w ~/Library/Application Support/Wover-ChatGPT i rejestruje go w katalogach NativeMessagingHosts przeglądarek Zen i Mozilla. Używa standardowego wejścia i wyjścia, uruchamia się na żądanie i nie nasłuchuje na porcie.

1. Wyłącz na czas próby oryginalny dodatek Wover, jeśli jest aktywny. Ten fork ma osobny magazyn danych. Możesz przenieść słowa przez kopię JSON.
2. W Zen otwórz **about:debugging#/runtime/this-firefox**, wybierz **Wczytaj tymczasowy dodatek** i wskaż **manifest.json** pokazany w Finderze. Możesz też wskazać XPI z katalogu dist, jeśli jest dostępny.
3. W **Settings → Translation** ustaw **Translate into → Polish** i **Translation service → ChatGPT (Codex CLI)**. Domyślna usługa oryginalnego Wover to Google z MyMemory.
4. Odśwież otwartą stronę internetową. Zaznacz zdanie, najedź na zaznaczenie i przytrzymaj **Ctrl**. Alternatywnie wskaż słowo z Ctrl i wybierz **Translate the whole sentence**. Skrót można zmienić w **Looking up words**.
5. Przy zdaniu „The attacker tampered with the logs.” kliknij ☆ obok „tamper with”. W słowniku powstanie tylko wybrane hasło. Zdanie i tłumaczenie znajdziesz jako przykład. Jeśli brakuje słowa, kliknij je w oryginale. Jeśli chcesz zapisać zwrot, zaznacz dłuższe zdanie, w którym on występuje.

Widok zdania nie pozwala dodać całego wielowyrazowego zaznaczenia. Dodatkowy przykład nie zeruje harmonogramu powtórek. Zachowywany jest pierwszy przykład i do 30 kolejnych. Przed usunięciem dodatku zrób kopię JSON. Po restarcie Zen ponownie wczytaj tymczasowy dodatek. Strony wewnętrzne przeglądarki i wbudowany czytnik PDF nie obsługują skryptu Wover.

## Dane i diagnostyka

Po wybraniu ChatGPT zapytania o słowa, zaznaczenia i ponowne tłumaczenia listy korzystają z Codex. Przytrzymanie Ctrl podczas przesuwania kursora może powodować kolejne zapytania. Aby to ograniczyć, wyłącz wywołanie przez przytrzymanie i wybierz własny skrót w ustawieniach. Unikaj wysyłania poufnych tekstów. Kliknięcie pominiętego słowa wysyła ponownie zdanie wraz ze wskazanym słowem. Klient przekazuje do modelu tekst oraz oznaczenia języków. Tytuł i adres strony są częścią lokalnego przykładu. Standardowe wyszukiwanie definicji i odmian wciąż może wysyłać pojedyncze hasła do usług Wover.

Gdy dodatek nie widzi programu, ponownie wykonaj instalację na tym samym koncie użytkownika. Przy błędach tłumaczenia sprawdź wynik polecenia z opcją --test i logowanie przez ChatGPT. Usunięcie programu pomocniczego nie kasuje słownika.

~~~sh
python3 scripts/chatgpt/install.py --remove
~~~

## Testy deweloperskie

Test interfejsu uruchom w środowisku Node z dostępnym modułem jsdom. Testy korzystają z symulowanych odpowiedzi, bez łączenia się z kontem.

~~~sh
python3 -B scripts/chatgpt/test_host.py
node scripts/chatgpt/test_extension.cjs
bash scripts/build.sh
~~~
