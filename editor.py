"""A small editor for the site that runs only on this PC.

    python editor.py        # or double-click "Edit site.cmd"

It edits the files in ./content/ on the page as the site shows them (vendor/milkdown.js),
adds pictures to the press kit, previews the built site and publishes with git.
"""
from __future__ import annotations

import argparse
import base64
import dataclasses
import hashlib
import io
import json
import os
import re
import secrets
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import webbrowser
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from PIL import Image

import blocks
import build

SITE = build.SITE
CONTENT = build.CONTENT
KIT = build.KIT
BRANCH = "main"  # the branch GitHub Pages serves
PICTURE_TYPES = {".jpg", ".jpeg", ".png", ".gif", ".webp"}
PITCH_SECTIONS = ("Pitch", "Where it's at", "The details")
PREVIEW = Path()  # this session's own preview folder, made in main()
TOKEN = secrets.token_urlsafe(24)
GAMES = {g.slug: g for g in build.GAMES}
LOCK = threading.Lock()  # saves, builds and publishing share the same files
preview_url = ""


Refuse = blocks.Refuse
VENDOR = SITE / "vendor"


# ---------------------------------------------------------------- content files

def read(path: Path) -> tuple[str, str, str]:
    """Return (text with \\n endings, the file's own line ending, version)."""
    data = path.read_bytes()
    nl = "\r\n" if b"\r\n" in data else "\n"
    return data.decode("utf-8").replace("\r\n", "\n"), nl, hashlib.sha256(data).hexdigest()


def save(path: Path, old: str, new: str, nl: str) -> None:
    if new != old:
        path.write_bytes(new.replace("\n", nl).encode("utf-8"))


def read_for_save(path: Path, version: str) -> tuple[str, str]:
    text, nl, now = read(path)
    if now != version:
        raise Refuse(f"{path.name} changed on disk since you opened it. Copy your text, then reload the page.")
    return text, nl


def clean(value: str) -> str:
    return value.replace("\r\n", "\n").strip()


def one_line(value: str, name: str) -> str:
    value = clean(value)
    if not value or "\n" in value:
        raise Refuse(f"{name} needs to be one line of text.")
    return value


def body_text(value: str, name: str, split: bool = True) -> str:
    value = clean(value)
    if not value:
        raise Refuse(f"{name} is empty.")
    # build.py starts a new post or section at every such line, even inside a code block;
    # a retrospective is read whole, so its own headings are safe
    if split and re.search(r"^## ", value, flags=re.M):
        raise Refuse(f"{name} has a line starting with \"## \", which would split it. Use \"### \" instead.")
    return value


def field_span(text: str, name: str) -> re.Match | None:
    return re.search(rf"^\*\*{re.escape(name)}:\*\*[ \t]*(?P<value>.*)$", text, flags=re.M)


def section_span(text: str, name: str) -> re.Match | None:
    return re.search(rf"^## {re.escape(name)}[^\n]*\n(?P<value>.*?)(?=^## |\Z)", text, flags=re.S | re.M)


def parts_of(path: Path, fields: list[str], sections: tuple[str, ...]) -> dict:
    text, _, version = read(path)
    found = {n: field_span(text, n) for n in fields} | {n: section_span(text, n) for n in sections}
    return {"version": version,
            "fields": [{"name": n, "value": m.group("value").strip(), "long": n in sections}
                       for n, m in found.items() if m]}


def save_parts(path: Path, version: str, values: dict, sections: tuple[str, ...], kind: str = "",
               looks: dict | None = None) -> None:
    """Change these named pieces. looks, from the on-page editor, holds for a piece the words each of its
    blocks showed there: that piece is then saved keeping the exact text of every block that looks as it did."""
    old, nl = read_for_save(path, version)
    text = old
    for name, value in values.items():
        is_section = name in sections
        m = (section_span if is_section else field_span)(text, name)
        if not m:
            raise Refuse(f"{path.name} has no \"{name}\" to change.")
        raw = m.group("value")
        if is_section and looks and name in looks:
            value = blocks.fit(raw.strip(), clean(value), looks[name], kind)
        value = body_text(value, name) if is_section else one_line(value, name)
        if value == raw.strip():
            continue
        lead = raw[:len(raw) - len(raw.lstrip())]
        trail = raw[len(raw.rstrip()):] if is_section else ""
        text = text[:m.start("value")] + lead + value + trail + text[m.end("value"):]
    save(path, old, text, nl)


def game_file(slug: str, name: str) -> Path:
    if slug not in GAMES:
        raise Refuse("Unknown game.")
    return CONTENT / slug / name


