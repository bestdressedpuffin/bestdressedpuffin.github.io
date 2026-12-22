"""The editor against a throwaway copy of the site, its own git remote and its own press kit.

    python -m unittest test_editor

The words are the site's real content files, cut to a few posts per game so each
build is quick; the pictures are small ones made at every path those files point
at, so no real press kit is needed.
"""
import hashlib
import base64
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


def trim(content: Path) -> None:
    for devlog in content.glob("*/DEVLOG.md"):
        first, *posts = re.split(r"^(?=## )", devlog.read_text(encoding="utf-8"), flags=re.M)
        extra = {"y2k": ("## 7 October", "## 23 October"), "skyfront-dreadnought": ("## 22 August",)}
        kept = posts[:2] + [p for p in posts[2:] if p.startswith(extra.get(devlog.parent.name, ()))]
        devlog.write_text(first + "".join(kept), encoding="utf-8")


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
        for name in ("build.py", "blocks.py", "editor.py", "editor.html", "style.css", ".gitignore"):
            shutil.copy(HERE / name, seed / name)
        (seed / "vendor").mkdir()
        shutil.copy(HERE / "vendor" / "milkdown.js", seed / "vendor" / "milkdown.js")
        trim(seed / "content")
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
        status, data = self.ask("/api/review", {})
        return self.ask("/api/publish", {"id": data["id"]}) if status == 200 else (status, data)

    def online_bytes(self, file):
        return subprocess.run(["git", "show", f"main:{file}"], cwd=self.remote, check=True,
                              capture_output=True).stdout

    def published_picture(self):
        """A published picture: its path here and the press kit file it was made from."""
        published = sorted((self.site / "docs" / "img" / "y2k").glob("*.jpg"))[0]
        return published, next((self.site.parent / "y2k").rglob(published.stem + ".*"))

    def replace_online(self, published):
        picture = self.other / published.relative_to(self.site)
        Image.new("RGB", (8, 8), "purple").save(picture)
        run(self.other, "git", "commit", "-qam", "online picture")
        run(self.other, "git", "push", "-q")
        return picture.read_bytes()

    def commit_picture(self, published, make):
        """A commit made here, not yet online, holding what make leaves at the published path."""
        make()
        run(self.site, "git", "commit", "-qam", "local picture")

    def choose(self, name, choice):
        review = self.ok("/api/review", {})
        self.assertEqual([c["name"] for c in review["choices"]], [name])
        self.assertNotEqual(review["choices"][0]["website"], review["choices"][0]["kit"])
        return self.ask("/api/publish", {"id": review["id"], "pictures": {name: choice}})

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

    def test_publish_does_not_overwrite_a_page_edited_by_hand_online(self):
        self.change_online("docs/games/y2k/index.html", "</main>", "<!-- by hand --></main>")
        self.set_kicker("Local kicker")
        head, remote_head = run(self.site, "git", "rev-parse", "HEAD"), run(self.remote, "git", "rev-parse", "main")
        status, data = self.publish()
        self.assertEqual(status, 409, data)
        self.assertIn("games/y2k/index.html", data["error"])
        self.assert_kept_unpublished(head, remote_head, "Local kicker")

    # Intent: "a Publish button that shows what changed"
    def test_a_picture_changed_after_the_review_needs_a_new_review(self):
        self.set_kicker("Local kicker")
        reviewed = self.ok("/api/review", {})["id"]
        remote_head = run(self.remote, "git", "rev-parse", "main")
        picture = self.site.parent / build.GAMES[0].slug / build.GAMES[0].hero
        Image.new("RGB", (9, 9), "red").save(picture)
        status, data = self.ask("/api/publish", {"id": reviewed})
        self.assertEqual(status, 409, data)
        self.assertEqual(run(self.remote, "git", "rev-parse", "main"), remote_head)

    def test_a_rejected_push_of_an_edit_already_online_changes_nothing_here(self):
        self.change_online("content/home.md", "Indie game studio", "Same words")
        hook = self.remote / "hooks" / "pre-receive"
        hook.write_text("#!/bin/sh\nexit 1\n", newline="\n")
        hook.chmod(0o755)
        self.set_kicker("Same words")
        head, remote_head = run(self.site, "git", "rev-parse", "HEAD"), run(self.remote, "git", "rev-parse", "main")
        status, data = self.publish()
        self.assertEqual(status, 409, data)
        self.assert_kept_unpublished(head, remote_head, "Same words")

    # Intent: "Page addresses ... must not change"
    def test_a_published_post_keeps_its_address_when_its_date_changes(self):
        posts = self.ok("/api/posts?game=y2k")
        post = next(p for p in posts if p["date"] == "23 October 2026")
        loaded = self.ok(f"/api/post?game=y2k&post={post['id']}")
        self.ok("/api/post", {"game": "y2k", "post": post["id"], "version": loaded["version"],
                              "date": "24 October 2026", "title": "Renamed", "body": loaded["body"]})
        status, data = self.publish()
        self.assertEqual(status, 200, data)
        page = self.online("docs/devlog/y2k/2026-10-23-a-mandatory-orientation-video/index.html")
        self.assertIn("<h1>Renamed</h1>", page)
        self.assertIn("24 October 2026", page)

    def test_publish_does_not_overwrite_a_hand_edit_already_pulled(self):
        self.change_online("docs/games/y2k/index.html", "</main>", "<!-- by hand --></main>")
        run(self.site, "git", "pull", "-q", "origin", "main")
        self.set_kicker("Local kicker")
        head, remote_head = run(self.site, "git", "rev-parse", "HEAD"), run(self.remote, "git", "rev-parse", "main")
        status, data = self.publish()
        self.assertEqual(status, 409, data)
        self.assertIn("games/y2k/index.html", data["error"])
        self.assert_kept_unpublished(head, remote_head, "Local kicker")

    def test_review_leaves_a_local_build_as_it_was(self):
        self.set_kicker("Local kicker")
        run(self.site, sys.executable, "build.py")
        built = (self.site / "docs" / "index.html").read_bytes()
        self.ok("/api/review", {})
        self.assertEqual((self.site / "docs" / "index.html").read_bytes(), built)

    def test_a_save_made_while_publishing_is_kept(self):
        home = self.site / "content" / "home.md"
        hook = self.remote / "hooks" / "pre-receive"
        hook.write_text(f"#!/bin/sh\necho 'Saved meanwhile.' >> '{home.as_posix()}'\n", newline="\n")
        hook.chmod(0o755)
        self.set_kicker("Sent kicker")
        status, data = self.publish()
        self.assertEqual(status, 200, data)
        self.assertIn("content/home.md", data["message"])
        self.assertIn("Saved meanwhile.", home.read_text(encoding="utf-8"))
        self.assertIn("Sent kicker", self.online("content/home.md"))
        self.assertNotIn("Saved meanwhile.", self.online("content/home.md"))

    def test_review_shows_an_unsent_change_to_another_file(self):
        style = self.site / "style.css"
        style.write_text(style.read_text(encoding="utf-8") + "/* unsent rule */\n", encoding="utf-8")
        run(self.site, "git", "commit", "-qam", "tweak")
        self.assertIn("unsent rule", self.ok("/api/review", {})["diff"])

    def test_a_picture_outside_the_game_folders_changed_after_review_needs_a_new_review(self):
        shared = self.site.parent / "shared.png"
        Image.new("RGB", (8, 8), "blue").save(shared)
        self.ok("/api/post", {"game": "y2k", "post": "new", "date": "12 October 2026", "title": "Shared",
                              "body": "![x](../../shared.png)"})
        reviewed = self.ok("/api/review", {})["id"]
        Image.new("RGB", (8, 8), "red").save(shared)
        status, data = self.ask("/api/publish", {"id": reviewed})
        self.assertEqual(status, 409, data)

    # Intent: "pictures from the press kit; Pictures stay in the press kit"
    def test_a_picture_folder_leading_outside_the_kit_takes_no_upload(self):
        folder = self.site.parent / "y2k" / "devlog" / "img"
        outside = self.site.parent.parent / "elsewhere"
        shutil.move(folder, outside)
        if os.name == "nt":
            run(self.site, "cmd", "/c", "mklink", "/J", str(folder), str(outside))
        else:
            folder.symlink_to(outside, target_is_directory=True)
        req = urllib.request.Request(self.base + "/api/upload?game=y2k&name=new.png",
                                     (outside / os.listdir(outside)[0]).read_bytes(), {"X-Token": self.token})
        with self.assertRaises(urllib.error.HTTPError) as refused:
            urllib.request.urlopen(req, timeout=120)
        refused.exception.close()
        self.assertEqual(refused.exception.code, 409)
        self.assertFalse((outside / "new.png").exists())

    # Intent: "Page addresses ... must not change"
    def test_two_posts_claiming_one_address_stop_the_build(self):
        devlog = self.site / "content" / "y2k" / "DEVLOG.md"
        for day in ("1", "2"):
            devlog.write_bytes(devlog.read_bytes()
                               + f"\n## {day} November 2026: Twin\n<!-- address: same -->\n\nWords.\n".encode())
        done = subprocess.run([sys.executable, "build.py"], cwd=self.site, capture_output=True, text=True)
        self.assertNotEqual(done.returncode, 0)
        self.assertIn("claim the web address same", done.stderr)

    def test_a_page_edited_while_publishing_leaves_the_folder_alone(self):
        page = self.site / "docs" / "index.html"
        hook = self.remote / "hooks" / "pre-receive"
        hook.write_text(f"#!/bin/sh\necho '<!-- meanwhile -->' >> '{page.as_posix()}'\n", newline="\n")
        hook.chmod(0o755)
        self.set_kicker("Sent kicker")
        head = run(self.site, "git", "rev-parse", "HEAD")
        status, data = self.publish()
        self.assertEqual(status, 200, data)
        self.assertIn("left as it is", data["message"])
        self.assertIn("<!-- meanwhile -->", page.read_text(encoding="utf-8"))
        self.assertEqual(run(self.site, "git", "rev-parse", "HEAD"), head)
        self.assertIn("Sent kicker", self.online("content/home.md"))

    def assert_refused_for(self, page):
        run(self.site, "git", "pull", "-q", "origin", "main")
        self.set_kicker("Local kicker")
        head, remote_head = run(self.site, "git", "rev-parse", "HEAD"), run(self.remote, "git", "rev-parse", "main")
        status, data = self.publish()
        self.assertEqual(status, 409, data)
        self.assertIn(page, data["error"])
        self.assert_kept_unpublished(head, remote_head, "Local kicker")

    def test_publish_does_not_overwrite_a_feed_entry_edited_by_hand(self):
        self.change_online("docs/feed.xml", "</entry>", "<summary>By hand</summary></entry>")
        self.assert_refused_for("docs/feed.xml")

    # Intent: "Show both pictures and let me choose"
    def test_a_picture_replaced_online_is_kept_when_chosen(self):
        published, source = self.published_picture()
        name = published.relative_to(self.site).as_posix()
        theirs = self.replace_online(published)
        Image.new("RGB", (8, 8), "green").save(source)  # a version the repository has never held
        remote_head = run(self.remote, "git", "rev-parse", "main")
        status, data = self.publish()
        self.assertEqual(status, 409, data)
        self.assertEqual(run(self.remote, "git", "rev-parse", "main"), remote_head)
        offered = self.ok("/api/review", {})
        self.assertNotIn(name.removeprefix("docs/"), " ".join(offered["pages"]))
        kit = base64.b64decode(offered["choices"][0]["kit"].split(",")[1])
        unchosen = subprocess.run(["git", "hash-object", "--stdin"], cwd=self.remote, input=kit, check=True,
                                  capture_output=True).stdout.decode().strip()
        status, data = self.choose(name, "website")
        self.assertEqual(status, 200, data)
        self.assertNotIn(unchosen, run(self.remote, "git", "rev-list", "--objects", "main"))
        self.assertEqual(self.online_bytes(name), theirs)
        self.assertEqual(published.read_bytes(), theirs)

    def test_an_unsent_commit_with_its_own_picture_stops_publishing(self):
        published, _ = self.published_picture()
        self.commit_picture(published, lambda: Image.new("RGB", (8, 8), "purple").save(published))
        head, remote_head = run(self.site, "git", "rev-parse", "HEAD"), run(self.remote, "git", "rev-parse", "main")
        status, data = self.ask("/api/review", {})
        self.assertEqual(status, 409, data)
        self.assertIn(published.name, data["error"])
        self.assertEqual(run(self.site, "git", "rev-parse", "HEAD"), head)
        self.assertEqual(run(self.remote, "git", "rev-parse", "main"), remote_head)

    def assert_review_refused(self, words):
        head, remote_head = run(self.site, "git", "rev-parse", "HEAD"), run(self.remote, "git", "rev-parse", "main")
        status, data = self.ask("/api/review", {})
        self.assertEqual(status, 409, data)
        self.assertIn(words, data["error"])
        self.assertEqual(run(self.site, "git", "rev-parse", "HEAD"), head)
        self.assertEqual(run(self.remote, "git", "rev-parse", "main"), remote_head)

    def test_an_unsent_commit_removing_a_used_picture_stops_publishing(self):
        published, _ = self.published_picture()
        self.commit_picture(published, published.unlink)
        self.assert_review_refused(published.name)

    def test_publish_does_not_restore_a_picture_removed_online(self):
        published, _ = self.published_picture()
        name = published.relative_to(self.site).as_posix()
        run(self.other, "git", "rm", "-q", name)
        run(self.other, "git", "commit", "-qm", "remove picture")
        run(self.other, "git", "push", "-q")
        self.set_kicker("Local kicker")
        remote_head = run(self.remote, "git", "rev-parse", "main")
        status, data = self.publish()
        self.assertEqual(status, 409, data)
        self.assertIn(name, data["error"])
        self.assertEqual(run(self.remote, "git", "rev-parse", "main"), remote_head)

    def test_review_moves_no_other_branch(self):
        run(self.site, "git", "config", "rebase.updateRefs", "true")
        (self.site / "style.css").write_text("body{}\n", encoding="utf-8")
        run(self.site, "git", "commit", "-qam", "unsent")
        run(self.site, "git", "branch", "kept")
        self.change_online("content/home.md", "Indie game studio", "Newer studio")
        kept = run(self.site, "git", "rev-parse", "kept")
        self.ok("/api/review", {})
        self.assertEqual(run(self.site, "git", "rev-parse", "kept"), kept)

    def test_an_unsent_merge_commit_stops_publishing(self):
        published, _ = self.published_picture()
        run(self.site, "git", "checkout", "-q", "-b", "side")
        run(self.site, "git", "commit", "-q", "--allow-empty", "-m", "side")
        run(self.site, "git", "checkout", "-q", "main")
        run(self.site, "git", "merge", "-q", "--no-ff", "--no-commit", "side")
        Image.new("RGB", (8, 8), "purple").save(published)  # only the merge itself holds this picture
        run(self.site, "git", "commit", "-qam", "merge side")
        self.change_online("content/home.md", "Indie game studio", "Newer studio")
        self.assert_review_refused("merge commit")

    def test_the_website_picture_cannot_be_kept_over_an_unsent_press_kit_one(self):
        published, source = self.published_picture()
        name = published.relative_to(self.site).as_posix()
        Image.new("RGB", (8, 8), "purple").save(source)
        self.commit_picture(published, lambda: run(self.site, sys.executable, "build.py"))
        remote_head = run(self.remote, "git", "rev-parse", "main")
        status, data = self.choose(name, "website")
        self.assertEqual(status, 409, data)
        self.assertEqual(run(self.remote, "git", "rev-parse", "main"), remote_head)
        self.assertEqual(self.choose(name, "kit")[0], 200)

    def test_a_picture_changed_both_online_and_in_the_kit_is_asked_about(self):
        published, source = self.published_picture()
        name = published.relative_to(self.site).as_posix()
        theirs = self.replace_online(published)
        Image.new("RGB", (8, 8), "green").save(source)
        status, data = self.choose(name, "kit")
        self.assertEqual(status, 200, data)
        self.assertNotEqual(self.online_bytes(name), theirs)

    def test_an_older_press_kit_picture_can_be_put_back(self):
        published, source = self.published_picture()
        name = published.relative_to(self.site).as_posix()
        first, kit_first = published.read_bytes(), source.read_bytes()
        Image.new("RGB", (8, 8), "purple").save(source)
        self.assertEqual(self.choose(name, "kit")[0], 200)
        self.assertNotEqual(self.online_bytes(name), first)
        source.write_bytes(kit_first)
        status, data = self.choose(name, "kit")
        self.assertEqual(status, 200, data)
        self.assertEqual(self.online_bytes(name), first)

    # Intent: "devlog posts (add, edit, date)" and "pictures from the press kit"
    def test_a_picture_taken_out_of_a_post_is_taken_off_the_website(self):
        shared = self.site.parent / "shared.png"
        Image.new("RGB", (8, 8), "blue").save(shared)
        post = {"game": "y2k", "date": "12 October 2026", "title": "Shared"}
        saved = self.ok("/api/post", post | {"post": "new", "body": "![x](../../shared.png)"})["post"]
        self.assertEqual(self.publish()[0], 200)
        picture = self.site / "docs" / "img" / "y2k" / "shared.jpg"
        self.assertTrue(picture.exists())
        version = self.ok(f"/api/post?game=y2k&post={saved}")["version"]
        self.ok("/api/post", post | {"post": saved, "version": version, "body": "No picture now."})
        status, data = self.publish()
        self.assertEqual(status, 200, data)
        self.assertFalse(picture.exists())
        version = self.ok(f"/api/post?game=y2k&post={saved}")["version"]
        self.ok("/api/post", post | {"post": saved, "version": version, "body": "![x](../../shared.png)"})
        status, data = self.publish()
        self.assertEqual(status, 200, data)
        self.assertTrue(picture.exists())

    def test_a_picture_changed_while_the_review_is_made_needs_a_new_review(self):
        shared = self.site.parent / "shared.png"
        Image.new("RGB", (8, 8), "blue").save(shared)
        self.ok("/api/post", {"game": "y2k", "post": "new", "date": "12 October 2026", "title": "Shared",
                              "body": "![x](../../shared.png)"})
        later = self.site.parent / "later.png"
        Image.new("RGB", (8, 8), "red").save(later)
        # used.json appears once the pages to be sent are built, so this swaps the picture after that.
        hook = self.site / ".git" / "hooks" / "post-checkout"
        hook.write_text(f"#!/bin/sh\n[ -f ../used.json ] && cp '{later.as_posix()}' '{shared.as_posix()}'\nexit 0\n",
                        newline="\n")
        hook.chmod(0o755)
        reviewed = self.ok("/api/review", {})["id"]
        self.assertEqual(shared.read_bytes(), later.read_bytes(), "the picture was not swapped")
        status, data = self.ask("/api/publish", {"id": reviewed})
        self.assertEqual(status, 409, data)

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
        Image.new("RGB", (8, 8)).save(self.site.parent.parent / "outside.png")
        for text in ("![x](img/gone.png)", "![x](img/two words.png)", "<IMG SRC='img/raw.png'>",
                     "![x](../../../outside.png)"):
            with self.subTest(text=text):
                devlog.write_bytes(devlog.read_bytes() + f"\n\n{text}\n".encode())
                old = (self.site / "docs" / "index.html").read_bytes()
                done = subprocess.run([sys.executable, "build.py"], cwd=self.site, capture_output=True, text=True)
                self.assertNotEqual(done.returncode, 0)
                self.assertIn("Missing picture", done.stderr)
                self.assertEqual((self.site / "docs" / "index.html").read_bytes(), old)
                self.assertEqual(list(self.site.glob("docs*.building")), [])
                run(self.site, "git", "checkout", "-q", "content")

    # Intent: "On save keep the exact text of every block whose rendered look is unchanged"
    def new_post(self, body):
        new = {"game": "y2k", "post": "new", "date": "12 October 2026", "title": "Words", "body": body}
        return new, self.ok("/api/post", new)["post"]

    def save_from_page(self, post, markdown, looks):
        form = self.ok(f"/api/post?game=y2k&post={post}")
        return self.ask("/api/post", {"game": "y2k", "post": post, "version": form["version"], "date": form["date"],
                                      "title": form["title"], "body": markdown, "looks": looks})

    def test_saving_from_the_page_changes_only_the_block_that_was_edited(self):
        path = self.site / "content" / "y2k" / "DEVLOG.md"
        _, post = self.new_post("First *words* here.\n\n\n- one\n- two\n\nLast paragraph.")
        before = path.read_bytes()
        # how the page editor writes the same text: other emphasis marks, other bullets, one paragraph changed
        status, data = self.save_from_page(post, "First _words_ here.\n\n* one\n* two\n\nLast paragraph changed.",
                                           ["Firstwordshere.", "onetwo", "Lastparagraphchanged."])
        self.assertEqual(status, 200, data)
        self.assertEqual(path.read_bytes(), before.replace(b"Last paragraph.", b"Last paragraph changed."))

    def test_a_save_whose_words_differ_from_the_editors_is_refused(self):
        path = self.site / "content" / "y2k" / "DEVLOG.md"
        _, post = self.new_post("First paragraph.\n\nSecond paragraph.")
        before = path.read_bytes()
        for name, looks in {"other words": ["Firstparagraph.", "Secondparagraphs."],
                            "a block fewer": ["Firstparagraph."], "a block more": ["Firstparagraph.", "Secondparagraph.", "x"]}.items():
            with self.subTest(name):
                status, data = self.save_from_page(post, "First paragraph.\n\nSecond paragraph.", looks)
                self.assertEqual(status, 409, data)
                self.assertIn("different words", data["error"])
        self.assertEqual(path.read_bytes(), before)

    def test_a_save_from_the_page_that_would_split_the_post_is_refused(self):
        path = self.site / "content" / "y2k" / "DEVLOG.md"
        _, post = self.new_post("Only paragraph.")
        before = path.read_bytes()
        status, data = self.save_from_page(post, "Only paragraph.\n\n## Heading", ["Onlyparagraph.", "Heading"])
        self.assertEqual(status, 409, data)
        self.assertIn('"## "', data["error"])
        self.assertEqual(path.read_bytes(), before)

    def test_a_retrospective_keeps_its_own_headings(self):
        path = self.site / "content" / "skyfront-dreadnought" / "RETROSPECTIVE.md"
        before = path.read_bytes()
        form = self.ok("/api/post?game=skyfront-dreadnought&post=retro")
        self.assertIn("\n## ", "\n" + form["body"])
        status, data = self.ask("/api/post", {"game": "skyfront-dreadnought", "post": "retro", "version": form["version"],
                                              "date": form["date"], "title": form["title"], "body": form["body"]})
        self.assertEqual(status, 200, data)
        self.assertEqual(path.read_bytes(), before)

    # Intent: "fix the two serializer quirks found in planning (\~ escape, email link rewrite)"
    def test_the_editors_two_rewrites_of_unchanged_words_are_undone(self):
        path = self.site / "content" / "y2k" / "DEVLOG.md"
        _, post = self.new_post("Mail [me@example.com](mailto:me@example.com) from Europe, ~1938.")
        before = path.read_bytes()
        status, data = self.save_from_page(post, "Mail <me@example.com> from Europe, \\~1938, today.",
                                           ["Mailme@example.comfromEurope,~1938,today."])
        self.assertEqual(status, 200, data)
        lf = lambda data: data.replace(b"\r\n", b"\n")
        self.assertEqual(lf(path.read_bytes()), lf(before).replace(b"~1938.", b"~1938, today."))

    # Intent: "fix the two serializer quirks" (the editor's writer also escapes & and < before a letter)
    def test_the_editors_escapes_before_ampersands_and_angle_brackets_are_undone(self):
        _, post = self.new_post("Plain words.")
        status, data = self.save_from_page(post, "R\\&D and AT\\&T, \\<blink> and \\*stars\\*.",
                                           ["R&DandAT&T,<blink>and*stars*."])
        self.assertEqual(status, 200, data)
        path = self.site / "content" / "y2k" / "DEVLOG.md"
        self.assertIn("R&D and AT&T, &lt;blink> and \\*stars\\*.", path.read_text(encoding="utf-8"))

    # Intent: "fix the two serializer quirks" (the editor writes Shift+Enter as a backslash at the end of the line)
    def test_a_line_break_typed_on_the_page_saves_as_the_sites_line_break(self):
        _, post = self.new_post("Plain words.")
        status, data = self.save_from_page(post, "First line\\\nSecond line.", ["Firstline" "Secondline."])
        self.assertEqual(status, 200, data)
        path = self.site / "content" / "y2k" / "DEVLOG.md"
        self.assertIn("First line  \nSecond line.", path.read_text(encoding="utf-8").replace("\r\n", "\n"))

    # Intent: "page addresses ... unchanged": the text view shows the file's own wording
    def test_the_text_view_shows_the_files_wording_for_unchanged_blocks(self):
        status, data = self.ask("/api/merge", {"original": "A *b* c.\n\n- x\n- y", "kind": "post",
                                               "text": "A _b_ c.\n\n* x\n* y\n\nNew."})
        self.assertEqual((status, data), (200, {"text": "A *b* c.\n\n- x\n- y\n\nNew."}))

    # Intent: "127.0.0.1 only with its token, no network use"
    def test_the_editor_script_and_style_need_the_token_and_use_no_network(self):
        for name in ("/milkdown.js", "/style.css"):
            with self.subTest(name):
                self.assertEqual(self.ask(name, headers={})[0], 403)
        with urllib.request.urlopen(self.base + f"/milkdown.js?t={self.token}", timeout=30) as res:
            script = res.read().decode("utf-8")
        self.assertIn("SiteEditor", script)
        self.assertNotRegex(script, r"""(fetch|XMLHttpRequest|WebSocket|sendBeacon)\s*\(\s*["'`]https?:""")


if __name__ == "__main__":
    unittest.main()
