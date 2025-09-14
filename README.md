# 🇵🇱 Projekt: Lua Obfuscator — prosty obfuskator plików .lua z walidacją składni
# 🇺🇸 Project: Lua Obfuscator — simple .lua file obfuscator with syntax validation

1. 🇵🇱 PL

    ## Zawartość repozytorium

    `encrypter.py` — punkt wejścia (CLI). Waliduje plik, generuje klucz, uruchamia obfuskację i zapisuje wynik.

    `modules/keygen.py` — funkcja generate_key() generująca losowy klucz (np. 8 znaków).

    `modules/minification.py` — funkcja minify_lua(content, ...) do minifikacji kodu Lua.

    `modules/obfuscation.py` — funkcja obfuscate_lua_file_content(content, key) — główna logika obfuskacji (zamiana stringów, zmiana nazw, **junk blocks** itp.).

    `modules/verify.py` — funkcja **verify_lua_file(path)** — sprawdza poprawność składni pliku .lua ( zwraca True/False i wypisuje błąd, jeżeli wystąpi.

    ## Szybkie użycie (CLI)

    **Obfuskacja z poziomu terminala:**

    ```
    python encrypter.py ścieżka/do/pliku.lua
    ```

    **Przykład:**

    ```
    python encrypter.py scripts/example.lua
    ```

    ## Zachowanie:

    1. `encrypter.py` pobiera ścieżkę z argumentów.

    2. Sprawdza, czy plik istnieje i ma rozszerzenie .lua.

    3. Wywołuje verify_lua_file(path). Jeśli funkcja zwróci False, obfuskacja nie zostanie wykonana.

    4. Jeśli weryfikacja przejdzie — generuje klucz, obfuskuje zawartość i zapisuje nowy plik o nazwie <basename>-<key>.lua w tym samym katalogu (pyta o nadpisanie, jeśli plik już istnieje).

    ## **!** Bezpieczeństwo i ograniczenia **!**

    **Obfuskacja utrudnia odczytanie kodu, ale nie zapewnia pełnego szyfrowania ani ochrony przed analizą dynamiczną.**

    **Heurystyczne transformacje (rename identyfikatorów, zamiany stringów) mogą nie obsłużyć wszystkich dynamicznych wzorców (np. generowanie nazw identifierów w runtime).**

    **Zawsze trzymaj kopię oryginalnego pliku.**

2. 🇺🇸 EN 

    # Repository content

    `encrypter.py` — entry point (CLI). Validates the file, generates a key, runs obfuscation, and saves the output.

    `modules/keygen.py` — function generate_key() generating a random key (e.g., 8 characters).

    `modules/minification.py` — function minify_lua(content, ...) for Lua code minification.

    `modules/obfuscation.py` — function obfuscate_lua_file_content(content, key) — main obfuscation logic (string replacement, identifier renaming, junk blocks, etc.).

    `modules/verify.py` — function verify_lua_file(path) — checks .lua file syntax (returns True/False and prints an error if found).

    # Quick usage (CLI)

    **Run obfuscation from terminal:**
    ```
    python encrypter.py path/to/file.lua
    ```


    **Example:**
    ```
    python encrypter.py scripts/example.lua
    ```

    # Behavior:

    1. `encrypter.py` gets the path from command line arguments.

    2. Checks if the file exists and has .lua extension.

    3. Calls verify_lua_file(path). If the function returns False, obfuscation will not be executed.

    4. If verification passes — generates a key, obfuscates content, and saves a new file named <basename>-<key>.lua in the same directory (asks about overwriting if file already exists).

    # **!** Security and limitations **!**

    **Obfuscation makes the code harder to read but does not provide full encryption or protection against dynamic analysis.**

    **Heuristic transformations (renaming identifiers, string replacements) may not cover all dynamic patterns (e.g., runtime-generated identifiers).**

    **Always keep a copy of the original file.**