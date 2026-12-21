"""The editor against a throwaway copy of the site, its own git remote and its own press kit.

    python -m unittest test_editor

The words are the site's real content files; the pictures are small ones made at
every path those files point at, so no real press kit is needed.
"""
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
import urllib.error
import urllib.request
from pathlib import Path

from PIL import Image

import build

HERE = Path(__file__).resolve().parent


def run(folder, *args):
    return subprocess.run(args, cwd=folder, check=True, capture_output=True, encoding="utf-8").stdout


def make_kit(kit: Path, content: Path) -> None:
    wanted = []
    for g in build.GAMES:
        wanted += [kit / g.slug / s for s in [g.hero, *g.gallery] if s]
        for name in ("DEVLOG.md", "RETROSPECTIVE.md"):
            f = content / g.slug / name
            if f.exists():
                for ref in re.findall(r"!\[[^\]]*\]\(([^)\s]+)\)", f.read_text(encoding="utf-8")):
                    wanted.append(Path(os.path.normpath(kit / g.slug / "devlog" / ref)))
    for path in wanted:
        path.parent.mkdir(parents=True, exist_ok=True)
        # the same name gives the same picture, as copies in the real kit do
        colour = tuple(hashlib.sha256(path.stem.encode()).digest()[:3])
        Image.new("RGB", (8, 8), colour).save(path, "PNG" if path.suffix == ".png" else None)


