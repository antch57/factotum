#!/usr/bin/env python3
"""Lowercase the prose in the docs set; acronyms, code and markup keep their case."""

from __future__ import annotations

import argparse
import re
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Exact words kept as written, and all-caps words lowercased anyway (shouted emphasis).
KEEP: set[str] = set()
LOWER: set[str] = set()

FILE_EXTENSIONS = (".md", ".py", ".rb", ".sh", ".json", ".toml", ".yml", ".yaml", ".txt", ".svg", ".css", ".html")
WORD = re.compile(r"[A-Za-z0-9](?:[A-Za-z0-9'_.+\-/~\\]*[A-Za-z0-9])?")

# Spans inside a prose line that are copied verbatim.
PROTECTED = re.compile(
    r"""
      (?P<code>(`+)(?:(?!\2).)+?\2)
    | (?P<raw><(?P<rawtag>script|style|pre|code|svg)\b.*?</(?P=rawtag)\s*>)
    | (?P<comment><!--.*?-->)
    | (?P<tag></?[A-Za-z](?:"[^"]*"|'[^']*'|[^>"'])*>)
    | (?P<target>\]\([^)]*\))
    | (?P<url>https?://[^\s<>)\]]*[^\s<>)\].,;:!?])
    | (?P<brace>\{[^}]*\})
    | (?P<emoji>(?<!\w):[a-z0-9_+\-]+:(?!\w))
    | (?P<footnote>\[\^[^\]]*\])
    | (?P<entity>&\#?\w+;)
    """,
    re.X,
)
FENCE = re.compile(r"^\s*(`{3,}|~{3,})")
RAW_OPEN = re.compile(r"<(script|style|pre|code|svg)\b", re.I)
ADMONITION = re.compile(r'^(\s*(?:!!!|\?\?\?\+?)[^"]*)"(.*)"(\s*)$')
TAB = re.compile(r'^(\s*===\+?\s*)"(.*)"(\s*)$')
MARKER_ONLY = re.compile(r"^\s*(?:!!!|\?\?\?\+?)(?:\s|$)")
REFERENCE = re.compile(r"^\s*\[[^\]]+\]:\s*\S*|^\s*\*\[[^\]]*\]:")


def lowercase_word(word: str) -> str:
    if word in KEEP:
        return word
    if "/" in word or "~" in word or "\\" in word or word.lower().endswith(FILE_EXTENSIONS):
        return word
    capitals = sum(c.isupper() for c in word)
    lower_letters = [c for c in word if c.islower()]
    shouted = capitals >= 2 and (not lower_letters or (lower_letters == ["s"] and word.endswith("s")))
    if shouted and word not in LOWER:
        return word
    return word.lower()


def lowercase_prose(text: str) -> str:
    return WORD.sub(lambda m: lowercase_word(m.group(0)), text)


def lowercase_inline(line: str) -> str:
    """Lowercase one prose line, skipping code, targets and markup."""
    out: list[str] = []
    pos = 0
    for match in PROTECTED.finditer(line):
        out.append(lowercase_prose(line[pos:match.start()]))
        out.append(match.group(0))
        pos = match.end()
    out.append(lowercase_prose(line[pos:]))
    return "".join(out)


def lowercase_line(line: str) -> str:
    body = line.rstrip("\r\n")
    ending = line[len(body):]
    if REFERENCE.match(body):
        head = REFERENCE.match(body).group(0)
        return head + lowercase_inline(body[len(head):]) + ending if head.lstrip().startswith("*[") else line
    for pattern in (ADMONITION, TAB):
        match = pattern.match(body)
        if match:
            return match.group(1) + '"' + lowercase_inline(match.group(2)) + '"' + match.group(3) + ending
    if MARKER_ONLY.match(body):
        return line
    return lowercase_inline(body) + ending


def lowercase_paragraph_line(line: str, open_run: str | None) -> tuple[str, str | None]:
    """Lowercase one line, carrying an inline code span that runs over line breaks."""
    if not line.strip():
        return line, None
    head = ""
    if open_run:
        close = re.search(rf"(?<!`){open_run}(?!`)", line)
        if not close:
            return line, open_run
        head, line = line[:close.end()], line[close.end():]
    pos = 0
    while True:
        run = re.compile(r"`+").search(line, pos)
        if not run:
            return head + lowercase_line(line), None
        close = re.search(rf"(?<!`){run.group(0)}(?!`)", line[run.end():])
        if not close:
            return head + lowercase_line(line[:run.start()]) + line[run.start():], run.group(0)
        pos = run.end() + close.end()


