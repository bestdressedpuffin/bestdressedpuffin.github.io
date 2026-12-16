"""Build the Best Dressed Puffin website from the press kit.

Reads each game's PITCH.md, devlog/DEVLOG.md, devlog/RETROSPECTIVE.md and art
in D:/BestDressedPuffin/<game>/ and writes a static site into ./docs/, which
GitHub Pages serves as-is. Every "## <date>: <title>" section of a devlog
becomes its own post, dated by that heading, so the history is backdated
honestly from the real commit dates.

    python build.py          # rebuild docs/
    python -m http.server -d docs 8000   # preview at http://localhost:8000
"""
from __future__ import annotations

import html
import re
import shutil
from dataclasses import dataclass, field
from datetime import date, datetime, timezone
from pathlib import Path

import markdown
from PIL import Image

KIT = Path(__file__).resolve().parent.parent
SITE = Path(__file__).resolve().parent
OUT = SITE / "docs"
DOMAIN = "bestdressedpuffin.com"
BASE_URL = f"https://{DOMAIN}"
STUDIO = "Best Dressed Puffin"
EMAIL = "hello@bestdressedpuffin.com"
SOCIALS = [
    ("Bluesky", "https://bsky.app/profile/bestdressedpuffin.bsky.social"),
]
MAX_W = 1600  # web copies of pictures are scaled down to this width

MONTHS = {m: i for i, m in enumerate(
    "January February March April May June July August September October November December".split(), 1)}


@dataclass
class Game:
    slug: str           # folder in the kit and URL segment
    title: str
    hero: str | None    # path inside the kit folder
    gallery: list[str] = field(default_factory=list)
    status: str = "In development"
    tagline: str = ""
    pitch_html: str = ""
    posts: list["Post"] = field(default_factory=list)


GAMES = [
    Game("skyfront-valkyrie", "Skyfront: Valkyrie", "art/key_art/carrier-at-dawn.png", [
        "art/screenshots/2026-12-15_deck-brawl-surrounded.png",
        "art/screenshots/2026-12-15_dual-attack-mosquito-bite.png",
        "art/screenshots/2026-12-15_valkyrie-drive-blast.png",
        "art/screenshots/2026-12-15_flight-radio-chatter.png",
        "art/screenshots/2026-11-06_mess-hall.png",
    ]),
    Game("skyfront-dreadnought", "Skyfront: Dreadnought",
         "art/key_art/2026-09-17_loading-screen-airship-battle.jpg"),
    Game("y2k", "Y2K_KILL_VOID.BAT", "art/key_art/2026-12-15_title-card-over-the-lot.png"),
    Game("dwarf-game", "Gandogar (working title)", "art/screenshots/2026-12-15_street-mech-and-grunts.png"),
    Game("armoured-command", "Armoured Command", None, status="Prototype"),
]


@dataclass
class Post:
    game: Game
    day: date
    date_label: str
    title: str
    body_md: str
    slug: str = ""
    images: list[str] = field(default_factory=list)

    @property
    def url(self) -> str:
        return f"/devlog/{self.game.slug}/{self.slug}/"


# ---------------------------------------------------------------- helpers

def esc(s: str) -> str:
    return html.escape(s, quote=True)


