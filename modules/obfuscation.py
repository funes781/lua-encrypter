import re
import random
import string
from .minification import minify_lua
from typing import Tuple, Dict

# Patterns
_STRING_PATTERN = re.compile(
    r"(?P<long>\[\[(?:.|\s)*?\]\])|(?P<dq>\"(?:\\.|[^\"])*\")|(?P<sq>'(?:\\.|[^'])*')",
    re.MULTILINE
)
_LOCAL_PATTERN = re.compile(r'\blocal\s+([A-Za-z_]\w*)', re.MULTILINE)
_FUNCTION_PATTERN = re.compile(r'\bfunction\s+([A-Za-z_]\w*)', re.MULTILINE)
_RE_NUMS = re.compile(r'string\.char\s*\(\s*([0-9,\s]+)\s*\)')

_LUA_KEYWORDS = set("""
and break do else elseif end false for function goto if in local nil not or repeat return then true until while
""".split())

def _rand_name(length=12) -> str:
    if length < 1:
        length = 1
    first = random.choice(string.ascii_lowercase)
    rest_chars = string.ascii_lowercase + string.digits
    rest = ''.join(random.choice(rest_chars) for _ in range(length - 1))
    return first + rest

def _rand_name_simple(n=8):
    """Szybki generator prostych nazw (używany w helperze do śmieci)."""
    first = random.choice(string.ascii_lowercase)
    rest = ''.join(random.choice(string.ascii_lowercase + string.digits) for _ in range(max(0, n-1)))
    return first + rest

def _string_to_char_expr(s: str, max_chunk=120) -> str:
    """
    Zamienia string s na wyrażenie string.char(...) ewentualnie złożone z kilku
    chunków sklejonych operatorem .. jeśli string jest bardzo długi.
    max_chunk: maksymalna ilość znaków w jednym wywołaniu string.char
    """
    if s == "":
        return '""'  # pusty string - bezpiecznie zostawić ""
    try:
        decoded = bytes(s, "utf-8").decode("unicode_escape")
    except Exception:
        decoded = s

    b = decoded.encode('utf-8')
    codes = list(b)

    parts = []
    for i in range(0, len(codes), max_chunk):
        chunk = codes[i:i+max_chunk]
        parts.append("string.char(" + ",".join(str(c) for c in chunk) + ")")
    expr = " .. ".join(parts)
    return expr

def _replace_strings_with_charexpr(content: str) -> Tuple[str, Dict[str,str]]:
    """
    Zastępuje każdą występującą sekwencję stringową tokenem i zwraca mapping token->wyrażenie.
    Zwracane też jest content z tokenami wstawionymi.
    """
    replacements = {}
    idx = 0

    def repl(m):
        nonlocal idx
        raw = m.group(0)
        groups = m.groupdict()
        if groups.get('long'):
            inner = raw[2:-2]
        else:
            inner = raw[1:-1]
        token = f"__STR_TOKEN_{idx}__"
        idx += 1
        expr = _string_to_char_expr(inner)
        replacements[token] = expr
        return token

    new_content = _STRING_PATTERN.sub(repl, content)
    return new_content, replacements

def _apply_replacements(content: str, replacements: Dict[str,str]) -> str:
    for token, expr in replacements.items():
        content = content.replace(token, expr)
    return content

def _rename_identifiers(content: str) -> Tuple[str, Dict[str,str]]:
    mapping = {}

    for m in _LOCAL_PATTERN.finditer(content):
        name = m.group(1)
        if name not in _LUA_KEYWORDS and name not in mapping:
            mapping[name] = _rand_name(8)

    for m in _FUNCTION_PATTERN.finditer(content):
        name = m.group(1)
        if name not in _LUA_KEYWORDS and name not in mapping:
            mapping[name] = _rand_name(8)

    for orig in sorted(mapping.keys(), key=lambda s: -len(s)):
        content = re.sub(r'\b' + re.escape(orig) + r'\b', mapping[orig], content)
    return content, mapping

def _wrap_bundle(content: str) -> str:
    wrapper_name = _rand_name(10)
    bundled = f"(function() {content} end)()"
    bundled_one = " ".join(line.strip() for line in bundled.splitlines() if line.strip())
    return bundled_one

def _int_expr(i):
    if random.random() < 0.4:
        a = random.randint(1, 20)
        b = i - a
        return f"({a}+{b})"
    else:
        return str(i)

def _hide_in_junk(expr: str, min_noise=8, max_noise=18, parts=4) -> str:
    m = _RE_NUMS.search(expr)
    if not m:
        return expr

    nums = [int(x.strip()) for x in m.group(1).split(',') if x.strip() != ""]
    if not nums:
        return expr

    total = len(nums)
    parts = max(1, int(parts))
    base = total // parts
    remainder = total % parts
    chunks = []
    idx = 0
    for p in range(parts):
        size = base + (1 if p < remainder else 0)
        chunk = nums[idx: idx + size]
        idx += size
        chunks.append(chunk)

    iife_parts = []
    for chunk in chunks:
        needed = len(chunk)
        noise = random.randint(min_noise, max_noise)
        size = needed + noise
        tbl = [random.randint(1, 255) for _ in range(size)]
        positions = random.sample(range(size), needed)
        for pos, code in zip(positions, chunk):
            tbl[pos] = code

        tbl_name = _rand_name_simple(10)
        out_name = _rand_name_simple(9)
        idx_name = _rand_name_simple(7)
        df_name = _rand_name_simple(8)

        accesses = []
        for pos in positions:
            idxv = pos + 1
            if random.random() < 0.5:
                a = random.randint(1, idxv)
                b = idxv - a
                access = f"{tbl_name}[{a}+{b}]"
            else:
                access = f"{tbl_name}[{idxv}]"
            accesses.append(access)

        char_args = ", ".join(accesses)
        char_call = f"local {out_name} = string.char({char_args})"

        dummy_parts = [
            f"local function {df_name}() return nil end",
            "if false then for i=1,10 do local x = i*i end end",
            f"local {idx_name} = {random.randint(1000,9999)}; {idx_name} = {idx_name} - {random.randint(1000,9999)}",
            f"local {tbl_name}_meta = setmetatable({{}}, {{__index = function() return nil end}})"
        ]

        tbl_elems = ",".join(str(x) for x in tbl)
        tbl_decl = f"local {tbl_name} = {{{tbl_elems}}}"

        body_lines = [tbl_decl]
        body_lines += dummy_parts
        body_lines.append(char_call)
        body_lines.append(f"{out_name} = ({out_name})")
        body_lines.append(f"return {out_name}")

        body = " ".join(line for line in body_lines)
        iife = f"(function() {body} end)()"
        iife_parts.append(iife)

    if len(iife_parts) == 1:
        return iife_parts[0]
    else:
        return " .. ".join(iife_parts)

def obfuscate_lua_file_content(content: str, key: str = "") -> str:
    minified = minify_lua(content)

    tokenized, replacements = _replace_strings_with_charexpr(minified)

    renamed, mapping = _rename_identifiers(tokenized)

    for token, expr in list(replacements.items()):
        if expr.strip().startswith("string.char"):
            replacements[token] = _hide_in_junk(expr)
        else:
            replacements[token] = expr

    final = _apply_replacements(renamed, replacements)

    bundled = _wrap_bundle(final)
    return bundled