class Editor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = Path(tempfile.mkdtemp(prefix="bdp-test-"))
        seed = cls.temp / "seed" / "site"
        shutil.copytree(HERE / "content", seed / "content")
        for name in ("build.py", "editor.py", "editor.html", "style.css", ".gitignore"):
            shutil.copy(HERE / name, seed / name)
        make_kit(seed.parent, seed / "content")
        run(seed, sys.executable, "build.py")
        run(seed, "git", "init", "-q", "-b", "main")
        run(seed, "git", "add", "-A")
        run(seed, "git", "commit", "-q", "-m", "start")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.temp, ignore_errors=True)

    def setUp(self):
        root = Path(tempfile.mkdtemp(dir=self.temp))
        shutil.copytree(self.temp / "seed", root / "kit")
        self.site = root / "kit" / "site"
        self.remote, self.other = root / "remote.git", root / "other"
        run(root, "git", "clone", "-q", "--bare", str(self.site), str(self.remote))
        run(self.site, "git", "remote", "add", "origin", str(self.remote))
        run(self.site, "git", "fetch", "-q", "origin")
        run(root, "git", "clone", "-q", str(self.remote), str(self.other))
        (root / "tmp").mkdir()
        self.server = subprocess.Popen(
            [sys.executable, "editor.py", "--no-browser"], cwd=self.site, stdout=subprocess.PIPE,
            encoding="utf-8", env=os.environ | {"PYTHONUNBUFFERED": "1", "TEMP": str(root / "tmp"),
                                                "TMP": str(root / "tmp"), "TMPDIR": str(root / "tmp")})
        self.addCleanup(self.server.communicate)
        self.addCleanup(self.server.kill)
        self.server.stdout.readline()
        self.base, self.token = self.server.stdout.readline().strip().split("/?t=")

    def ask(self, path, body=None, headers=None):
        req = urllib.request.Request(
            self.base + path, None if body is None else json.dumps(body).encode(),
            {"X-Token": self.token} if headers is None else headers)
        try:
            with urllib.request.urlopen(req, timeout=120) as res:
                return res.status, json.loads(res.read())
        except urllib.error.HTTPError as e:
            with e:
                raw = e.read()
            return e.code, json.loads(raw)

    def ok(self, path, body=None):
        status, data = self.ask(path, body)
        self.assertEqual(status, 200, data)
        return data

    def set_kicker(self, value):
        form = self.ok("/api/home")
        self.ok("/api/home", {"version": form["version"], "values": {"Kicker": value}})

    def change_online(self, file, old, new):
        path = self.other / file
        text = path.read_text(encoding="utf-8")
        self.assertIn(old, text)
        path.write_text(text.replace(old, new), encoding="utf-8")
        run(self.other, "git", "commit", "-qam", "online change")
        run(self.other, "git", "push", "-q")

    def online(self, file):
        return run(self.remote, "git", "show", f"main:{file}")

    def publish(self):
        return self.ask("/api/publish", {"id": self.ok("/api/review", {})["id"]})

    def assert_kept_unpublished(self, head, remote_head, kicker):
        self.assertEqual(run(self.site, "git", "rev-parse", "HEAD"), head)
        self.assertEqual(run(self.remote, "git", "rev-parse", "main"), remote_head)
        self.assertIn(kicker, (self.site / "content" / "home.md").read_text(encoding="utf-8"))
        self.assertEqual(run(self.site, "git", "status", "--porcelain").strip(), "M content/home.md")

    # Intent: "a Publish button that ... commits and pushes ..., pulling newer changes first
    # and never overwriting them"
    def test_publish_keeps_a_newer_online_change(self):
        self.change_online("content/dwarf-game/PITCH.md", "**Tagline:**", "**Tagline:** Online words.")
        self.set_kicker("Local words")
        status, data = self.publish()
        self.assertEqual(status, 200, data)
        self.assertIn("Local words", self.online("docs/index.html"))
        self.assertIn("Online words.", self.online("docs/games/dwarf-game/index.html"))
        self.assertEqual(run(self.site, "git", "status", "--porcelain"), "")

    def test_publish_stops_when_the_same_text_changed_online(self):
        self.change_online("content/home.md", "Indie game studio", "Online kicker")
        self.set_kicker("Local kicker")
        head, remote_head = run(self.site, "git", "rev-parse", "HEAD"), run(self.remote, "git", "rev-parse", "main")
        status, data = self.publish()
        self.assertEqual(status, 409, data)
        self.assertIn("content/home.md", data["error"])
        self.assert_kept_unpublished(head, remote_head, "Local kicker")

    # Intent: "commits and pushes through the repository's normal protections"
    def test_a_rejected_push_keeps_the_edit(self):
        hook = self.remote / "hooks" / "pre-receive"
        hook.write_text("#!/bin/sh\necho protected branch >&2\nexit 1\n", newline="\n")
        hook.chmod(0o755)
        self.set_kicker("Refused kicker")
        head, remote_head = run(self.site, "git", "rev-parse", "HEAD"), run(self.remote, "git", "rev-parse", "main")
        status, data = self.publish()
        self.assertEqual(status, 409, data)
        self.assertIn("protected branch", data["error"])
        self.assert_kept_unpublished(head, remote_head, "Refused kicker")

    def test_publish_does_not_overwrite_a_hand_edit_in_docs(self):
        page = self.site / "docs" / "index.html"
        page.write_text(page.read_text(encoding="utf-8") + "<!-- by hand -->\n", encoding="utf-8")
        self.set_kicker("Local kicker")
        status, data = self.publish()
        self.assertEqual(status, 409, data)
        self.assertIn("by hand", page.read_text(encoding="utf-8"))

    # Intent: "devlog posts (add, edit, date)"
    def test_adding_and_editing_posts_leaves_the_others_alone(self):
        path = self.site / "content" / "y2k" / "DEVLOG.md"
        before = path.read_bytes()
        new = {"game": "y2k", "post": "new", "date": "12 October 2026", "title": "Added", "body": "Words."}
        added = self.ok("/api/post", new)["post"]
        after = path.read_bytes()
        start = after.index(b"## 12 October 2026: Added")
        self.assertEqual(after[:start] + after[after.index(b"## ", start + 3):], before)
        post = self.ok(f"/api/post?game=y2k&post={added}")
        self.ok("/api/post", {**new, "post": added, "version": post["version"], "date": "13 October 2026"})
        self.assertEqual(path.read_bytes(), after.replace(b"## 12 October 2026: Added", b"## 13 October 2026: Added"))

    def test_text_that_would_lose_a_post_is_refused(self):
        path = self.site / "content" / "y2k" / "DEVLOG.md"
        before = path.read_bytes()
        good = {"game": "y2k", "post": "new", "date": "5 October 2026", "title": "T", "body": "Words."}
        for wrong in ({"date": "Octobr 5 2026"}, {"date": "31 February 2026"}, {"body": "A\n\n## B"}):
            with self.subTest(wrong=wrong):
                status, data = self.ask("/api/post", {**good, **wrong})
                self.assertEqual(status, 409, data)
        self.assertEqual(path.read_bytes(), before)

    def test_a_file_changed_on_disk_is_not_overwritten(self):
        form = self.ok("/api/home")
        path = self.site / "content" / "home.md"
        path.write_bytes(path.read_bytes() + b"\n")
        status, data = self.ask("/api/home", {"version": form["version"], "values": {"Kicker": "Stale"}})
        self.assertEqual(status, 409, data)
        self.assertNotIn(b"Stale", path.read_bytes())

    # Intent: "a small editor that runs only on this PC (bound to localhost)"
    def test_requests_from_elsewhere_are_refused(self):
        forged = {"no token": {}, "wrong token": {"X-Token": "guess"},
                  "renamed host": {"X-Token": self.token, "Host": "evil.example"}}
        for name, headers in forged.items():
            with self.subTest(name):
                self.assertEqual(self.ask("/api/home", headers=headers)[0], 403)
        status, _ = self.ask(f"/api/post?t={self.token}", {}, headers={})  # an address alone can't change anything
        self.assertEqual(status, 403)

    # Intent: "A missing picture must fail the build instead of being dropped"
    def test_a_missing_picture_stops_the_build_and_keeps_the_old_site(self):
        devlog = self.site / "content" / "y2k" / "DEVLOG.md"
        for ref, named in (("img/gone.png", "gone.png"), ("img/two words.png", "two%20words.png")):
            with self.subTest(ref=ref):
                devlog.write_bytes(devlog.read_bytes() + f"\n\n![x]({ref})\n".encode())
                old = (self.site / "docs" / "index.html").read_bytes()
                done = subprocess.run([sys.executable, "build.py"], cwd=self.site, capture_output=True, text=True)
                self.assertNotEqual(done.returncode, 0)
                self.assertIn("Missing picture", done.stderr)
                self.assertEqual((self.site / "docs" / "index.html").read_bytes(), old)
                self.assertFalse((self.site / "docs.building").exists())
                run(self.site, "git", "checkout", "-q", "content")


if __name__ == "__main__":
    unittest.main()
