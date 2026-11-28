"""Parser for the USES frontmatter subset (SKILL-AUTHORING-STANDARD.md section 3).

Accepted: top-level `key: value` scalars and one nested `metadata:` map of
`key: value` scalars indented by two spaces. Scalars are plain, 'single' or
"double" quoted, on one line. Anything else is rejected with a clear error,
so every accepted document is also valid standard YAML.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

_KEY = re.compile(r"^([A-Za-z0-9_-]+):(?:\s+(.*?))?\s*$")
_NESTED = re.compile(r"^  ([A-Za-z0-9_.-]+):(?:\s+(.*?))?\s*$")
_NESTED_MAPS = {"metadata"}


@dataclass
class Frontmatter:
    fields: dict = field(default_factory=dict)
    body: str = ""
    body_start_line: int = 0
    errors: list = field(default_factory=list)


def _scalar(raw: str | None, lineno: int, errors: list) -> str | None:
    if raw is None or raw == "":
        return None
    if raw[0] in "|>":
        errors.append(f"line {lineno}: block scalars ('|' or '>') are not allowed; put the value on one line")
        return None
    if raw[0] in "[{&*!":
        errors.append(f"line {lineno}: flow collections, anchors, aliases and tags are not allowed")
        return None
    if raw[0] == '"':
        if len(raw) < 2 or not raw.endswith('"'):
            errors.append(f"line {lineno}: unterminated double-quoted string")
            return None
        inner = raw[1:-1]
        out, i = [], 0
        while i < len(inner):
            ch = inner[i]
            if ch == "\\":
                nxt = inner[i + 1] if i + 1 < len(inner) else ""
                if nxt not in ('"', "\\"):
                    errors.append(f"line {lineno}: only \\\" and \\\\ escapes are allowed in double-quoted strings")
                    return None
                out.append(nxt)
                i += 2
                continue
            if ch == '"':
                errors.append(f"line {lineno}: unescaped '\"' inside double-quoted string")
                return None
            out.append(ch)
            i += 1
        return "".join(out)
    if raw[0] == "'":
        if len(raw) < 2 or not raw.endswith("'"):
            errors.append(f"line {lineno}: unterminated single-quoted string")
            return None
        return raw[1:-1].replace("''", "'")
    if " #" in raw:
        raw = raw.split(" #", 1)[0].rstrip()
    if ": " in raw:
        errors.append(f"line {lineno}: plain value contains ': '; quote the value")
        return None
    return raw


def parse(text: str) -> Frontmatter:
    fm = Frontmatter()
    lines = text.split("\n")
    if not lines or lines[0].rstrip("\r") != "---":
        fm.errors.append("file must start with '---' frontmatter delimiter on line 1")
        return fm
    end = None
    for i in range(1, len(lines)):
        if lines[i].rstrip("\r") == "---":
            end = i
            break
    if end is None:
        fm.errors.append("closing '---' frontmatter delimiter not found")
        return fm
    current_map = None
    for i in range(1, end):
        lineno = i + 1
        line = lines[i].rstrip("\r")
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if "\t" in line[: len(line) - len(line.lstrip())]:
            fm.errors.append(f"line {lineno}: tabs are not allowed for indentation")
            continue
        if line.startswith("  "):
            m = _NESTED.match(line)
            if current_map is None or not m:
                fm.errors.append(f"line {lineno}: unexpected indentation (only '{'/'.join(sorted(_NESTED_MAPS))}' may contain nested keys, indented by two spaces)")
                continue
            key, raw = m.group(1), m.group(2)
            if raw in (None, ""):
                fm.errors.append(f"line {lineno}: nested key '{key}' has no value")
                continue
            if key in fm.fields[current_map]:
                fm.errors.append(f"line {lineno}: duplicate key '{current_map}.{key}'")
            value = _scalar(raw, lineno, fm.errors)
            if value is not None:
                fm.fields[current_map][key] = value
            continue
        m = _KEY.match(line)
        if not m:
            fm.errors.append(f"line {lineno}: expected 'key: value'")
            current_map = None
            continue
        key, raw = m.group(1), m.group(2)
        if key in fm.fields:
            fm.errors.append(f"line {lineno}: duplicate key '{key}'")
        if raw in (None, ""):
            if key in _NESTED_MAPS:
                fm.fields[key] = {}
                current_map = key
            else:
                fm.errors.append(f"line {lineno}: key '{key}' has no value")
                current_map = None
            continue
        current_map = None
        value = _scalar(raw, lineno, fm.errors)
        if value is not None:
            fm.fields[key] = value
    fm.body = "\n".join(lines[end + 1:])
    fm.body_start_line = end + 2
    return fm
