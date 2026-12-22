"""The editor's page in a real browser, against a throwaway copy of the site.

    cd vendor/src && npm ci          # once, for puppeteer-core
    python -m unittest test_page

Skipped when Node, Chrome or puppeteer-core is missing. The journey itself is vendor/src/journey.mjs.
"""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import test_editor as base

HERE = base.HERE
JOURNEY = HERE / "vendor" / "src" / "journey.mjs"
CHROMES = ["C:/Program Files/Google/Chrome/Application/chrome.exe",
           "C:/Program Files (x86)/Google/Chrome/Application/chrome.exe", "/usr/bin/google-chrome", "/usr/bin/chromium",
           "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"]


@unittest.skipUnless(shutil.which("node") and (HERE / "vendor/src/node_modules/puppeteer-core").is_dir()
                     and (os.environ.get("CHROME") or any(Path(c).exists() for c in CHROMES)),
                     "needs Node, Chrome and puppeteer-core (cd vendor/src && npm ci)")
class Page(unittest.TestCase):
    def test_journey(self):
        temp = Path(tempfile.mkdtemp(prefix="bdp-page-"))
        self.addCleanup(shutil.rmtree, temp, True)
        site = temp / "kit" / "site"
        shutil.copytree(HERE / "content", site / "content")
        for name in ("build.py", "blocks.py", "editor.py", "editor.html", "style.css", ".gitignore"):
            shutil.copy(HERE / name, site / name)
        (site / "vendor").mkdir()
        shutil.copy(HERE / "vendor" / "milkdown.js", site / "vendor" / "milkdown.js")
        base.trim(site / "content")
        base.make_kit(site.parent, site / "content")
        base.run(site, sys.executable, "build.py")
        for step in (("init", "-q", "-b", "main"), ("add", "-A"), ("commit", "-q", "-m", "start")):
            base.run(site, "git", *step)
        (temp / "tmp").mkdir()
        server = subprocess.Popen([sys.executable, "editor.py", "--no-browser"], cwd=site, stdout=subprocess.PIPE,
                                  encoding="utf-8", env=os.environ | {"PYTHONUNBUFFERED": "1", "TEMP": str(temp / "tmp"),
                                                                      "TMP": str(temp / "tmp")})
        self.addCleanup(server.communicate)
        self.addCleanup(server.kill)
        server.stdout.readline()
        address = server.stdout.readline().strip()
        done = subprocess.run(["node", str(JOURNEY), address, str(site)], capture_output=True, encoding="utf-8")
        print(done.stdout)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)


if __name__ == "__main__":
    unittest.main()