def slugify(s: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")
    return s[:60].strip("-") or "post"


def parse_date(text: str) -> date | None:
    m = re.search(r"(January|February|March|April|May|June|July|August|September|October|November|December)\s+(\d{4})", text)
    if not m:
        return None
    day = re.search(r"\d{1,2}", text[: m.start()])
    return date(int(m.group(2)), MONTHS[m.group(1)], int(day.group()) if day else 1)


def split_heading(h: str) -> tuple[str, str]:
    """'22 September 2026: Day one' -> ('22 September 2026', 'Day one')."""
    m = re.match(r"(.*?\d{4}(?:\s*\([^)]*\))?)\s*(?::|-|–|—)\s*(.+)$", h)
    if m:
        return m.group(1).strip(), m.group(2).strip()
    return h.strip(), h.strip()


_web_cache: dict[Path, str] = {}


def web_image(src: Path, game: Game) -> str:
    """Copy a picture into docs/img/<game>/, scaled to MAX_W, return its URL."""
    if src in _web_cache:
        return _web_cache[src]
    dest_dir = OUT / "img" / game.slug
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest = dest_dir / (src.stem + ".jpg")
    if src.suffix.lower() == ".gif":
        dest = dest_dir / src.name
        shutil.copy2(src, dest)
    else:
        with Image.open(src) as im:
            im = im.convert("RGB")
            if im.width > MAX_W:
                im = im.resize((MAX_W, round(im.height * MAX_W / im.width)), Image.LANCZOS)
            im.save(dest, "JPEG", quality=84, optimize=True, progressive=True)
    url = f"/img/{game.slug}/{dest.name}"
    _web_cache[src] = url
    return url


def render_md(text: str, base: Path, game: Game, images: list[str] | None = None) -> str:
    def fix(m: re.Match) -> str:
        alt, path = m.group(1), m.group(2)
        src = (base / path).resolve()
        if not src.exists():
            return ""  # missing picture: drop it rather than show a broken image
        url = web_image(src, game)
        if images is not None:
            images.append(url)
        return f"![{alt}]({url})"

    text = re.sub(r"!\[([^\]]*)\]\(([^)\s]+)\)", fix, text)
    out = markdown.markdown(text, extensions=["tables", "sane_lists"])
    # every picture gets lazy loading and a caption from its alt text
    return re.sub(
        r'<p>((?:<img [^>]+>\s*)+)</p>',
        lambda m: "".join(
            f'<figure><img loading="lazy" {img[5:-1]}><figcaption>{alt}</figcaption></figure>'
            for img, alt in ((i, re.search(r'alt="([^"]*)"', i).group(1))
                             for i in re.findall(r"<img [^>]+>", m.group(1)))),
        out)


def strip_notes(md: str) -> str:
    """Drop the kit's private notes: lines that are only an italic note, and
    paragraphs that start 'A note before posting'."""
    keep = []
    for para in re.split(r"\n\s*\n", md):
        p = para.strip()
        if re.fullmatch(r"\*[^*].*\*", p, flags=re.S) and "\n" not in p:
            continue
        if p.lower().startswith(("a note before posting", "note for whoever", "notes for whoever")):
            continue
        keep.append(para)
    return "\n\n".join(keep)


# ---------------------------------------------------------------- reading the kit

def load_pitch(game: Game) -> None:
    f = KIT / game.slug / "PITCH.md"
    if not f.exists():
        return
    text = f.read_text(encoding="utf-8")
    m = re.search(r"\*\*Tagline:\*\*\s*(.+)", text)
    game.tagline = m.group(1).strip() if m else ""
    m = re.search(r"^## Pitch[^\n]*\n(.*?)(?=^## |\Z)", text, flags=re.S | re.M)
    if m:
        game.pitch_html = markdown.markdown(m.group(1).strip())


def load_posts(game: Game) -> None:
    devlog = KIT / game.slug / "devlog"
    f = devlog / "DEVLOG.md"
    if f.exists():
        text = f.read_text(encoding="utf-8")
        for sec in re.split(r"^## ", text, flags=re.M)[1:]:
            heading, _, body = sec.partition("\n")
            d = parse_date(heading)
            if not d:
                continue
            label, title = split_heading(heading)
            body = re.sub(r"\n-{3,}\s*$", "", body.strip())
            game.posts.append(Post(game, d, label, title, strip_notes(body)))
    r = devlog / "RETROSPECTIVE.md"
    if r.exists():
        body = r.read_text(encoding="utf-8")
        body = re.sub(r"^# .*\n", "", body, count=1)
        game.posts.append(Post(game, date(2026, 12, 15), "15 December 2026",
                               f"How it started, how it's going", strip_notes(body.strip())))
    seen: set[str] = set()
    for p in sorted(game.posts, key=lambda p: p.day):
        s = f"{p.day.isoformat()}-{slugify(p.title)}"
        while s in seen:
            s += "-2"
        seen.add(s)
        p.slug = s
    game.posts.sort(key=lambda p: p.day)


# ---------------------------------------------------------------- page shell

CSS = (SITE / "style.css").read_text(encoding="utf-8")


def page(title: str, body: str, *, description: str = "", image: str | None = None) -> str:
    full_title = f"{title} | {STUDIO}" if title != STUDIO else f"{STUDIO} Games"
    og_img = f'<meta property="og:image" content="{BASE_URL}{image}">' if image else ""
    socials = " · ".join(f'<a href="{u}">{esc(n)}</a>' for n, u in SOCIALS)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(full_title)}</title>
