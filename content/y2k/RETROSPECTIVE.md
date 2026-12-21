# How it started / how it's going

**How it started (25 September 2026):** one tiny corner of an office in Godot `4.7`, a beige CRT monitor, a desk lamp, and a coffee mug. I rendered that corner twice (PSX shader on the left, plain unshaded geometry on the right) across all three of Godot's renderers to prove a `320 x 240` frame with wobbly vertices, affine texture warping, and Bayer dithering could feel like December 1999 while sipping just `19 MB` of video memory in Compatibility mode. Honestly, that very first pass looked like a cheerful cardboard shoebox, right up until the second lighting pass killed the ambient fill and plunged everything outside the lamp cone into shadow!

![25 September 2026: the very first look-dev comparison from commit fae0739, PSX shader on the left and plain geometry on the right](img/2026-09-25_first-lookdev-psx-vs-plain.png)

![Later that same night: dark rooms carved out by warm lamp pools and CRT scanlines](img/2026-09-25_psx-vs-plain.png)

**How it's going (15 December 2026):** three months and 102 commits later, `Y2K_KILL_VOID.BAT` has grown into a full playable slice of late-shift Y2K dread and early-web nostalgia:

- **A 155-second snowy drive to work** through Millbrook inside a strict `4:3` frame, complete with eleven camera cuts and a car radio flipping between news, local ads, nervous CKMB Open Line callers, and a late-90s dance track Arthur happily sings along to.
- **A three-floor office building** (`B1` server cage and boiler room, `1F` lobby with Walt Nowak kitbashed at the security desk, `2F` 17-desk bullpen, break room, restrooms with live mirrors, and locked offices) edited visually through `@tool` markers and audited automatically for reachability and wall-clipping props.
- **SilverDesk 98**, a fake Windows 98 operating system inside Arthur's monitor with draggable/resizable windows, Start menu, `Run...` aliases, `TicketTrak 3.0`, `DocuWrite` briefs, `MailBox` threads that remember how you signed Peggy's break-room birthday card, procedural zero-texture **Solitaire** and **Minefield**, and **SilverDesk Media Player** screening the mandatory `28.8k`-filtered `Orientation.avi` HTML compliance tape.
- **Glorious 90s web pages rendered from real HTML** (with embedded Chromium via GDCEF wired up alongside the HTML puzzle importer), complete with scrolling `<marquee>` banners, synthesized `<bgsound>` loops, custom pixel badges, fourteen clickable town guestbooks, and HTML tags tied directly into in-game events.
- **A story-independent scare toolkit and week-long save loop** ready for Days 2-5: off-screen `WindowWatcher` figures outside the second-floor glass, impossible looping stairs and elevators, and `ServerMaze` turning the basement racks into a solvable labyrinth.

![15 December 2026: rolling past the snowy gas station on the night drive into Tri-County Online Solutions](img/2026-12-15_drive-past-the-gas-station.png)

![Patching real 1999 HTML inside EditPad and WebWander 4.0 on SilverDesk 98](img/2026-09-29_bakery-fixed.png)

**What I learned along the way:**

- **Look at actual screenshots; passing unit tests don't have eyes.** Automated tests caught collision-ray bugs and twice-wiped `EditPad` source arrays, yet only a batch screenshot sweep revealed that dark UFO and X-Files pages were rendering black text on black backgrounds, or that fourteen HTTP-200 retro GIF URLs were actually butterflies and harp seals! Likewise, writing `BuildingAudit` revealed every single door sign in the building had been buried inside the drywall since Day Two.
- **3D audio obeys 3D distance whether you want it to or not.** Playtesters missed both the big hallway door slam (`15 dB` quieter from `30 m` away) and the haunted modem screech (two seconds of dead air at the start of the clip plus a misplaced 3D origin) until I sat two real friends in front of the build and watched them not flinch.
- **Don't be afraid to throw out a plot draft once you meet your own character.** Rewriting the post-Day-1 story in November so Arthur *notices* the strangeness and stays out of newly-promoted-lead-dev pressure and denial (and making Dale a Void cultist infecting hosted client HTML rather than a slasher) made the horror and the web-fixing job part of the exact same spine.

**What's next:** authoring the full scripts, infected HTML tickets, and office beats for Days 2 through 5 on top of the new week and scare-kit framework, recording real human voices in place of the Windows TTS radio placeholders, and replacing the placeholder radio music tracks. (Note: every screenshot in this devlog is rendered with `--no-licensed-art` procedural stand-in textures per the bought PSX packs' rules, so the build on my desk looks noticeably grungier!)
