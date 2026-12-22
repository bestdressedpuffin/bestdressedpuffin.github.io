// Drives the real editor page in Chrome: node journey.mjs <editor address with ?t=token> <site folder> [shots folder]
// Prints one line per check and exits 1 if any failed. Run by test_page.py, which makes the site folder.
import puppeteer from "puppeteer-core";
import { execFileSync } from "node:child_process";
import { existsSync, readFileSync, writeFileSync, mkdtempSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { deflateSync, crc32 } from "node:zlib";

// A small opaque PNG, so the test needs no picture file of its own.
function solidPng(w, h) {
  const chunk = (type, data) => {
    const head = Buffer.alloc(4); head.writeUInt32BE(data.length);
    const body = Buffer.concat([Buffer.from(type), data]), tail = Buffer.alloc(4); tail.writeUInt32BE(crc32(body));
    return Buffer.concat([head, body, tail]);
  };
  const ihdr = Buffer.alloc(13); ihdr.writeUInt32BE(w, 0); ihdr.writeUInt32BE(h, 4); ihdr[8] = 8; ihdr[9] = 2;
  const row = Buffer.concat([Buffer.from([0]), Buffer.alloc(w * 3, 120)]);
  return Buffer.concat([Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]), chunk("IHDR", ihdr),
    chunk("IDAT", deflateSync(Buffer.concat(Array(h).fill(row)))), chunk("IEND", Buffer.alloc(0))]);
}

const [url, site, shots] = process.argv.slice(2);
const chrome = process.env.CHROME || ["C:/Program Files/Google/Chrome/Application/chrome.exe",
  "C:/Program Files (x86)/Google/Chrome/Application/chrome.exe", "/usr/bin/google-chrome", "/usr/bin/chromium",
  "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"].find(existsSync);
const git = (...a) => execFileSync("git", ["-C", site, ...a], { encoding: "utf8" });
const text = path => readFileSync(join(site, path), "utf8").replace(/\r\n/g, "\n");
const browser = await puppeteer.launch({ executablePath: chrome, headless: true });
const page = await browser.newPage();
await page.setViewport({ width: 1100, height: 1300 });
const errors = [];
page.on("pageerror", e => errors.push(e.message));
page.on("console", m => { if (m.type() === "error") errors.push(m.text()); });
page.on("dialog", d => d.accept());
let failed = 0;
const check = (name, ok, detail = "") => { if (!ok) failed++; console.log(`${ok ? "PASS" : "FAIL"} ${name}${ok ? "" : " :: " + detail}`); };
const sleep = ms => new Promise(r => setTimeout(r, ms));
const idle = () => page.waitForFunction(() => !document.querySelector("main").inert &&
  !/^(Saving|Opening|Switching|Adding)/.test(document.querySelector("#message").textContent), { timeout: 60000 });
const shot = name => shots && page.screenshot({ path: join(shots, name + ".png"), fullPage: true });
const SAVE = "main button.main";

// Put the caret at the end of the nth ordinary paragraph of editor e, or select a word of it.
const place = (e, n, word) => page.evaluate((e, n, word) => {
  const root = document.querySelectorAll(".pm")[e].querySelector(".ProseMirror");
  const p = [...root.querySelectorAll(":scope > p:not(.note)")][n];
  if (!p) return false;
  const r = document.createRange();
  if (word) {
    const w = document.createTreeWalker(p, NodeFilter.SHOW_TEXT);
    for (let t; (t = w.nextNode());) {
      const i = t.nodeValue.indexOf(word);
      if (i >= 0) { r.setStart(t, i); r.setEnd(t, i + word.length); break; }
    }
  } else { r.selectNodeContents(p); r.collapse(false); }
  root.focus();
  getSelection().removeAllRanges(); getSelection().addRange(r);
  return true;
}, e, n, word);
const press = title => page.click(`.tools button[title^="${title}"]`);
const textView = async () => { await page.click('.tools [data-mode="text"]'); await idle(); return page.$eval("textarea.text", t => t.value); };