# ---------------------------------------------------------------- devlog posts

def split_devlog(text: str) -> tuple[str, list[str]]:
    first, *rest = re.split(r"^(?=## )", text, flags=re.M)
    return (first, rest) if not first.startswith("## ") else ("", [first, *rest])


def parse_section(raw: str) -> dict:
    heading, _, rest = raw.partition("\n")
    heading = heading[3:]
    label, title = build.split_heading(heading)
    pinned = build.ADDRESS.match(rest)
    if pinned:
        rest = rest[pinned.end():]
    body = re.sub(r"\n-{3,}\s*$", "", rest.strip())
    return {"date": label, "title": title, "body": body.rstrip(),
            "address": pinned.group(1) if pinned else ""}


def built_posts(slug: str) -> list:
    """This game's posts as build.py reads them, addresses included."""
    game = dataclasses.replace(GAMES[slug], posts=[])
    build.load_posts(game)
    return game.posts


def check_unique(slug: str, date: str, title: str, section: int) -> None:
    # Two posts with one date and title would compete for one web address.
    same = (day_of(date), build.slugify(title))
    if any((p.day, build.slugify(p.title)) == same for p in built_posts(slug) if p.section != section):
        raise Refuse("Another post already has that date and title. Change one of them.")


def day_of(label: str):
    try:
        return build.parse_date(label)
    except ValueError:  # 31 February and the like
        return None


def heading_for(label: str, title: str) -> str:
    label, title = one_line(label, "The date"), one_line(title, "The title")
    if not day_of(label) or build.split_heading(f"{label}: {title}") != (label, title):
        raise Refuse(f"\"{label}\" isn't a date the site can read. Write it like 5 October 2026.")
    return f"## {label}: {title}"


def list_posts(slug: str) -> list[dict]:
    posts = []
    devlog = game_file(slug, "DEVLOG.md")
    if devlog.exists():
        for i, raw in enumerate(split_devlog(read(devlog)[0])[1]):
            p = parse_section(raw)
            if day_of(p["date"]):
                posts.append({"id": str(i), "date": p["date"], "title": p["title"],
                              "day": day_of(p["date"]).isoformat()})
    posts.sort(key=lambda p: p["day"], reverse=True)
    if game_file(slug, "RETROSPECTIVE.md").exists():
        posts.append({"id": "retro", "date": build.day_label(GAMES[slug].retro_day), "title": build.RETRO_TITLE})
    return posts


def get_post(slug: str, post: str) -> dict:
    if post == "retro":
        text, _, version = read(game_file(slug, "RETROSPECTIVE.md"))
        return {"version": version, "date": build.day_label(GAMES[slug].retro_day), "title": build.RETRO_TITLE,
                "body": re.sub(r"^# .*\n", "", text, count=1).strip(), "fixed": True}
    text, _, version = read(game_file(slug, "DEVLOG.md"))
    return {"version": version, **parse_section(split_devlog(text)[1][int(post)])}


def save_post(slug: str, post: str, version: str, date: str, title: str, body: str,
              looks: list | None = None) -> str:
    """Change one post, or add one when post is "new". Returns the post's id. looks is what the
    on-page editor showed, as for save_parts."""
    if post == "retro":
        path = game_file(slug, "RETROSPECTIVE.md")
        old, nl = read_for_save(path, version)
        head = re.match(r"(# .*\n)?\s*", old).group()
        if looks is not None:
            body = blocks.fit(old[len(head):].strip(), clean(body), looks, "post")
        body = body_text(body, "The post", split=False)
        if body != old[len(head):].strip():
            save(path, old, head + body + "\n", nl)
        return post
    path = game_file(slug, "DEVLOG.md")
    if post == "new":
        old, nl, _ = read(path)
    else:
        old, nl = read_for_save(path, version)
    intro, sections = split_devlog(old)
    if looks is not None:
        body = blocks.fit("" if post == "new" else parse_section(sections[int(post)])["body"], clean(body), looks, "post")
    body = body_text(body, "The post")
    if post == "new":
        section = f"{heading_for(date, title)}\n\n{body}\n\n"
        check_unique(slug, clean(date), clean(title), -1)
        day = day_of(one_line(date, "The date"))
        at = next((i for i, raw in enumerate(sections)
                   if (d := day_of(parse_section(raw)["date"])) and d > day), len(sections))
        before = intro + "".join(sections[:at])
        if before and not before.endswith("\n\n"):
            before = before.rstrip("\n") + "\n\n"
        after = "".join(sections[at:])
        save(path, old, before + section + after if after else before + section.rstrip("\n") + "\n", nl)
        return str(at)
    raw = sections[int(post)]
    was = parse_section(raw)
    date, title = clean(date), clean(title)
    if (date, title, body) == (was["date"], was["title"], was["body"]):
        return post
    heading, address = raw.partition("\n")[0], was["address"]
    if (date, title) != (was["date"], was["title"]):
        heading = heading_for(date, title)
        check_unique(slug, date, title, int(post))
        if not address:
            old = next((p.slug for p in built_posts(slug) if p.section == int(post)), "")
            # only a published post has links to keep
            if old and (SITE / "docs" / "devlog" / slug / old / "index.html").is_file():
                address = old
    pin = f"<!-- address: {address} -->\n" if address else ""
    # keep the separator and blank lines that sat between this post and the next
    tail = re.search(r"(\n+-{3,})?\s*\Z", raw).group()
    sections[int(post)] = f"{heading}\n{pin}\n{body}{tail}"
    save(path, old, intro + "".join(sections), nl)
    return post


