"""What saving from the on-page editor does with the text it hands back.

The editor re-writes Markdown in its own style, so a save would touch every paragraph. Instead each
block (paragraph, list, table, picture) that looks the same on the site as one already in the file
keeps its exact text, and the result is rendered with the site's own Markdown to check that every
block shows the same words the editor showed.
"""
from __future__ import annotations

import difflib
import html
import re
from html.parser import HTMLParser

import markdown


class Refuse(Exception):
    """Something the person has to put right; the message is shown as is."""


# The extensions build.py uses for each kind of text.
EXTENSIONS = {"post": ["tables", "sane_lists"], "pitch": ["tables"], "home": []}


def render(text: str, kind: str) -> str:
    if kind not in EXTENSIONS:
        raise Refuse("Unknown kind of text.")
    return markdown.markdown(text, extensions=EXTENSIONS[kind])


def pieces(text: str) -> tuple[list[str], list[str]]:
    """The blocks of text and the blank-line gaps between them."""
    parts = re.split(r"(\n(?:[ \t]*\n)+)", text.strip())
    return parts[0::2], parts[1::2]


def look(block: str, kind: str) -> str:
    # entities are decoded so an email written as a link and as <address> (which Markdown hides behind
    # character codes) count as the same
    return re.sub(r"\s+", " ", html.unescape(render(block, kind))).replace("> <", "><").strip()


# The characters Python-Markdown unescapes after a backslash; before any other the site would show the backslash.
KEPT = set("\\`*_{}[]()>#+-.!|")


def unescape(m: re.Match) -> str:
    c = m.group(1)
    if c in KEPT or c.isalnum() or c.isspace():
        return m.group(0)
    return "&lt;" if c == "<" else c  # an unescaped < would start a tag


def tidy(block: str) -> str:
    """Undo what the editor's Markdown writer does to words it was not asked to change."""
    out = []
    for i, part in enumerate(re.split(r"(`+[^`]*`+)", block)):
        if i % 2 == 0:  # outside code
            part = part.replace("\\\n", "  \n")  # the editor's line break; Python-Markdown wants two spaces
            part = re.sub(r"\\(.)", unescape, part)
            part = re.sub(r"<([^\s<>@]+@[^\s<>@]+\.[^\s<>@]+)>", r"[\1](mailto:\1)", part)
        out.append(part)
    return "".join(out)


def merge(original: str, edited: str, kind: str) -> str:
    """edited, with the exact text of every block that looks as it did in original."""
    old, gaps = pieces(original)
    new, _ = pieces(edited)
    match = difflib.SequenceMatcher(None, [look(b, kind) for b in old], [look(b, kind) for b in new],
                                    autojunk=False)
    out: list[tuple[str, int | None]] = []
    for tag, i1, i2, j1, j2 in match.get_opcodes():
        if tag == "equal":
            out += [(old[i1 + k], i1 + k) for k in range(i2 - i1)]
        elif tag in ("replace", "insert"):
            out += [(tidy(b), None) for b in new[j1:j2]]
    text = ""
    for n, (block, was) in enumerate(out):
        if n:
            before = out[n - 1][1]
            text += gaps[before] if was is not None and before is not None and was == before + 1 else "\n\n"
        text += block
    return text


class Blocks(HTMLParser):
    """The words each top-level block of rendered HTML shows, spaces left out."""
    VOID = {"hr", "img", "br"}

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.blocks: list[str] = []
        self.depth = 0
        self.tag = ""
        self.items: list[tuple[str, str]] = []

    def handle_starttag(self, tag: str, attrs: list) -> None:
        if tag == "img":
            self.items.append(("img", dict(attrs).get("alt") or ""))
            if not self.depth:
                self.finish("img")
        elif tag == "hr" and not self.depth:
            self.blocks.append("")
        elif tag not in self.VOID:
            if not self.depth:
                self.tag, self.items = tag, []
            self.depth += 1

    def handle_startendtag(self, tag: str, attrs: list) -> None:
        self.handle_starttag(tag, attrs)

    def handle_data(self, data: str) -> None:
        if self.depth:
            self.items.append(("text", data))

    def handle_endtag(self, tag: str) -> None:
        if tag in self.VOID or not self.depth:
            return
        self.depth -= 1
        if not self.depth:
            self.finish(self.tag)

    def finish(self, tag: str) -> None:
        # build.py makes a paragraph of nothing but pictures into one figure per picture
        if tag == "p" and all(k == "img" or not v.strip() for k, v in self.items) and any(k == "img" for k, _ in self.items):
            self.blocks += [re.sub(r"\s+", "", v) for k, v in self.items if k == "img"]
        else:
            self.blocks.append(re.sub(r"\s+", "", "".join(v for _, v in self.items)))
        self.items = []


def visible(text: str, kind: str) -> list[str]:
    parser = Blocks()
    parser.feed(render(text, kind))
    parser.close()
    return parser.blocks


def check(text: str, looks: list[str], kind: str) -> None:
    """Refuse text that would not show on the site the words the editor showed."""
    got = visible(text, kind)
    for i in range(max(len(got), len(looks))):
        shown = looks[i] if i < len(looks) else None
        built = got[i] if i < len(got) else None
        if shown != built:
            where = f"Block {i + 1} of {len(looks)}"
            raise Refuse(f"Nothing was saved: the site would show different words from the editor. {where}: the editor shows "
                         f"\"{(shown if shown is not None else '(nothing)')[:80]}\" but the site would show "
                         f"\"{(built if built is not None else '(nothing)')[:80]}\".")


def fit(original: str, edited: str, looks: list[str], kind: str) -> str:
    """The text to save for what the editor handed back."""
    text = merge(original, edited, kind)
    check(text, looks, kind)
    return text