def lowercase_markdown(text: str) -> str:
    lines = text.splitlines(keepends=True)
    out: list[str] = []
    i = 0
    if lines and lines[0].rstrip() == "---":
        out.append(lines[0])
        i = 1
        while i < len(lines):
            out.append(lines[i])
            i += 1
            if out[-1].rstrip() in ("---", "..."):
                break
    fence: tuple[str, int] | None = None
    raw_close: str | None = None
    in_tag = False
    tag_quote: str | None = None
    open_run: str | None = None
    while i < len(lines):
        line = lines[i]
        i += 1
        if fence:
            out.append(line)
            match = FENCE.match(line)
            if match and match.group(1)[0] == fence[0] and len(match.group(1)) >= fence[1] \
                    and line.strip() == match.group(1):
                fence = None
            continue
        if raw_close:
            out.append(line)
            if re.search(raw_close, line, re.I):
                raw_close = None
            continue
        if in_tag:
            end, tag_quote = _tag_end(line, tag_quote)
            if end is None:
                out.append(line)
                continue
            out.append(line[:end])
            line = line[end:]
            in_tag = False
        match = FENCE.match(line)
        if match:
            fence = (match.group(1)[0], len(match.group(1)))
            out.append(line)
            continue
        opening = _open_raw(line)
        if opening:
            start, raw_close = opening
            out.append(lowercase_line(line[:start]) + line[start:])
            continue
        opening = None if open_run else _open_tag(line)
        if opening:
            start, tag_quote = opening
            in_tag = True
            out.append(lowercase_line(line[:start]) + line[start:])
            continue
        converted, open_run = lowercase_paragraph_line(line, open_run)
        out.append(converted)
    return "".join(out)


def _tag_end(text: str, quote: str | None) -> tuple[int | None, str | None]:
    """Find the `>` that closes a tag in text, skipping quoted attribute values.

    Returns (index after the `>`, None), or (None, open quote) when the tag stays open.
    """
    for index, char in enumerate(text):
        if quote:
            if char == quote:
                quote = None
        elif char in "\"'":
            quote = char
        elif char == ">":
            return index + 1, None
    return None, quote


def _open_tag(line: str):
    """Return (start, open quote) when an html tag starts outside code and does not close on this line."""
    spans = [m.span() for m in PROTECTED.finditer(line)]
    for match in re.finditer(r"</?[A-Za-z]", line):
        if any(a <= match.start() < b for a, b in spans):
            continue
        end, quote = _tag_end(line[match.start():], None)
        if end is None:
            return match.start(), quote
    return None


def _open_raw(line: str):
    """Return (start, closing regex) when a raw element or comment opens and does not close here."""
    found = []
    for match in RAW_OPEN.finditer(line):
        tag = match.group(1)
        if not re.search(rf"</{tag}\s*>", line[match.end():], re.I):
            found.append((match.start(), rf"</{tag}\s*>"))
    for match in re.finditer(r"<!--", line):
        if "-->" not in line[match.end():]:
            found.append((match.start(), r"-->"))
    return min(found) if found else None


ZENSICAL_KEYS = re.compile(r'^(\s*(?:site_name|site_description|site_author|copyright|toggle\.name)\s*=\s*)"(.*)"(.*)$')
ZENSICAL_NAME = re.compile(r'^(\s*name\s*=\s*)"(.*)"(.*)$')
ZENSICAL_NAV = re.compile(r'(\{\s*)"([^"]*)"(\s*=)')


def lowercase_zensical(text: str) -> str:
    out: list[str] = []
    table = ""
    in_nav = False
    for line in text.splitlines(keepends=True):
        stripped = line.strip()
        if stripped.startswith("["):
            table = stripped
            in_nav = False
        elif re.match(r"nav\s*=\s*\[", stripped):
            in_nav = True
        elif in_nav and line.rstrip() == "]":
            in_nav = False
        match = ZENSICAL_KEYS.match(line)
        if not match and table == "[[project.extra.social]]":
            match = ZENSICAL_NAME.match(line)
        if match:
            line = match.group(1) + '"' + lowercase_inline(match.group(2)) + '"' + match.group(3) + line[len(line.rstrip("\r\n")):]
        elif in_nav:
            line = ZENSICAL_NAV.sub(lambda m: m.group(1) + '"' + lowercase_inline(m.group(2)) + '"' + m.group(3), line)
        out.append(line)
    return "".join(out)


def docs_files(root: Path) -> list[Path]:
    files = [root / "README.md", root / "CONTRIBUTING.md"]
    files += sorted((root / "docs").rglob("*.md"))
    files.append(root / "zensical.toml")
    return [path for path in files if path.is_file()]


def converted(path: Path) -> tuple[str, str]:
    old = path.read_text(encoding="utf-8")
    if path.suffix == ".toml":
        new = lowercase_zensical(old)
        tomllib.loads(new)
    else:
        new = lowercase_markdown(old)
    return old, new


def check(root: Path = ROOT) -> list[str]:
    """Return the docs files (relative paths) the rewrite would change."""
    changed = []
    for path in docs_files(root):
        old, new = converted(path)
        if old != new:
            changed.append(path.relative_to(root).as_posix())
    return changed


def rewrite(root: Path = ROOT) -> list[str]:
    changed = []
    for path in docs_files(root):
        old, new = converted(path)
        if old != new:
            path.write_text(new, encoding="utf-8")
            changed.append(path.relative_to(root).as_posix())
    return changed


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="list files that need a rewrite and write nothing")
    parser.add_argument("--root", type=Path, default=ROOT, help="repository root (default: this repo)")
    args = parser.parse_args(argv)
    changed = check(args.root) if args.check else rewrite(args.root)
    for name in changed:
        print(name)
    return 1 if (args.check and changed) else 0


if __name__ == "__main__":
    raise SystemExit(main())