# ---------------------------------------------------------------- pictures

def kit_pictures(slug: str) -> list[dict]:
    """Every picture a post of this game can point at, newest names first."""
    base = KIT / slug
    found, seen = [], set()
    for folder in (base / "devlog" / "img", base / "art"):
        for f in folder.rglob("*"):
            ref = Path(os.path.relpath(f, base / "devlog")).as_posix()
            # a space or bracket would end the markdown link early
            if (f.suffix.lower() not in PICTURE_TYPES or re.search(r"[\s()]", ref)
                    or not f.resolve().is_relative_to(KIT.resolve())):
                continue
            same = (f.name.lower(), f.stat().st_size)  # the kit keeps copies of one shot in several folders
            if same not in seen:
                seen.add(same)
                found.append({"ref": ref, "name": f.name})
    return sorted(found, key=lambda p: p["name"], reverse=True)


def add_picture(slug: str, name: str, data: bytes) -> str:
    if slug not in GAMES:
        raise Refuse("Unknown game.")
    stem, suffix = os.path.splitext(Path(name).name)
    suffix = suffix.lower()
    stem = re.sub(r"[^A-Za-z0-9_-]+", "-", stem).strip("-")
    if suffix not in PICTURE_TYPES or not stem:
        raise Refuse("Pick a JPG, PNG, GIF or WebP picture.")
    try:
        with Image.open(io.BytesIO(data)) as im:
            im.verify()
    except Exception:
        raise Refuse("That file doesn't open as a picture.")
    folder = KIT / slug / "devlog" / "img"
    taken = {build.web_name(Path(p["ref"])).lower() for p in kit_pictures(slug)}
    if build.web_name(Path(stem + suffix)).lower() in taken:
        raise Refuse(f"The press kit already has a picture called {stem}. Rename yours and add it again.")
    if not folder.resolve().is_relative_to(KIT.resolve()):
        raise Refuse("This game's picture folder leads outside the press kit, so nothing was added.")
    folder.mkdir(parents=True, exist_ok=True)
    with open(folder / (stem + suffix), "xb") as f:
        f.write(data)
    return f"img/{stem}{suffix}"


def picture_path(slug: str, ref: str) -> Path:
    if not any(p["ref"] == ref for p in kit_pictures(slug)):
        raise Refuse("No such picture.")
    return KIT / slug / "devlog" / ref


# ---------------------------------------------------------------- build and publish

def build_site(*options: str, root: Path = SITE) -> None:
    # A separate process: build.py keeps state between calls, and may itself have just been pulled.
    done = subprocess.run([sys.executable, str(root / "build.py"), *options],
                          capture_output=True, text=True, errors="replace", encoding="utf-8",
                          env=os.environ | {"PYTHONIOENCODING": "utf-8", "BDP_KIT": str(KIT)})
    if done.returncode:
        raise Refuse("The site didn't build.\n" + done.stderr.strip()[-1500:])


def files_under(folder: Path) -> dict[str, bytes]:
    out = {}
    for f in folder.rglob("*"):
        if f.is_file():
            data = f.read_bytes()
            if f.suffix in {".html", ".xml", ".css", ".txt"} or f.name == "CNAME":
                data = data.replace(b"\r\n", b"\n")
            if f.name == "feed.xml":  # its build time changes on every run
                data = re.sub(rb"<updated>[^<]*</updated>", b"", data, count=1)
            out[f.relative_to(folder).as_posix()] = data
    return out


