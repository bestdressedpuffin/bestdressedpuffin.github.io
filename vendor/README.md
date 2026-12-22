# The on-page editor

`milkdown.js` is the text editor the site editor (`editor.py`, `editor.html`) serves for devlog posts,
retrospectives, the front page and the pitches. It is [Milkdown](https://milkdown.dev) 7.26.1 and its
dependencies (all MIT), bundled once with esbuild together with the small amount of site-specific code in
`src/entry.js` (pictures as figures with captions, private-note marks, the toolbar commands).
`LICENSES.txt` holds the notice of every package inside the bundle.

The editor makes no network requests and `editor.py` needs no Python package beyond the ones `build.py` uses.

Rebuild it after changing `src/entry.js` or the pinned versions in `src/package.json`:

    cd vendor/src
    npm ci
    npm run build

`npm ci` also installs `puppeteer-core`, which `test_page.py` uses to drive the editor in Chrome.