<meta name="description" content="{esc(description or 'Best Dressed Puffin is a one-person indie game studio run by dup3.')}">
<meta property="og:title" content="{esc(full_title)}">
<meta property="og:description" content="{esc(description)}">
{og_img}
<link rel="alternate" type="application/atom+xml" title="{STUDIO} devlog" href="/feed.xml">
<link rel="stylesheet" href="/style.css">
</head>
<body>
<header class="site-head">
  <a class="brand" href="/"><span class="mark" aria-hidden="true">●</span> {STUDIO}</a>
  <nav><a href="/#games">Games</a><a href="/devlog/">Devlog</a><a href="/#about">About</a></nav>
</header>
<main>
{body}
</main>
<footer class="site-foot">
  <p><strong>{STUDIO} Games</strong>, an indie studio by dup3.</p>
  <p><a href="mailto:{EMAIL}">{EMAIL}</a> · {socials} · <a href="/feed.xml">Devlog feed</a></p>
</footer>
</body>
</html>
"""


def write(rel: str, content: str) -> None:
    dest = OUT / rel
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(content, encoding="utf-8")


def post_card(p: Post, show_game: bool = True) -> str:
    thumb = f'<img loading="lazy" src="{p.images[0]}" alt="">' if p.images else '<div class="noimg"></div>'
    game = f'<span class="tag">{esc(p.game.title)}</span>' if show_game else ""
    return (f'<a class="post-card" href="{p.url}">{thumb}<div>{game}'
            f'<time datetime="{p.day.isoformat()}">{esc(p.date_label)}</time>'
            f'<h3>{esc(p.title)}</h3></div></a>')


# ---------------------------------------------------------------- build

def build() -> None:
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    (OUT / "style.css").write_text(CSS, encoding="utf-8")
    (OUT / "CNAME").write_text(DOMAIN + "\n", encoding="utf-8")
    (OUT / ".nojekyll").write_text("", encoding="utf-8")

    for g in GAMES:
        load_pitch(g)
        load_posts(g)
        base = KIT / g.slug / "devlog"
        for p in g.posts:
            p.body_html = render_md(p.body_md, base, g, p.images)  # type: ignore[attr-defined]
        g.hero_url = web_image(KIT / g.slug / g.hero, g) if g.hero else (  # type: ignore[attr-defined]
            next((p.images[0] for p in g.posts if p.images), None))
        g.gallery_urls = [web_image(KIT / g.slug / s, g) for s in g.gallery  # type: ignore[attr-defined]
                          if (KIT / g.slug / s).exists()]

    all_posts = sorted((p for g in GAMES for p in g.posts), key=lambda p: (p.day, p.game.slug), reverse=True)

    # posts
    for g in GAMES:
        for i, p in enumerate(g.posts):
            prev_p = g.posts[i - 1] if i > 0 else None
            next_p = g.posts[i + 1] if i + 1 < len(g.posts) else None
            nav = '<nav class="post-nav">'
            nav += f'<a href="{prev_p.url}">← {esc(prev_p.title)}</a>' if prev_p else "<span></span>"
            nav += f'<a href="{next_p.url}">{esc(next_p.title)} →</a>' if next_p else "<span></span>"
            nav += "</nav>"
            body = (f'<article class="post"><p class="crumbs"><a href="/games/{g.slug}/">{esc(g.title)}</a> · devlog</p>'
                    f'<time datetime="{p.day.isoformat()}">{esc(p.date_label)}</time>'
                    f'<h1>{esc(p.title)}</h1>{p.body_html}</article>{nav}')  # type: ignore[attr-defined]
            write(p.url.strip("/") + "/index.html",
                  page(f"{p.title} ({g.title} devlog)", body,
                       description=f"{g.title} devlog, {p.date_label}.",
                       image=p.images[0] if p.images else g.hero_url))  # type: ignore[attr-defined]

    # game pages
    for g in GAMES:
        hero = f'<img class="hero-img" src="{g.hero_url}" alt="{esc(g.title)}">' if g.hero_url else ""  # type: ignore[attr-defined]
        gallery = "".join(f'<a href="{u}"><img loading="lazy" src="{u}" alt=""></a>' for u in g.gallery_urls)  # type: ignore[attr-defined]
        posts = "".join(post_card(p, show_game=False) for p in reversed(g.posts))
        body = f"""<section class="game-hero">{hero}<div class="game-hero-text">