def differences(new: Path, old: Path) -> list[str]:
    """Names of the files that building (new) would add, remove or change in old."""
    a, b = files_under(old), files_under(new)
    return sorted(n for n in a.keys() | b.keys() if a.get(n) != b.get(n))


def git(*args: str, check: bool = True, cwd: Path = SITE) -> str:
    done = subprocess.run(["git", "-c", "core.quotepath=off", *args], cwd=cwd, capture_output=True,
                          encoding="utf-8", errors="replace",
                          env=os.environ | {"GIT_TERMINAL_PROMPT": "0", "GIT_EDITOR": "true"})
    if check and done.returncode:
        raise Refuse(f"git {args[0]} didn't work:\n{(done.stderr or done.stdout).strip()[-1500:]}")
    return done.stdout


CONTENT_FILES = ":(glob)content/**/*.md"
ONLINE = f"origin/{BRANCH}"


def rev(name: str, cwd: Path = SITE) -> str:
    return git("rev-parse", name, cwd=cwd).strip()


def edits() -> dict[str, bytes | None]:
    """The words changed here and not committed: file name to new bytes, None if deleted."""
    names = (git("diff", "--name-only", "HEAD", "--", CONTENT_FILES).splitlines()
             + git("ls-files", "--others", "--exclude-standard", "--", CONTENT_FILES).splitlines())
    return {n: (SITE / n).read_bytes() if (SITE / n).is_file() else None for n in names}


def digests(paths) -> dict[str, str | None]:
    return {p: hashlib.sha256(Path(p).read_bytes()).hexdigest() if Path(p).is_file() else None for p in paths}


def check_ready() -> None:
    """Look only: review and a refused publish leave this folder as it was."""
    if git("rev-parse", "--abbrev-ref", "HEAD").strip() != BRANCH:
        raise Refuse(f"The site folder isn't on the {BRANCH} branch, so nothing can be published from it.")
    git_dir = Path(git("rev-parse", "--absolute-git-dir").strip())
    if any((git_dir / n).exists() for n in ("rebase-merge", "rebase-apply", "MERGE_HEAD")):
        raise Refuse("The site folder has a half-finished merge. It needs sorting out in git first.")
    staged = git("diff", "--cached", "--name-only").strip()
    if staged:
        raise Refuse("Some changes are staged in git. Commit or unstage them first:\n" + staged)
    others = git("status", "--porcelain", "--untracked-files=no", "--", ".",
                 ":(exclude)docs", ":(exclude,glob)content/**/*.md").strip()
    if others:
        raise Refuse("Files the editor doesn't publish have changes. Commit or undo them first:\n" + others)
    if git("status", "--porcelain", "--", "docs").strip():
        # A leftover local build is safe to replace; anything else in docs/ would be lost.
        build_site("--out", str(PREVIEW))
        if differences(PREVIEW, SITE / "docs"):
            raise Refuse("docs/ has changes that didn't come from building the site, and publishing "
                         "would overwrite them. Move them into content/ or undo them first.")


def onto_online(work: Path) -> None:
    try:
        # this checkout shares the branches, which rebase.updateRefs would move
        git("-c", "rebase.updateRefs=false", "rebase", "-q", ONLINE, cwd=work)
    except Refuse:
        clashed = git("diff", "--name-only", "--diff-filter=U", cwd=work).strip()
        if not clashed:
            raise
        raise Refuse("The online copy changed the same text you did, so nothing can be published yet. "
                     f"Your edits are still here and the online change is untouched:\n{clashed}")


def changed_by_hand(work: Path, snapshot: str, pages: list[str]) -> set[str]:
    """Of these pages, those snapshot holds in a form their own source would not have built,
    including ones it removed although their source still builds them."""
    made_by: dict[str, list[str]] = {}
    for page in pages:
        commit = git("log", "-1", "--format=%H", snapshot, "--", page).strip()
        made_by.setdefault(commit, []).append(page)
    by_hand = set()
    for commit, group in made_by.items():
        git("checkout", "-q", "-f", "--detach", commit, cwd=work)
        try:
            build_site(root=work)  # no options: older versions of build.py take none
        except Refuse as e:
            raise Refuse("Couldn't check that these pages weren't changed by hand, because the version that "
                         "made them no longer builds (a picture may have left the press kit):\n"
                         + "\n".join(group) + f"\n{e}")
        for p in group:
            built = (work / p).is_file()
            if (not built or hand_made(work, commit, p)) if blob(commit, p) else built:
                by_hand.add(p)
    return by_hand


