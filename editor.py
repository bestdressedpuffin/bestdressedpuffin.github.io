"""A small editor for the site that runs only on this PC.

    python editor.py        # or double-click "Edit site.cmd"

It edits the files in ./content/, adds pictures to the press kit, previews the
built site and publishes with git.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import os
import re
import secrets
import subprocess
import sys
import tempfile
import threading
import webbrowser
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from PIL import Image

import build

SITE = build.SITE
CONTENT = build.CONTENT
KIT = build.KIT
BRANCH = "main"  # the branch GitHub Pages serves
PICTURE_TYPES = {".jpg", ".jpeg", ".png", ".gif", ".webp"}
PITCH_SECTIONS = ("Pitch", "Where it's at", "The details")
PREVIEW = Path(tempfile.gettempdir()) / "bdp-editor-preview" / "site"
TOKEN = secrets.token_urlsafe(24)
GAMES = {g.slug: g for g in build.GAMES}
LOCK = threading.Lock()  # saves, builds and publishing share the same files
preview_url = ""


class Refuse(Exception):
    """Something the person has to put right; the message is shown as is."""


# ---------------------------------------------------------------- content files

def version_of(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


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


def body_text(value: str, name: str) -> str:
    value = clean(value)
    if not value:
        raise Refuse(f"{name} is empty.")
    # build.py starts a new post or section at every such line, even inside a code block
    if re.search(r"^## ", value, flags=re.M):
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


def save_parts(path: Path, version: str, values: dict, sections: tuple[str, ...]) -> None:
    old, nl = read_for_save(path, version)
    text = old
    for name, value in values.items():
        is_section = name in sections
        m = (section_span if is_section else field_span)(text, name)
        if not m:
            raise Refuse(f"{path.name} has no \"{name}\" to change.")
        value = body_text(value, name) if is_section else one_line(value, name)
        raw = m.group("value")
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
    body = re.sub(r"\n-{3,}\s*$", "", rest.strip())
    return {"date": label, "title": title, "body": body.rstrip()}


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
        posts.append({"id": "retro", "date": "15 December 2026", "title": "How it started, how it's going"})
    return posts


def get_post(slug: str, post: str) -> dict:
    if post == "retro":
        text, _, version = read(game_file(slug, "RETROSPECTIVE.md"))
        return {"version": version, "date": "15 December 2026", "title": "How it started, how it's going",
                "body": re.sub(r"^# .*\n", "", text, count=1).strip(), "fixed": True}
    text, _, version = read(game_file(slug, "DEVLOG.md"))
    return {"version": version, **parse_section(split_devlog(text)[1][int(post)])}


def save_post(slug: str, post: str, version: str, date: str, title: str, body: str) -> str:
    """Change one post, or add one when post is "new". Returns the post's id."""
    body = body_text(body, "The post")
    if post == "retro":
        path = game_file(slug, "RETROSPECTIVE.md")
        old, nl = read_for_save(path, version)
        head = re.match(r"(# .*\n)?\s*", old).group()
        if body != old[len(head):].strip():
            save(path, old, head + body + "\n", nl)
        return post
    path = game_file(slug, "DEVLOG.md")
    if post == "new":
        old, nl, _ = read(path)
    else:
        old, nl = read_for_save(path, version)
    intro, sections = split_devlog(old)
    if post == "new":
        section = f"{heading_for(date, title)}\n\n{body}\n\n"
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
    heading = (raw.partition("\n")[0] if (date, title) == (was["date"], was["title"])
               else heading_for(date, title))
    # keep the separator and blank lines that sat between this post and the next
    tail = re.search(r"(\n+-{3,})?\s*\Z", raw).group()
    sections[int(post)] = f"{heading}\n\n{body}{tail}"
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
            if f.suffix.lower() not in PICTURE_TYPES or re.search(r"[\s()]", ref):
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
    # The site names web copies by the name without its ending, so x.png and x.jpg would collide.
    taken = {Path(p["ref"]).stem.lower() for p in kit_pictures(slug)}
    if stem.lower() in taken:
        raise Refuse(f"The press kit already has a picture called {stem}. Rename yours and add it again.")
    folder.mkdir(parents=True, exist_ok=True)
    with open(folder / (stem + suffix), "xb") as f:
        f.write(data)
    return f"img/{stem}{suffix}"


def picture_path(slug: str, ref: str) -> Path:
    if not any(p["ref"] == ref for p in kit_pictures(slug)):
        raise Refuse("No such picture.")
    return KIT / slug / "devlog" / ref


# ---------------------------------------------------------------- build and publish

def build_site(target: Path) -> None:
    # A separate process: build.py keeps state between calls, and may itself have just been pulled.
    done = subprocess.run([sys.executable, str(SITE / "build.py"), "--out", str(target)],
                          capture_output=True, text=True, errors="replace",
                          env=os.environ | {"PYTHONIOENCODING": "utf-8"}, encoding="utf-8")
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
    a, b = files_under(old), files_under(new)
    return ([f"added {n}" for n in sorted(b.keys() - a.keys())]
            + [f"removed {n}" for n in sorted(a.keys() - b.keys())]
            + [f"changed {n}" for n in sorted(a.keys() & b.keys()) if a[n] != b[n]])


def git(*args: str, check: bool = True) -> str:
    done = subprocess.run(["git", "-c", "core.quotepath=off", *args], cwd=SITE, capture_output=True,
                          encoding="utf-8", errors="replace",
                          env=os.environ | {"GIT_TERMINAL_PROMPT": "0", "GIT_EDITOR": "true"})
    if check and done.returncode:
        raise Refuse(f"git {args[0]} didn't work:\n{(done.stderr or done.stdout).strip()[-1500:]}")
    return done.stdout


CONTENT_FILES = ":(glob)content/**/*.md"


