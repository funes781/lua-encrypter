import sys
from modules.keygen import generate_key
from modules.obfuscation import obfuscate_lua_file_content
from modules.verify import verify_lua_file
from modules.utils import validate_lua_file_path, get_file_path_from_args, write_obfuscated_file

def main():
    try:
        lua_file_path = get_file_path_from_args()

        if not validate_lua_file_path(lua_file_path):
            sys.exit(1)

        if not verify_lua_file(lua_file_path):
            print("Plik Lua jest niepoprawny – przerwano obfuskację.")
            sys.exit(1)

        key = generate_key()
        print(f"Wygenerowany klucz: {key}")

        with open(lua_file_path, 'r', encoding='utf-8') as f:
            content = f.read()

        obfuscated = obfuscate_lua_file_content(content, key)
        key_file_path = write_obfuscated_file(lua_file_path, key, obfuscated)

    except KeyboardInterrupt:
        print("\nPrzerwano przez użytkownika.")
        sys.exit(1)
    except Exception as e:
        print(f"Wystąpił błąd: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