def hand_made(work: Path, commit: str, page: str) -> bool:
    """Whether commit holds page in another form than the one just built from its source in work."""
    if page.startswith("docs/img/"):
        return False  # the press kit isn't in Git, so only a person can tell; replaced_by() asks
    was, built = git("show", f"{commit}:{page}"), (work / page).read_text(encoding="utf-8")
    if page == "docs/feed.xml":  # its build time changes on every run
        was, built = (re.sub(r"<updated>[^<]*</updated>", "", t, count=1) for t in (was, built))
    return was != built


def replaced_by(made: str, head: str, online: str) -> tuple[list[str], dict[str, list[str]]]:
    """What made would overwrite: the website's pictures, and other built files listed by the
    snapshot that holds them, or that removed them."""
    pictures: list[str] = []
    pages: dict[str, list[str]] = {}
    for snapshot in dict.fromkeys((online, head)):  # the same commit when nothing is unsent
        for line in git("diff", "--name-status", "--no-renames", "--diff-filter=AMD", snapshot, made, "--",
                        "docs").splitlines():
            kind, name = line.split("\t")
            # an added file matters only if the website once had it; unpublished removals are checked apart
            if kind == "A" and (snapshot != online or not git("log", "-1", "--format=%H", online, "--", name)):
                continue
            if kind == "M" and name.startswith("docs/img/"):
                if snapshot == online:
                    pictures.append(name)
            else:
                pages.setdefault(snapshot, []).append(name)
    return pictures, pages


def blob(commit: str, name: str) -> str:
    return "".join(git("ls-tree", commit, "--", name).split()[2:3])


def unsent_pictures(made: str, head: str, online: str) -> set[str]:
    """Publishing sends the history of commits made here, so look at every picture version in it.
    Refuses one that is neither the website's nor the press kit's, which would be replaced unseen,
    and returns the names whose press kit version is already in that history.
    Also refuses what rebasing and rebuilding would undo without showing it."""
    if git("rev-list", "--merges", f"{online}..{head}").strip():
        # rebasing drops a merge commit, and with it anything only the merge changed
        raise Refuse("There is a merge commit here that isn't online yet, and publishing could lose what "
                     "it changed, so nothing was published. Keep what the merge changed when you sort it out "
                     "in Git (a plain rebase would drop it), then press Publish again.")
    since = git("merge-base", head, online).strip()
    restored = [name for name in git("diff", "--name-only", "--no-renames", "--diff-filter=D", since, head,
                                     "--", "docs").splitlines() if blob(made, name)]
    if restored:
        raise Refuse("A commit here that isn't online yet removes these files, and publishing would bring "
                     "them back, so nothing was published. It needs sorting out in git first:\n"
                     + "\n".join(restored))
    sent_anyway, other = set(), set()
    for line in git("log", "--format=", "--raw", "--no-abbrev", "--no-renames", f"{online}..{head}", "--",
                    "docs/img").splitlines():
        meta, name = line.split("\t")
        version = meta.split()[3]
        if not version.strip("0") or version == blob(online, name):
            continue
        (sent_anyway if version == blob(made, name) else other).add(name)
    if other:
        raise Refuse("A commit here that isn't online yet holds its own version of these pictures, so "
                     "nothing was published. It needs sorting out in git first:\n" + "\n".join(sorted(other)))
    return sent_anyway


def prepare(work: Path, changes: dict[str, bytes | None]) -> tuple[str, dict[str, str], list[str], set[str]]:
    """Make, in the separate checkout work, the exact commit publishing would send.
    Returns it with the pictures it was built from and their digests, the website's pictures
    it would replace, and those of them that can't be kept."""
    head, online = rev("HEAD"), rev(ONLINE)
    for name, data in changes.items():
        if data is None:
            (work / name).unlink(missing_ok=True)
        else:
            (work / name).parent.mkdir(parents=True, exist_ok=True)
            (work / name).write_bytes(data)
    if git("status", "--porcelain", "--", CONTENT_FILES, cwd=work).strip():
        git("add", "-A", "--", CONTENT_FILES, cwd=work)
        what = ", ".join(n.removeprefix("content/").removesuffix(".md") for n in changes)
        git("commit", "-q", "-m", f"chore(content): update {what}"[:100], cwd=work)
    onto_online(work)
    used = work.parent / "used.json"
    build_site("--used", str(used), root=work)
    pages = git("status", "--porcelain", "--", "docs", cwd=work).split()
    # an unchanged site differs only in the feed's build time
    if pages and (pages != ["M", "docs/feed.xml"] or rev("HEAD", work) != online):
        git("add", "-A", "--", "docs", cwd=work)
        git("commit", "-q", "-m", "chore(site): rebuild pages", cwd=work)
    else:
        git("checkout", "-q", "--", "docs", cwd=work)
    made = rev("HEAD", work)
    sent_anyway = unsent_pictures(made, head, online)
    pictures, pages = replaced_by(made, head, online)
    by_hand = set()
    for snapshot, names in pages.items():
        by_hand |= changed_by_hand(work, snapshot, names)
    if by_hand:
        raise Refuse("These pages were changed by hand and publishing would erase that, so nothing "
                     "was published. The change needs to go into content/ or the press kit first:\n" + "\n".join(sorted(by_hand)))
    return made, json.loads(used.read_text(encoding="utf-8")), pictures, sent_anyway