def edited() -> str:
    """The unpublished changes to the words, as a diff (new files included)."""
    diff = git("diff", "HEAD", "--", CONTENT_FILES)
    for name in git("ls-files", "--others", "--exclude-standard", "--", CONTENT_FILES).splitlines():
        diff += f"new file: {name}\n{(SITE / name).read_text(encoding='utf-8')}\n"
    return diff


def check_ready() -> None:
    if git("rev-parse", "--abbrev-ref", "HEAD").strip() != BRANCH:
        raise Refuse(f"The site folder isn't on the {BRANCH} branch, so nothing can be published from it.")
    git_dir = Path(git("rev-parse", "--absolute-git-dir").strip())
    if any((git_dir / n).exists() for n in ("rebase-merge", "rebase-apply", "MERGE_HEAD")):
        raise Refuse("The site folder has a half-finished merge. It needs sorting out in git first.")
    others = git("status", "--porcelain", "--untracked-files=no", "--", ".",
                 ":(exclude)docs", ":(exclude,glob)content/**/*.md").strip()
    if others:
        raise Refuse("Files the editor doesn't publish have changes. Commit or undo them first:\n" + others)


def docs_dirty() -> bool:
    return bool(git("status", "--porcelain", "--", "docs").strip())


def restore_docs() -> None:
    git("checkout", "-q", "HEAD", "--", "docs")
    git("clean", "-qfd", "--", "docs")


def review_id(diff: str) -> str:
    heads = git("rev-parse", "HEAD", f"origin/{BRANCH}")
    return hashlib.sha256((heads + diff).encode("utf-8")).hexdigest()


def review() -> dict:
    check_ready()
    git("fetch", "-q", "origin", BRANCH)
    diff = edited()
    build_site(PREVIEW)
    return {"id": review_id(diff), "diff": diff,
            "pages": differences(PREVIEW, SITE / "docs"),
            "incoming": git("log", "--format=%an: %s", f"HEAD..origin/{BRANCH}").splitlines(),
            "unsent": git("log", "--format=%an: %s", f"origin/{BRANCH}..HEAD").splitlines()}


def publish(reviewed: str) -> str:
    """Commit the words, take in newer changes, rebuild, push. All or nothing:
    on any failure the edits are back as uncommitted changes."""
    check_ready()
    git("fetch", "-q", "origin", BRANCH)
    if review_id(edited()) != reviewed:
        raise Refuse("Something changed since you reviewed (here or online). Review again, then publish.")
    if docs_dirty():
        # A leftover local build is safe to redo; anything else in docs/ would be lost.
        build_site(PREVIEW)
        if differences(PREVIEW, SITE / "docs"):
            raise Refuse("docs/ has changes that didn't come from building the site, and publishing "
                         "would overwrite them. Move them into content/ or undo them first.")
        restore_docs()

    ours = False  # whether the newest commit is the one made here
    try:
        if git("status", "--porcelain", "--", CONTENT_FILES).strip():
            names = [line[3:] for line in git("status", "--porcelain", "--", CONTENT_FILES).splitlines()]
            git("add", "--", CONTENT_FILES)
            what = ", ".join(n.removeprefix("content/").removesuffix(".md") for n in names)
            git("commit", "-q", "-m", f"chore(content): update {what}"[:100], "--", CONTENT_FILES)
            ours = True
        try:
            git("rebase", "-q", f"origin/{BRANCH}")
        except Refuse:
            clashed = git("diff", "--name-only", "--diff-filter=U").strip()
            git("rebase", "--abort", check=False)
            if not clashed:
                raise
            raise Refuse("The online copy changed the same text you did, so nothing was published. "
                         f"Your edits are still here and the online change is untouched:\n{clashed}")
        build_site(SITE / "docs")
        # an unchanged site differs only in the feed's build time
        pages = git("status", "--porcelain", "--", "docs").split()
        if pages and (ours or pages != ["M", "docs/feed.xml"]):
            git("add", "-A", "--", "docs")
            if ours:
                git("commit", "-q", "--amend", "--no-edit")
            else:
                git("commit", "-q", "-m", "chore(site): rebuild pages", "--", "docs")
                ours = True
        else:
            restore_docs()
        if not git("log", "--format=%h", f"origin/{BRANCH}..HEAD").strip():
            return "Nothing new to publish. Your copy is up to date."
        git("push", "-q", "origin", f"HEAD:{BRANCH}")
    except Exception:
        if ours:
            git("reset", "-q", "HEAD~1")
        restore_docs()
        raise
    return "Published. The live site updates in a minute or two."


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
            save_parts(CONTENT / "home.md", d["version"], d["values"], ("Intro", "About"))
            self.answer({})
        elif path == "/api/pitch":
            save_parts(game_file(d["game"], "PITCH.md"), d["version"], d["values"], PITCH_SECTIONS)
            self.answer({})
        elif path == "/api/post":
            self.answer({"post": save_post(d["game"], d["post"], d.get("version", ""),
                                           d["date"], d["title"], d["body"])})
        elif path == "/api/preview":
            build_site(PREVIEW)
            self.answer({"url": preview_url})
        elif path == "/api/review":
            self.answer(review())
        elif path == "/api/publish":
            self.answer({"message": publish(d["id"])})
        else:
            self.answer({"error": "Not found"}, 404)


class Server(ThreadingHTTPServer):
    daemon_threads = True


def serve(handler, port: int = 0) -> Server:
    server = Server(("127.0.0.1", port), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


def main() -> None:
    global preview_url
    parser = argparse.ArgumentParser(description="Edit the site in your browser.")
    parser.add_argument("--no-browser", action="store_true", help="print the address instead of opening it")
    args = parser.parse_args()

    PREVIEW.mkdir(parents=True, exist_ok=True)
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