async function saveHere(mode) {
  if (mode === "edit") {
    const n = (await page.$$(".pm")).length;
    for (let i = 0; i < n; i++) if (await place(i, 0)) { await page.keyboard.type(" (edited)"); break; }
  }
  await page.click(SAVE); await sleep(300); await idle();
  return [await page.$eval("#message", e => e.textContent), git("diff", "--numstat", "--", "content").trim()];
}

// every field of the site, once as it is and once with a word added to its first paragraph
async function everyField(mode) {
  const out = [];
  const done = async label => {
    const [message, diff] = await saveHere(mode);
    const lines = diff ? diff.split("\n").length : 0, [added, removed] = diff ? diff.split("\t") : ["0", "0"];
    const hasParagraph = mode === "edit" && message.startsWith("Saved") && lines;
    out.push({ label, message, diff, good: mode === "plain" ? !diff && message.startsWith("Saved")
      : message.startsWith("Saved") && (!lines || (lines === 1 && added === "1" && removed === "1")), edited: !!hasParagraph });
    git("checkout", "--", "content");
  };
  await page.goto(url); await page.waitForSelector(".pm"); await sleep(300);
  await done("front page");
  await page.click('[data-view="pitch"]'); await page.waitForSelector(".pm");
  const games = await page.$$eval('select[aria-label="Game"] option', o => o.map(x => x.value));
  for (const g of games) {
    await page.select('select[aria-label="Game"]', g); await sleep(300); await page.waitForSelector(".pm"); await idle();
    await done("pitch " + g);
  }
  await page.click('[data-view="devlog"]'); await sleep(300);
  for (const g of games) {
    await page.select('select[aria-label="Game"]', g); await sleep(300); await idle();
    const ids = await page.$$eval('select[aria-label="Post"] option', o => o.map(x => x.value).filter(Boolean));
    for (const id of ids) {
      await page.select('select[aria-label="Post"]', id);
      await page.waitForSelector(".post .ProseMirror"); await sleep(300); await idle();
      await done(`${g} post ${id}`);
    }
  }
  return out;
}

await page.goto(url);
await page.waitForSelector(".pm");
await sleep(500);

// ---- the page looks like the site
await page.click('[data-view="pitch"]'); await page.waitForSelector(".pm");
await page.select('select[aria-label="Game"]', "skyfront-dreadnought"); await sleep(500); await page.waitForSelector(".pm table");
check("pitch table shows without its empty header row", await page.evaluate(() =>
  [...document.querySelectorAll(".pm tr.no-head")].length > 0 && [...document.querySelectorAll(".pm tr.no-head")].every(r => getComputedStyle(r).display === "none")));