def data_url(commit: str, name: str) -> str:
    done = subprocess.run(["git", "cat-file", "blob", f"{commit}:{name}"], cwd=SITE, capture_output=True)
    if done.returncode:
        raise Refuse(f"Couldn't read {name} from Git.")
    kind = "gif" if name.endswith(".gif") else "jpeg"
    return f"data:image/{kind};base64," + base64.b64encode(done.stdout).decode("ascii")


def with_pictures(commit: str, online: str, names: list[str]) -> str:
    """commit remade with the website's version of these pictures. The rebuild commit is amended,
    not followed, so the press kit versions that weren't chosen are never sent."""
    with tempfile.TemporaryDirectory(prefix="bdp-publish-", ignore_cleanup_errors=True) as temp:
        work = Path(temp) / "site"
        git("worktree", "add", "-q", "--detach", str(work), commit)
        try:
            git("checkout", "-q", online, "--", *names, cwd=work)
            git("commit", "-q", "--amend", "--no-edit", "--allow-empty", cwd=work)
            return rev("HEAD", work)
        finally:
            git("worktree", "remove", "--force", str(work), check=False)


reviewed: dict = {}  # what the last review showed, and everything it was made from


def review() -> dict:
    check_ready()
    git("fetch", "-q", "origin", BRANCH)
    reviewed.clear()
    seen = {"head": rev("HEAD"), "base": rev(ONLINE), "changes": edits()}
    with tempfile.TemporaryDirectory(prefix="bdp-publish-", ignore_cleanup_errors=True) as temp:
        work = Path(temp) / "site"
        git("worktree", "add", "-q", "--detach", str(work), "HEAD")
        try:
            seen["id"], seen["inputs"], pictures, sent_anyway = prepare(work, seen["changes"])
        finally:
            git("worktree", "remove", "--force", str(work), check=False)
    choices = [{"name": name, "website": data_url(seen["base"], name), "kit": data_url(seen["id"], name)}
               for name in pictures]
    reviewed.update(seen, pictures=pictures, sent_anyway=sent_anyway)
    kinds = {"A": "added", "D": "removed"}
    pages = [line.split("\t") for line in git("diff", "--name-status", "--no-renames", seen["base"],
                                              seen["id"], "--", "docs").splitlines()]
    return {"id": seen["id"],
            "choices": choices,
            "diff": git("diff", seen["base"], seen["id"], "--", ".", ":(exclude)docs"),
            # a picture still to be chosen is not a definite change
            "pages": [f"{kinds.get(k, 'changed')} {n.removeprefix('docs/')}" for k, n in pages if n not in pictures],
            "incoming": git("log", "--format=%an: %s", f"HEAD..{ONLINE}").splitlines(),
            "unsent": git("log", "--format=%an: %s", f"{ONLINE}..HEAD").splitlines()}


def folder_state() -> tuple:
    """What bringing this folder up to date could write over. Words files are compared one by one."""
    changed = git("status", "--porcelain", "-z", "--untracked-files=all", "--", ".",
                  ":(exclude,glob)content/**/*.md")
    return (git("rev-parse", "--abbrev-ref", "HEAD"), rev("HEAD"), git("diff", "--cached", "--raw"),
            changed, digests(str(SITE / entry[3:]) for entry in changed.split("\0") if entry))