<p class="status">{esc(g.status)}</p><h1>{esc(g.title)}</h1>
{f'<p class="tagline">{esc(g.tagline)}</p>' if g.tagline else ''}</div></section>
<section class="wrap">{g.pitch_html}
{f'<div class="gallery">{gallery}</div>' if gallery else ''}
<h2>Devlog</h2><div class="post-list">{posts}</div></section>"""
        write(f"games/{g.slug}/index.html", page(g.title, body, description=g.tagline, image=g.hero_url))  # type: ignore[attr-defined]

    # devlog index
    filters = '<a class="chip on" href="#" data-g="">All</a>' + "".join(
        f'<a class="chip" href="#" data-g="{g.slug}">{esc(g.title)}</a>' for g in GAMES if g.posts)
    cards = "".join(post_card(p).replace('class="post-card"', f'class="post-card" data-g="{p.game.slug}"', 1)
                    for p in all_posts)
    script = """<script>
document.querySelectorAll('.chip').forEach(c => c.addEventListener('click', e => {
  e.preventDefault();
  document.querySelectorAll('.chip').forEach(x => x.classList.toggle('on', x === c));
  document.querySelectorAll('.post-card').forEach(p => p.hidden = !!c.dataset.g && p.dataset.g !== c.dataset.g);
}));
</script>"""
    write("devlog/index.html", page("Devlog", f'<section class="wrap"><h1>Devlog</h1>'
          f'<p class="lede">Every game, from the first commit. Newest first.</p>'
          f'<div class="chips">{filters}</div><div class="post-list">{cards}</div></section>{script}',
          description="Development logs for every Best Dressed Puffin game."))

    # home
    game_cards = "".join(
        f'<a class="game-card" href="/games/{g.slug}/">'
        + (f'<img loading="lazy" src="{g.hero_url}" alt="">' if g.hero_url else '<div class="noimg"></div>')  # type: ignore[attr-defined]
        + f'<div><p class="status">{esc(g.status)}</p><h3>{esc(g.title)}</h3>'
        + (f'<p>{esc(g.tagline)}</p>' if g.tagline else "") + "</div></a>"
        for g in GAMES)
    latest = "".join(post_card(p) for p in all_posts[:6])
    home = f"""<section class="intro">
<p class="kicker">Indie game studio</p>
<h1>{STUDIO} <span>Games</span></h1>
<p class="lede">A one-person studio making the games I want to play: sky battles over a 1938 that never was,
a haunted office in Y2K week, and a dwarf in a war-mech. Everything here is in development, and the devlog shows how it got this far.</p>
</section>
<section class="wrap" id="games"><h2>Games</h2><div class="game-grid">{game_cards}</div></section>
<section class="wrap"><h2>Latest from the devlog</h2><div class="post-list">{latest}</div>
<p><a class="button" href="/devlog/">All devlog posts</a></p></section>
<section class="wrap about" id="about"><h2>About</h2>
<p>{STUDIO} is dup3: design, code, writing and a lot of late nights. The games are built in Unity and Godot, in the open, one commit at a time.</p>
<p>Press, playtests and everything else: <a href="mailto:{EMAIL}">{EMAIL}</a>.</p></section>"""
    write("index.html", page(STUDIO, home, description="Best Dressed Puffin is a one-person indie game studio run by dup3.",
                             image=GAMES[0].hero_url))  # type: ignore[attr-defined]

    write("404.html", page("Not found", '<section class="wrap"><h1>Lost at sea</h1>'
                           '<p>That page isn\'t here. <a href="/">Back to the harbour.</a></p></section>'))

    # Atom feed (lets the devlog be followed, or cross-posted automatically)
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    entries = "".join(
        f"""<entry><title>{esc(p.game.title)}: {esc(p.title)}</title><link href="{BASE_URL}{p.url}"/>
<id>{BASE_URL}{p.url}</id><updated>{p.day.isoformat()}T12:00:00Z</updated>
<summary>{esc(p.game.title)} devlog, {esc(p.date_label)}</summary></entry>"""
        for p in all_posts[:30])
    write("feed.xml", f"""<?xml version="1.0" encoding="utf-8"?>
<feed xmlns="http://www.w3.org/2005/Atom"><title>{STUDIO} devlog</title>
<link href="{BASE_URL}/"/><link rel="self" href="{BASE_URL}/feed.xml"/><id>{BASE_URL}/</id>
<updated>{now}</updated><author><name>dup3</name></author>{entries}</feed>
""")

    n_img = sum(1 for _ in (OUT / "img").rglob("*"))
    print(f"Built {len(all_posts)} posts for {len(GAMES)} games, {n_img} pictures, into {OUT}")


if __name__ == "__main__":
    build()