await shot("pitch");
// build.py drops private notes only from posts, so only a post's editor draws the box
check("a private-note box and a hidden table header belong to the right kind of text", await page.evaluate(() => {
  const probe = kind => {
    const d = document.createElement("div"); d.className = "pm kind-" + kind;
    d.innerHTML = '<p class="note">x</p><table><tr class="no-head"><td>y</td></tr></table>';
    document.body.append(d);
    const out = { box: getComputedStyle(d.querySelector(".note")).borderLeftWidth !== "0px",
      hidden: getComputedStyle(d.querySelector("tr")).display === "none" };
    d.remove(); return out;
  };
  const post = probe("post"), pitch = probe("pitch"), home = probe("home");
  return post.box && !post.hidden && !pitch.box && pitch.hidden && !home.box && !home.hidden;
}));
await page.click('[data-view="devlog"]'); await sleep(300);
await page.select('select[aria-label="Game"]', "y2k"); await sleep(500);
const ids = await page.$$eval('select[aria-label="Post"] option', o => o.map(x => x.value).filter(Boolean));
await page.select('select[aria-label="Post"]', ids[0]);
await page.waitForSelector(".post .ProseMirror"); await sleep(500); await idle();
const looks = await page.evaluate(() => ({
  date: document.querySelector(".post time input").value, title: document.querySelector(".post h1 input").value,
  figures: document.querySelectorAll(".pm figure figcaption").length, strong: document.querySelectorAll(".pm strong").length,
  raw: /\*\*|!\[/.test(document.querySelector(".pm .ProseMirror").textContent),
  calendar: !!document.querySelector('.post input[type="date"]'),
  brokenPictures: [...document.querySelectorAll(".pm figure img")].filter(i => !i.complete || !i.naturalWidth).length }));
check("post shows its date, title, bold text and pictures with captions, without marks",
  looks.date && looks.title && looks.strong > 0 && looks.figures > 0 && !looks.raw && looks.calendar && !looks.brokenPictures, JSON.stringify(looks));
check("opening a post is not an unsaved change", await page.evaluate("dirty") === false);
await shot("post");

// ---- the toolbar, on a new post written from nothing
for (const b of await page.$$("main .row button")) if (await b.evaluate(x => x.textContent === "New post")) { await b.click(); break; }
await page.waitForSelector(".post .ProseMirror"); await sleep(500); await idle();
await page.type(".post h1 input", "Journey post");
await page.click(".post .ProseMirror");
for (const line of ["Alpha beta gamma.", "Second paragraph here.", "Third paragraph here.", "Fourth one.", "Fifth one.", "Sixth one."]) {
  await page.keyboard.type(line); await page.keyboard.press("Enter");
}
await page.keyboard.press("Backspace");
const first = "Alpha";
await place(0, 0, first); await press("Bold");
check("bold button makes the selected words bold", await page.$eval(".pm .ProseMirror > p strong", s => s.textContent).catch(() => "") === first);
await place(0, 1); await press("Heading");
check("heading button makes a heading", await page.$$eval(".pm h3", h => h.map(x => x.textContent)).then(h => h.join() === "Second paragraph here."));
await place(0, 1, "Third");
await press("Link"); await page.type(".linkbar input", "https://example.com/page"); await page.click(".linkbar button");
check("link button links the selected words", await page.$eval('.pm a[href="https://example.com/page"]', a => a.textContent).catch(() => "") === "Third");
await place(0, 2); await press("Bullet");
check("bullet list button makes a list", await page.$$eval(".pm ul li", u => u.map(x => x.textContent).join()) === "Fourth one.");
await place(0, 2); await press("Numbered");
check("numbered list button makes a list", await page.$$eval(".pm ol li", u => u.map(x => x.textContent).join()) === "Fifth one.");

// a paragraph in italics, or starting "A note before posting", is marked as private
await page.evaluate(() => {
  const root = document.querySelector(".pm .ProseMirror"), p = [...root.querySelectorAll(":scope > p:not(.note)")].pop();
  const r = document.createRange(); r.selectNodeContents(p); root.focus(); getSelection().removeAllRanges(); getSelection().addRange(r);
});
await press("Italics");
check("an all-italic paragraph is marked as a private note", await page.$$eval(".pm p.note", n => n.length) === 1);

// pictures: from the press kit, then a new one
const before = await page.$$eval(".pm figure", f => f.length);
await place(0, 0); await press("Picture");
await page.waitForSelector(".picker .pictures button");
await page.click(".picker .pictures button");
await page.keyboard.type("The new caption");
check("a press kit picture is added as a figure with its caption editable under it",
  await page.$$eval(".pm figure", f => f.length) === before + 1 &&
  await page.$$eval(".pm figure figcaption", c => c.some(x => x.textContent === "The new caption")));
const png = join(mkdtempSync(join(tmpdir(), "bdp-journey-")), "fresh-shot.png");
writeFileSync(png, solidPng(8, 8));
await place(0, 1); await press("Picture");
await (await page.$('.picker input[type="file"]')).uploadFile(png);
await sleep(500); await idle();
check("a new picture is added to the press kit and put in the post", existsSync(join(site, "..", "y2k", "devlog", "img", "fresh-shot.png")) &&
  await page.$$eval('.pm figure[data-ref="img/fresh-shot.png"]', f => f.length) === 1);
await page.click(SAVE); await sleep(300); await idle();
check("a picture without a caption stops the save with a message",
  (await page.$eval("#message", e => e.textContent)).includes("caption") && !git("diff", "--numstat", "--", "content").trim());
await page.evaluate(() => {
  const c = document.querySelector('.pm figure[data-ref="img/fresh-shot.png"] figcaption'), r = document.createRange();
  r.selectNodeContents(c); c.closest(".ProseMirror").focus(); getSelection().removeAllRanges(); getSelection().addRange(r);
});
await page.keyboard.type("A fresh shot");
await shot("toolbar");

// ---- the Text switch shows the Markdown, and switching back loses nothing
const md = await textView();
check("Text shows the Markdown behind the page", md.includes("**Alpha** beta gamma.") && /^### Second paragraph here\.$/m.test(md) && md.includes("](https://example.com/page)") &&
  md.includes("![The new caption](img/") && md.includes("![A fresh shot](img/fresh-shot.png)") && /^- Fourth one\.$/m.test(md) && /^1\. Fifth one\.$/m.test(md) && /^\*Sixth one\.\*$/m.test(md), md.slice(0, 400));
await page.click('.tools [data-mode="page"]'); await idle();
const again = await textView();
check("switching to the page and back changes nothing", again === md);
await page.type("textarea.text", "");
await page.click('.tools [data-mode="page"]'); await idle();

// ---- saving writes the new text, and the site still builds
await page.click(SAVE); await sleep(300); await idle();
const saved = text("content/y2k/DEVLOG.md");
const changed = git("diff", "--numstat", "--", "content").trim();
check("save writes the edits to the post", saved.includes("**Alpha** beta gamma.") && saved.includes("![The new caption](img/") &&
  saved.includes("](https://example.com/page)"), (await page.$eval("#message", e => e.textContent)));
const built = (() => { try { execFileSync("python", ["build.py", "--out", join(site, "..", "built-check")], { cwd: site }); return ""; } catch (e) { return String(e.stderr || e); } })();
check("the site builds with the edited post", built === "", built.slice(-300));
git("checkout", "--", "content");

// ---- every real field, opened and saved
const plain = await everyField("plain");
check(`every field saves without edits leaving the files identical (${plain.length} fields)`, plain.every(r => r.good),
  JSON.stringify(plain.filter(r => !r.good).slice(0, 3)));
const edit = await everyField("edit");
check(`one edit changes one line of one block in each field (${edit.filter(r => r.edited).length} edited)`, edit.every(r => r.good) && edit.some(r => r.edited),
  JSON.stringify(edit.filter(r => !r.good).slice(0, 3)));

// ---- the two rewrites the editor's Markdown writer makes of words nobody touched
await page.goto(url); await page.waitForSelector(".pm"); await sleep(300);
await page.evaluate(() => { const p = [...document.querySelectorAll(".pm .ProseMirror p")].find(p => p.textContent.includes("hello@")); const r = document.createRange(); r.selectNodeContents(p); r.collapse(false); p.closest(".ProseMirror").focus(); getSelection().removeAllRanges(); getSelection().addRange(r); }).catch(() => {});
await page.keyboard.type(" Thanks.");
await page.click(SAVE); await sleep(300); await idle();
const home = text("content/home.md");
check("an edited paragraph with an email link keeps the link as written", /\[hello@[^\]]+\]\(mailto:hello@[^)]+\)/.test(home) && !/<hello@/.test(home) && home.includes("Thanks."));
git("checkout", "--", "content");

await page.click('[data-view="devlog"]'); await sleep(300);
await page.select('select[aria-label="Game"]', "skyfront-dreadnought"); await sleep(500);
const europe = await page.$$eval('select[aria-label="Post"] option', o => o.find(x => x.textContent.endsWith("Europe, 1938"))?.value);
await page.select('select[aria-label="Post"]', europe);
await page.waitForSelector(".post .ProseMirror"); await sleep(500); await idle();
await page.evaluate(() => { const p = [...document.querySelectorAll(".pm .ProseMirror p")].find(p => p.textContent.includes("~")); const r = document.createRange(); r.selectNodeContents(p); r.collapse(false); p.closest(".ProseMirror").focus(); getSelection().removeAllRanges(); getSelection().addRange(r); });
await page.keyboard.type(" Thanks.");
await page.click(SAVE); await sleep(300); await idle();
const europeText = text("content/skyfront-dreadnought/DEVLOG.md");
check("an edited paragraph with a ~ is saved without a backslash before it", europeText.includes("Thanks.") && !europeText.includes("\\~"));
git("checkout", "--", "content");

check("no script errors", errors.length === 0, JSON.stringify(errors.slice(0, 3)));
await browser.close();
process.exit(failed ? 1 : 0);