def publish(wanted: str, choices: dict[str, str]) -> str:
    """Send the reviewed commit. This folder is only touched once the push has worked."""
    before = folder_state()
    check_ready()
    git("fetch", "-q", "origin", BRANCH)
    now = {"id": wanted, "head": rev("HEAD"), "base": rev(ONLINE), "changes": edits(),
           "inputs": digests(reviewed.get("inputs", ()))}
    if now != {k: v for k, v in reviewed.items() if k not in ("pictures", "sent_anyway")}:
        raise Refuse("Something changed since you reviewed (words, pictures or the online copy). "
                     "Review again, then publish.")
    pictures = reviewed["pictures"]
    if set(choices) != set(pictures) or not set(choices.values()) <= {"website", "kit"}:
        raise Refuse("Choose which version of each picture to keep, then publish.")
    keep = sorted(name for name, choice in choices.items() if choice == "website")
    stuck = [name for name in keep if name in reviewed["sent_anyway"]]
    if stuck:
        raise Refuse("A commit here that isn't online yet already holds the press kit version, so keeping "
                     "the website's would still send it. Use the press kit's, or sort out that commit in git:\n"
                     + "\n".join(stuck))
    if keep:
        wanted = with_pictures(wanted, now["base"], keep)
    sending = wanted != now["base"]
    if sending:
        git("push", "-q", "origin", f"{wanted}:refs/heads/{BRANCH}")
    reviewed.clear()
    done = ("Published. The live site updates in a minute or two." if sending
            else "Nothing new to publish.")
    try:
        if folder_state() != before:
            return (f"{done}\nThis folder changed while publishing, so it was left as it is. "
                    "Review again to see what differs.")
        newer = bring_up_to_date(now["head"], wanted, now["changes"])
    except (Refuse, OSError) as e:
        return f"{done}\nThis folder couldn't be brought up to date, so it needs sorting out in git.\n{e}"
    if newer:
        return (f"{done}\nThese changed here while publishing and were left as they are. "
                "Check them in the next review:\n" + "\n".join(newer))
    return done


def bring_up_to_date(head: str, sent: str, changes: dict[str, bytes | None]) -> list[str]:
    """Move this folder to the commit just sent, keeping words saved since the review."""
    current = edits()
    newer = {n for n in current.keys() | changes.keys() if current.get(n) != changes.get(n)}
    newer |= set(git("ls-files", "--others", "--exclude-standard", "--", ".", ":(exclude)docs").splitlines())
    git("reset", "-q", "--mixed", sent)
    for name in git("diff", "--name-only", "--no-renames", head, sent, "--", ".", ":(exclude)docs").splitlines():
        if name in newer:
            continue
        if git("ls-tree", sent, "--", name):
            git("checkout", "-q", sent, "--", name)
        else:
            (SITE / name).unlink(missing_ok=True)
    # docs/ is built output, and was checked to hold nothing else before the push
    git("checkout", "-q", sent, "--", "docs")
    git("clean", "-qfd", "--", "docs")
    return sorted(newer)


# ---------------------------------------------------------------- web server

class Local(SimpleHTTPRequestHandler):
    """Refuses any Host but this PC's own, so another site can't reach in through a renamed address."""

    def log_message(self, *args) -> None:
        pass

    def local_host(self) -> bool:
        port = self.server.server_address[1]
        return self.headers.get("Host") in (f"127.0.0.1:{port}", f"localhost:{port}")

    def send(self, status: int, data: bytes, kind: str) -> None:
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.end_headers()
        self.wfile.write(data)

    def end_headers(self) -> None:
        self.send_header("X-Frame-Options", "DENY")
        super().end_headers()


class Preview(Local):
    def do_GET(self) -> None:
        if not self.local_host():
            return self.send(403, b"Forbidden", "text/plain")
        super().do_GET()

    do_HEAD = do_GET

    def end_headers(self) -> None:
        self.send_header("Cache-Control", "no-store")
        super().end_headers()


