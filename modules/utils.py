import os
import sys

def validate_lua_file_path(file_path: str) -> bool:
    if not file_path:
        print("Błąd: Nie podano ścieżki do pliku!")
        return False
    
    if not file_path.endswith('.lua'):
        print("Błąd: Plik musi mieć rozszerzenie .lua!")
        return False
        
    if not os.path.exists(file_path):
        print("Błąd: Plik nie istnieje!")
        return False
        
    return True

def get_file_path_from_args() -> str:
    if len(sys.argv) < 2:
        print("Błąd: Nie podano ścieżki do pliku!")
        print("Użycie: python encrypter.py <ścieżka_do_pliku.lua>")
        sys.exit(1)
    return sys.argv[1]

def write_obfuscated_file(original_file_path: str, key: str, obfuscated_content: str) -> str:
    base_name = os.path.splitext(os.path.basename(original_file_path))[0]
    key_filename = f"{base_name}-{key}.lua"
    key_file_path = os.path.join(os.path.dirname(original_file_path), key_filename)

    if os.path.exists(key_file_path):
        overwrite = input("Czy chcesz go nadpisać? (t/n): ").strip().lower()
        if overwrite != 't':
            sys.exit(0)

    with open(key_file_path, 'w', encoding='utf-8') as f:
        f.write(obfuscated_content)

    return key_file_path