class Editor(Local):
    def answer(self, value, status: int = 200) -> None:
        self.send(status, json.dumps(value).encode("utf-8"), "application/json")

    def handle_api(self, route) -> None:
        url = urlsplit(self.path)
        q = {k: v[0] for k, v in parse_qs(url.query).items()}
        # Changes need the header, which another page can't send here without permission.
        given = self.headers.get("X-Token") or (q.get("t") if self.command == "GET" else None)
        if not self.local_host() or not secrets.compare_digest((given or "").encode(), TOKEN.encode()):
            return self.answer({"error": "This editor only answers the window it opened."}, 403)
        try:
            with LOCK:
                route(url.path, q)
        except Refuse as e:
            self.answer({"error": str(e)}, 409)
        except Exception as e:
            self.answer({"error": f"{type(e).__name__}: {e}"}, 500)

    def do_GET(self) -> None:
        self.handle_api(self.get)

    def do_POST(self) -> None:
        self.handle_api(self.post)

    def do_HEAD(self) -> None:
        self.send(405, b"", "text/plain")

    def get(self, path: str, q: dict) -> None:
        if path == "/":
            page = (SITE / "editor.html").read_text(encoding="utf-8").replace("__TOKEN__", TOKEN)
            self.send(200, page.encode("utf-8"), "text/html; charset=utf-8")
        elif path == "/api/games":
            self.answer({"games": [{"slug": s, "title": g.title} for s, g in GAMES.items()],
                         "preview": preview_url})
        elif path == "/api/home":
            self.answer(parts_of(CONTENT / "home.md", ["Kicker", "Search description"], ("Intro", "About")))
        elif path == "/api/pitch":
            self.answer(parts_of(game_file(q["game"], "PITCH.md"), ["Tagline", "Blurb"], PITCH_SECTIONS))
        elif path == "/api/posts":
            self.answer(list_posts(q["game"]))
        elif path == "/api/post":
            self.answer(get_post(q["game"], q["post"]))
        elif path == "/style.css":
            self.send(200, (SITE / "style.css").read_bytes(), "text/css; charset=utf-8")
        elif path == "/milkdown.js":
            self.send(200, (VENDOR / "milkdown.js").read_bytes(), "text/javascript; charset=utf-8")
        elif path == "/api/pictures":
            self.answer(kit_pictures(q["game"]))
        elif path == "/picture":
            f = picture_path(q["game"], q["ref"])
            self.send(200, f.read_bytes(), self.guess_type(str(f)))
        else:
            self.answer({"error": "Not found"}, 404)

    def post(self, path: str, q: dict) -> None:
        data = self.rfile.read(int(self.headers.get("Content-Length", 0)))
        if path == "/api/upload":
            return self.answer({"ref": add_picture(q["game"], q["name"], data)})
        d = json.loads(data or b"{}")
        if path == "/api/home":
            save_parts(CONTENT / "home.md", d["version"], d["values"], ("Intro", "About"), "home", d.get("looks"))
            self.answer({})
        elif path == "/api/pitch":
            save_parts(game_file(d["game"], "PITCH.md"), d["version"], d["values"], PITCH_SECTIONS, "pitch",
                       d.get("looks"))
            self.answer({})
        elif path == "/api/post":
            self.answer({"post": save_post(d["game"], d["post"], d.get("version", ""),
                                           d["date"], d["title"], d["body"], d.get("looks"))})
        elif path == "/api/merge":
            # what a save would write for this text, so the Text view shows the file's own wording
            self.answer({"text": blocks.merge(d["original"], d["text"], d["kind"])})
        elif path == "/api/preview":
            build_site("--out", str(PREVIEW))
            self.answer({"url": preview_url})
        elif path == "/api/review":
            self.answer(review())
        elif path == "/api/publish":
            self.answer({"message": publish(d["id"], d.get("pictures", {}))})
        else:
            self.answer({"error": "Not found"}, 404)


class Server(ThreadingHTTPServer):
    daemon_threads = True
    # The default backlog of 5 lets Windows refuse some of the browser's parallel connections under load,
    # which the page reports as "The editor isn't running any more".
    request_queue_size = 128


def serve(handler, port: int = 0) -> Server:
    server = Server(("127.0.0.1", port), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


def main() -> None:
    global preview_url, PREVIEW
    parser = argparse.ArgumentParser(description="Edit the site in your browser.")
    parser.add_argument("--no-browser", action="store_true", help="print the address instead of opening it")
    args = parser.parse_args()

    # Closing the window skips any cleanup, so earlier sessions' previews are cleared here.
    for old in Path(tempfile.gettempdir()).glob("bdp-preview-*"):
        if time.time() - old.stat().st_mtime > 86400:
            shutil.rmtree(old, ignore_errors=True)
    PREVIEW = Path(tempfile.mkdtemp(prefix="bdp-preview-")) / "site"
    PREVIEW.mkdir()
    preview = serve(lambda *a: Preview(*a, directory=str(PREVIEW)))
    preview_url = f"http://127.0.0.1:{preview.server_address[1]}/"
    editor = serve(Editor)
    url = f"http://127.0.0.1:{editor.server_address[1]}/?t={TOKEN}"
    print("The site editor is running. Keep this window open while you edit; close it to stop.")
    print(url, flush=True)
    if not args.no_browser:
        webbrowser.open(url)
    try:
        threading.Event().wait()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
