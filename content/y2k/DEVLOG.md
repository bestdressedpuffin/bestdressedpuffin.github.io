# Y2K_KILL_VOID.BAT: devlog

## 25 September 2026: a man, a desk, and the end of the millennium

I started a brand new game today! The full working title on my hard drive is `Y2K_KILL_VOID_FINAL_USETHIS_MK2.BAT`, which is also the exact desperate filename of a batch script my main character throws together at the end of the week. (Yes, that's the whole joke. Yes, I'm still unreasonably pleased with it, even though quoting a folder ending in `.BAT` in PowerShell is an ongoing adventure.)

Here's the setup. It's Monday, 27 December 1999, in a snowy mid-sized city called Millbrook. Arthur Harvey has been a web developer at a small local hosting shop, **Tri-County Online Solutions**, for a while now, and he only recently got promoted to lead dev, which mostly means he gets stuck working the late shift alone during Y2K week while everyone else goes home early. His job is clearing out a queue of bug tickets across clients' glorious 90s web pages (local bakeries, car lots, psychic hotlines, UFO clubs, all those earnest personal and small-business pages from when the internet felt handmade) before Friday night's midnight code freeze. Meanwhile, the office building around him is quietly coming apart at the seams.

On Day One I drafted the full five-shift outline, the core cast (Arthur; Walt Nowak, the friendly night security guard downstairs; Rick Dolan, the boss who only ever hounds you over the desk phone and email; and Dale, the previous developer whose cubicle Arthur inherited), and a **63-bug puzzle catalogue** spanning every classic late-90s web mishap I could remember. Sixty-three bugs before writing a single line of gameplay code was probably overkill, yet once I started remembering `<marquee>` tags, broken `getYear()` counters, and guestbook spam, I couldn't stop.

Then I spent the evening chasing the look in Godot `4.7`. I wanted true PlayStation 1 grit: a tiny `320 x 240` internal render resolution, integer-snapped wobbly vertices, affine texture warping (`noperspective`-style UV swimming), and ordered Bayer colour dithering. To pick a renderer early instead of guessing, I built one look-dev office corner and rendered the exact same five camera angles across all three of Godot's backends (`Forward+`, `Mobile`, and `Compatibility`). At first they didn't match at all because `Compatibility` handled linear-to-sRGB display math differently inside custom spatial shaders! Once I normalized the shader's colour-space output, all three renderers looked identical to the pixel, except `Compatibility` used **19 MB of VRAM** against **62 to 68 MB** on the other two. Nineteen megabytes! Decision made.

![Very first look-dev render from commit fae0739: early PSX shader on the left, plain unshaded geometry on the right](img/2026-09-25_first-lookdev-psx-vs-plain.png)

![Comparing the same office corner across Godot's renderers once the display-space colour math was unified](img/2026-09-25_first-lookdev-renderers.png)

My first pass looked a little too much like a cheerful cardboard shoebox, so a few hours later I tore out the flat ambient fill and rebuilt the lighting for version two: near-black rooms carved out by warm pools of desk-lamp and CRT light, grimier surface contrast, subtle CRT scanlines and chromatic fringing, and a shader `glitch` dial I can crank up when something wrong happens nearby. That finally looked like an office you would NOT want to be locked inside at 11:45 PM.

![Second look-dev pass later the same night: dark rooms, coloured light pools, and CRT post-processing](img/2026-09-25_psx-vs-plain.png)

## 26 September 2026: walking, leaning in, and casting

Today Arthur got legs, hands, and coworkers! I built the first-person `PlayerController` with walking, crouching, a toggleable flashlight, one-item-at-a-time carrying (coffee mugs, reams of copier paper, cardboard boxes), and the single most important verb in the whole game: pulling up to your desk chair and **leaning into the CRT monitor**, where the 3D raycast crosshair hands seamless `1:1` control over to the real mouse cursor.

Before moving on, I wrote an automated GDScript harness (`tools/player_test.gd`) that simulates real button presses across 34 checks. On its very first run, that test caught a sneaky collision-mask bug I hadn't noticed by hand: Arthur's "what am I looking at?" interaction ray was getting silently blocked by trigger volumes and invisible helper geometry before it ever reached the desk prop behind them! Fixing the raycast collision mask on Day Two saved hours of "why won't this button click from two steps left?" headaches later.

For dressing the rooms, I picked up licensed PSX-style office prop and texture packs (*PSX Tech Pack* and *PSX Textures II*). Their licences allow shipping games and store trailers while forbidding putting raw pack files into git or feeding them to AI tools, so I built a dual-mode asset loader (`PSXProps` and `RoomSkin`): when the git-ignored packs are present on my machine, rooms load the rich painted textures; when `--no-licensed-art` is passed (which every automated test and every devlog render here uses!), the game falls back cleanly to procedural stand-in shapes and striped materials without a single missing-resource error. A 43-check layout test (`props_test.gd`) immediately caught the desk floppy disk sitting straight inside the desk telephone and nudged them apart.

Casting the humans was an adventure of its own. I imported a 113-model CC0 low-poly character collection and built an in-engine turntable (`character_viewer.tscn`) to audition actors under real game lighting. Hilariously, the viewer's first pass framed **everybody's knees** instead of their faces, because raw bind-pose mesh AABBs were scaled weirdly before skeleton skinning! Measuring height from live skeleton bone positions (`1.75 m` reference post) fixed the framing. None of the 113 models looked quite like Walt the avuncular night guard on their own, so I wrote a geometry script to **kitbash Walt** out of two different CC0 characters: a uniformed security body paired with an older gentleman's head, slicing both meshes at a measured neck height where their collar vertices overlapped cleanly so no gap showed when he turned his head. Then I auto-rigged a 27-bone Void Monster and wired up **18 procedural 12-fps animation modes** (`idle`, `walk`, `sit`, `type`, `phone`, `crossword`, `pet`, `wave`, `point`, `stalk`, `lunge`, and friends). Yes, `crossword` is a dedicated animation state. Walt takes his night-desk puzzles very seriously.

![The stand-in look-dev desk setup tested by the 43-check prop layout harness](img/2026-09-26_lookdev-room.png)

![Close-up of Walt Nowak's kitbashed CC0 head and uniformed torso after matching the neck-cut height](img/2026-10-08_head-walt-kitbash.png)

![The four main CC0 character picks in the PSX lineup viewer: Arthur, Walt, Dale, and the 27-bone monster](img/2026-10-08_cast-lineup.png)

## 26 September 2026 (later): a whole building, and a drive to work

Apparently I didn't know when to stop on the 26th, because that night the single test room exploded into a **three-floor office building** AND a snowy opening drive across town.

Inside Tri-County Online Solutions (`TCOS`), you can now ride the working elevator or take the stairwell across three levels:

- **Basement (`B1`)**: the humming co-location server cage (`CO-LO`), telecom racks, storage, and boiler room.
- **Ground Floor (`1F`)**: street vestibule, front lobby with Walt's security desk, directory board, and hallway doors.
- **Second Floor (`2F`)**: the 17-desk web-support bullpen, Arthur's corner cubicle, copy room, supply closet, break room, restrooms, conference room, and Rick Dolan's locked corner office.

Doors take keys, motion-sensor lights click on as you walk under them, and stepping out the front glass doors puts you in a snowy parking lot and back alley assembled from CC0 low-poly city blocks. Walking outside immediately exposed a fog problem: the tight `2 m` to `12 m` indoor claustrophobia fog meant you couldn't even see your own car across the parking lot! Widening the fog curve dynamically outdoors let the brick facade and streetlights read properly through the falling snow.

At the same time, I locked in a permanent framing rule: the entire game renders inside a strict **4:3 picture frame** (pillarboxed cleanly on modern 16:9 and 21:9 monitors). That keeps the 1999 CRT proportions intact everywhere, and let's just say there are *very* good reasons later on why I want those black pillarbox borders right where they are. By bedtime I also had the first rough prototype of the opening **drive to work**: city blocks streaming past Arthur's hatchback in the snow, eleven camera cuts, opening credits over the asphalt, and a dashboard radio tuning between talk-radio callers and late-90s Eurodance.

![Snow falling over the Tri-County Online Solutions parking lot outside the brick three-floor building (stand-in texture render)](img/2026-10-08_tcos-parking-lot.png)

![The front doors of Tri-County Online Solutions at night](img/2026-10-08_tcos-entrance.png)

## 27 September 2026: the computer turns on

Today the walking simulator grew an actual puzzle game inside it! When Arthur sits down at his cubicle and leans forward, the beige CRT flickers through a BIOS memory count, flashes the four-colour **SilverDesk 98** boot logo on the physical monitor glass, and smoothly expands to fill the 4:3 frame.

Version one of SilverDesk was functional and way too polite, so before the day ended I already tore up its boot flow for version two: proper two-stage CRT-glass-to-bevel zoom, synthesized dial-up handshake screeches, and fixing a hilarious parent-offset bug where dragging any desktop window snapped its title bar forty pixels sideways on the first mouse move! On that desktop, Ticket `#1041` (**Halvorsen's Bakery**) played end-to-end for the first time: five authentic 1999 web disasters (JavaScript's `getYear()` printing `Copyright 19100` instead of `1999`, an uppercase `.GIF` extension breaking on a case-sensitive Unix host, a lingering "Under Construction" banner, two transposed digits in the bakery's phone number, and a hit counter claiming a small-town bread shop had `1,003,417` visitors). Right-clicking a suspect element lets you classify the defect and pick a patch; guessing wrong adds a strike to your HR performance review rather than hitting you with a cheap Game Over screen.

Meanwhile, building the three-floor office purely in GDScript coordinates was starting to hurt my brain, so I migrated **266 props, 73 wall blocks, 24 lamps, 27 signs, and 39 framed pictures** into an editable `@tool` scene (`building_layout.tscn`) where I can drag walls and desks visually inside the Godot editor. Doing that migration caught three nasty bugs in one sweep:

- The indoor `2-12 m` fog was swallowing the lobby ceiling before light reached it; opening indoor fog to `6-34 m` across 32 tuned room lights made spaces readable without losing the gloom.
- Giant two-triangle floor and wall planes made the PS1 affine texture warping swim like a seasick boat whenever you turned your head! Subdividing room surfaces into `1 m` `QuadBatch` grid cells calmed the UV warping right down to authentic PS1 levels.
- Hand-editing desk coordinates had sign-flipped Arthur's sit-down anchor so leaning in twisted his neck backwards; deriving seat and monitor anchors directly from `@tool` child markers cured that forever.

Oh, and the dumbest UI bug of the week: my on-screen `KEYS` prompt vanished completely, and after twenty minutes of squinting at `GameHUD`, I discovered the root `Control` node's size had stayed at `0 x 0`, flinging its right-aligned label off-screen to `x = -340`! Fixed that, shrank the comical `13 cm`-wide elevator buttons down to human finger size, and wired up a generation-token guard in `DialogueRunner` so skipping lines rapidly couldn't overlap two subtitle timers.

![Leaning into Arthur's CRT monitor as SilverDesk 98 boots inside the 4:3 frame](img/2026-10-03_silverdesk-98-boot.png)

## 28 September 2026: make it feel like Windows 98

Once I spent twenty minutes actually playing inside SilverDesk 98, a flat single-ticket popup didn't cut it anymore. If you're playing a late-shift web developer in December 1999, you want to procrastinate, tile windows badly, poke through your inbox, and feel that chunky grey bevel under your mouse!

So today SilverDesk 98 grew into a proper fake operating system: overlap-ordered windows that drag, minimize to taskbar buttons, maximize, and resize from little diagonal-dot corner grips; an upward-popping **Start** menu with submenus and a `Run...` box; an Outlook-Express-style **MailBox** with unread bold counts and folders; **TicketTrak 3.0** managing a multi-ticket daily queue; **DocuWrite** for reading client site briefs; **WebWander 4.0** with its toolbar and status bar; and **EditPad**, a Notepad-style HTML source editor. (Fun layout bug: the moment Day 1's queue held more than one ticket in `TicketTrak`, the ticket list pushed the bottom pane straight out through the window's resize border until I wrapped it in a proper `ScrollContainer`!)

Even better, the puzzle authoring pipeline completely changed shape today. Hand-typing fake web pages inside Godot Inspector arrays on the 27th was miserable. Instead, I built `HtmlPageImporter`: now I author every client site as a **real `.html` file** full of genuine 1990s tags, annotate the broken elements with `data-bug` attributes and candidate HTML fixes, and import the real source straight into `WebWander` and `EditPad` so the tags you inspect in `EditPad` are the actual HTML lines driving the page and its in-game event triggers!

Of course, Godot immediately threw a wrench into that shiny new pipeline. Twice in one afternoon, opening `EditPad` in-game showed a **completely blank white box** where Halvorsen's Bakery HTML source was supposed to be! Every time the Godot editor ran an automatic UID re-save on the ticket scene/resource, it quietly wiped the embedded `source_lines` array on the sub-resource back to empty. Moving each imported `BugPage` out into its own standalone external `.tres` file stopped Godot's scene saver from trampling it, and I wrote a headless test that forces five consecutive resource re-saves in a row just to be 100% sure `EditPad` never goes blank again.

![TicketTrak 3.0's multi-ticket queue open beside Halvorsen's Bakery raw HTML source in EditPad on SilverDesk 98](img/2026-09-28_tickettrak-and-editpad.png)

## 29 September 2026: real 90s web pages

Today was pure late-90s web nostalgia! All eight initial client tickets got dressed out with real bundled HTML pages, scrolling `<marquee>` banners, click-through **guestbooks** (fourteen of them across the hosted sites, packed with earnest neighbours, weirdos, and subtle lore breadcrumbs), webring footer links, and synthesized MIDI-style `<bgsound>` tunes. I love that era of the web unironically: before every site on earth used the same three white corporate templates, a local bakery or a high-school UFO club looked like *somebody actually made it at their kitchen table*, starry tiled backgrounds and all.

Writing real 90s HTML immediately bit me with a real 90s HTML parser bug! When I added `<bgsound src="...">` to Halvorsen's Bakery, my custom HTML importer didn't have `bgsound` registered in its void-tag list (like `<img>` or `<br>`). So the parser assumed `<bgsound>` stayed open forever and **swallowed the entire rest of the bakery web page** inside a silent audio tag! Fixing the void-tag list brought Mrs. Halvorsen's rye bread back from oblivion.

Even with the custom renderer working, I wanted genuine browser layout fidelity and real HTML tags triggering game events, so today I integrated **GDCEF** (embedded Chromium running inside a Godot texture) starting on Halvorsen's Bakery! Wiring a real Chromium frame inside a fake Windows 98 window had two sneaky traps: first, CEF drew its own modern scrollbar that ignored fake-OS clicks, so I hid CEF's native scrollbar and bound my own chunky Win98 `VScrollBar` to JavaScript scroll offsets; second, checking `clientHeight == scrollHeight` on frame one lied before images finished laying out, hiding the scrollbar on tall pages until I re-polled dimensions post-layout.

Then I wrote a batch capture script to take a screenshot of **every single hosted web page**, and thank goodness I looked at the pictures instead of trusting unit tests:

- On dark-themed sites like **Millbrook UFO Watch**, the X-Files fan page, and Grungetones, body text had ignored the `<body text="...">` attribute and defaulted to black, rendering whole paragraphs **black-on-black INVISIBLE**!
- Fourteen little retro badge GIFs I'd pulled by URL from `cameronsworld.net` had all returned HTTP `200 OK`, so my script assumed they were fine, except looking at them by eye revealed that filenames I thought were "Netscape Now", "Sign My Guestbook", and spooky skulls were actually **butterflies, harp seals, and tiny zen gardens**! I threw those out and drew custom procedural pixel badges of my own (fixing an off-by-two bug where `data-h="14"` painted zero pixels while `16` worked, and stopping `TextureRect` `EXPAND_FIT_WIDTH_PROPORTIONAL` from blowing text outside table cells).

Finally, `BugScareDirector` went live: fixing certain cursed defects (like that impossible bakery hit counter) now quietly arms an office event for the exact moment you lean *back* out of the monitor. That's all I'm saying!

![Before fixing Ticket #1041: Halvorsen's Bakery with its broken FreshBread.GIF path, swapped phone digits, and 1,003,417 visitors](img/2026-09-29_bakery-bug-hunt.png)

![After patching the HTML in EditPad: the bread photo loads, the visitor counter drops to 112, and the getFullYear() copyright footer highlights green](img/2026-09-29_bakery-fixed.png)

![Madame Delacroix's Psychic Readings running in WebWander 4.0 alongside her DocuWrite client brief](img/2026-09-29_psychic-readings.png)

![Millbrook UFO Watch after fixing the black-on-black body text bug so neon green table copy actually shows up against midnight blue](img/2026-09-29_ufo-watch.png)

![One of the fourteen clickable client guestbooks, full of late-December 1999 town gossip](img/2026-10-01_guestbook.png)

## 3 and 4 October 2026: dressing the office, and the drive

If you look solely at `git log`, there's a quiet gap between 30 September and 6 October, and the reason is that I spent that entire weekend living inside render sheets! Instead of guessing how dark was *too* dark in a low-res `320 x 240` PSX game, I wrote room-tour and drive-tour capture scripts that photographed every corridor, desk cluster, fluorescent fixture, basement rack, and street corner so I could tune light pools room by room.

On **3 October**, the office interior got its real atmosphere: warm cone pools over Arthur's corner cubicle (and **Gary**, his potted desk ficus), sickly green bounce in the tiled restrooms where the new planar mirror reflection catches whoever is standing behind you, industrial cages and blinking emerald/amber server blades down in `B1 CO-LO`, and readable contrast on the copy-room paper trays and wall notices.

On **4 October**, all the attention went into the snowy night drive through Millbrook: warm sodium-vapour streetlight cones pooling on snowy asphalt, illuminated shopfront windows (`Y2K READY! SALE`), dashboard radio glow inside Arthur's hatchback, and high crane-angle shots following his headlights down Main Street into the TCOS parking lot. All of that visual tuning rolled up into the massive 7 October playtest build.

![Arthur's corner cubicle on 3 October with warm desk-lamp falloff, CRT glow, and Gary the ficus](img/2026-10-03_arthurs-cubicle.png)

![Down in the basement co-location server room: blinking green and amber rack LEDs cutting through the PSX gloom](img/2026-10-03_server-room.png)

![Checking the restroom mirror reflection pass on 4 October (and making sure you aren't always alone in it)](img/2026-10-04_figure-in-the-mirror.png)

![High overhead crane angle from the 4 October snowstorm drive to work](img/2026-10-04_intro-drive-overhead.png)

## 7 October 2026: first playtest

Today two friends (huge thanks to Kaitlynd and Jonathan!) sat down and played Day 1 cold without me hovering over their shoulders explaining buttons, and their notes immediately exposed four things I had been completely blind to:

- **Standing up mid-cutscene broke reality.** While a scripted phone call or dialogue beat was running at Arthur's desk, pressing the lean-out key let Arthur stand up and wander down the hall while his disembodied voice kept having a desk conversation, leaving the state machine wedged! Desk lock now holds cleanly during scripted beats, and left-click advances dialogue lines at your own reading pace.
- **Nobody heard the big door slam!** A huge dramatic beat on Day 1 slams a heavy door `30 m` down the corridor right as the lights cut out. Because I'd left standard 3D inverse-distance attenuation on the `AudioStreamPlayer3D`, `30 m` of hallway dropped the slam by roughly `15 dB`, turning a jump-out-of-your-chair bang into a polite mouse cough! Widening its attenuation distance and locking the cue to the exact frame the lights die gave it proper punch.
- **The haunted modem scare was completely silent.** Embarrassing confession: the audio file started with **two full seconds of near-silence**, AND its 3D emitter was parented to the wrong origin in world space, so playtesters triggered the scare, heard literally nothing, and kept walking. Trimming the dead air and fixing the emitter position made everybody flinch on round two.
- **"Crazy Dave's" became "Big Ed's Auto Sales".** Half the car-lot ticket still called the dealership *Crazy Dave's* while newer lines called it *Big Ed's*; I unified every string and repainted the custom dealership banner one of my testers drew so it reads `BIG ED'S` (keeping their original art safely archived!).

I also implemented a genuine blinking `<blink>` tag for maximum 1999 accuracy, trimmed the opening snowy drive from `180` seconds down to a tighter `155` seconds so it doesn't outstay its welcome before you get control, and finally pushed the whole project up to a private GitHub repository.

![Rolling down Millbrook's Main Street in the trimmed 155-second opening drive](img/2026-10-07_intro-main-street.png)

![Waiting at a snowy Millbrook crosswalk while late-night CKMB Open Line talk radio plays in the cabin](img/2026-10-07_intro-crosswalk.png)

![Cruising past the glowing Y2K READY! SALE storefront sign during the opening radio sequence](img/2026-12-15_y2k-ready-sale.png)

## 8 October 2026: rewards for wandering

Nine separate polish rounds landed today! It started because I got tired of spotting crooked wall props one room at a time and wrote an automated geometry auditor (`BuildingAudit`) that checks every room volume for overlapping plaques, floating furniture, and meshes buried inside walls.

Guess what `BuildingAudit` printed on its very first run? **Every single room sign and light switch in the entire building had been buried inside the drywall since September.** Every one of them! My wall-offset math had placed their origin flush with the wall centreline instead of the plaster face, so from the hallway you were only seeing whichever pixels lost a z-buffer tie. Pulling every sign and switch proud of the plaster (and fixing a swapped argument pair in `Building.lamp()` plus an alpha-cutout material flag that had accidentally turned the break-room water-cooler jug completely invisible!) made the hallways look twice as detailed overnight. I also deferred `CefPageView.warm_up` so booting straight into a desk test never flashed a blank browser texture, and fixed the lobby directory board, which had somehow been calling our boss Rick Dolan *"R. Halvorsen"* like he married into the bakery!

With the geometry clean, I spent the rest of the day making sure nosy players who explore every corner of TCOS get rewarded for snooping:

- **Peggy's birthday card** on the break-room table lets you sign one of three messages (warm, awkward corporate, or snarky), and `story_flags` remembers your pick so Peggy sends a matching reply to your `MailBox` on Day 2!
- **Leftover sheet cake** beside the card lets you eat up to **four slices** before Arthur firmly cuts himself off.
- **All 17 bullpen cubicles** now belong to named coworkers, each with a desk nameplate, sticky note, and dry remark from Arthur, plus twelve hidden world-building items tucked into drawers and storage corners.
- **Doug Pruitt's computer** across the dark bullpen wakes up on its own, glowing with strange "void" inbox threads and `TallyUp` spreadsheets you were definitely not meant to read.
- **Petting Gary the ficus** got its own first-person arm animation! At normal scale Arthur's fingers clipped straight through Gary's leaves, so I used an old FPS viewmodel trick: hanging the arm `2.5x` further from the camera and scaling it `2.5x` bigger so it looks identical in size while clearing the plant geometry cleanly. Finally, Dale's surname changed from *Hargrove* to **Dale Whitlock** across every script, email, and nameplate.

![Walt Nowak holding down the ground-floor security desk](img/2026-10-08_walt-at-the-security-desk.png)

![Giving Gary the desk ficus a well-earned pat (using the 2.5x scaled viewmodel trick so fingers don't poke through his leaves)](img/2026-10-08_petting-gary.png)

## 9 October 2026: restrooms, a Day 1 bug pass, and Solitaire

Confession time. Yesterday, during my nine-round cleanup blitz, I saw two nodes in the restroom layout named `Picture_2` and `Picture_3` with blank grey rectangles, thought *"why did I hang empty picture frames above the bathroom wall?"*, and deleted them.

Yeah. Those weren't empty picture frames. **Those were the bathroom mirrors.** I didn't notice until today's room check when Arthur walked into the men's room and stared at bare tile! So today the mirrors went back up with live reflections, joined by proper porcelain sinks, taps, and stall partitions widened to a `1.2 m` walkway so the player capsule never snags rounding the corner.

To make sure no other props were secretly blocking gameplay, I wrote a headless flood-fill reachability test (`finds_reach_test`) that walks a virtual capsule from the elevator out to every single interactable and collectible in the building. On run number one, it caught **two** items no human could actually reach: stacked cardboard boxes in the supply closet were sealing off Dale's stashed box, and a pipe pile down in the basement was wedging the bottom of the stairs! The same sweep found a `4 x 3 m` hole in the floor hidden behind the elevator shaft, wrapped invisible boundary colliders around the snowy parking lot so explorers can't hike off the edge of Millbrook into grey void, and fixed an export-packing bug where `doug_page.html` worked in the editor and rendered blank in standalone `.exe` builds (`Beta v0.5` and `v0.6`) because raw `.html` files weren't whitelisted in Godot's export filter.

Then, for dessert, I built **Solitaire** (full Klondike with the classic cascading bouncing-card win celebration!) and **Minefield** right into SilverDesk 98! Neither game uses a single external texture or sprite file: every playing card, heart, spade, bevelled mine tile, and little yellow smiley button is drawn procedurally from GDScript shapes, backed by a 49-check headless `games_test` that plays them without even opening a window. You can launch them from `Start > Programs > Games` or type `sol` / `winmine` straight into the `Run...` box when you're avoiding Rick's emails.

![Rebuilt restroom sinks, stalls, and working planar mirror after I accidentally deleted the mirrors thinking they were blank frames](img/2026-10-09_bathroom-mirrors.png)

![Snooping on Doug Pruitt's self-lit computer and its unsettling void emails](img/2026-10-09_dougs-void-mail.png)

![Zero-texture procedural Klondike Solitaire on SilverDesk 98, mid-victory card cascade](img/2026-10-09_solitaire.png)

![Opening Minefield via winmine on SilverDesk 98 instead of doing actual client tickets](img/2026-10-09_minefield.png)

## 23 October 2026: a mandatory orientation video

Watching non-programmer friends playtest earlier in the month taught me an important puzzle-design lesson: if you grew up writing raw HTML in Notepad in 1998, spotting an unclosed tag or a broken `<img src>` path is second nature, whereas if you've never looked under the hood of a web page in your life, `EditPad` can look like alien hieroglyphics!

I didn't want a dry out-of-character tutorial popup breaking the 1999 mood, so instead I leaned all the way into late-90s corporate compliance comedy. Meet **Directive 98-11**: an unread email waiting at the top of Arthur's Day 1 `MailBox` ordering every shift operator to watch `Orientation.avi` on the desktop before touching client tickets!

To play it, I built **SilverDesk Media Player** (`media_player.tscn`), complete with classic Win98 menu chrome, Play/Pause/Stop transport buttons, a draggable timeline scrubber, and a custom desktop icon. For the actual nearly seven-minute (`06:57`) FMV training video, I wrote a script packed with painful late-90s corporate "cool trainer" slang (*da bomb*, *homeskillet*, *take a chill pill*) laced with creepy deadpan lines about worker obsolescence, explaining everything a player actually needs to solve the puzzles: how `<tag>` and `</tag>` pairs work, how an unclosed tag bleeds down a page, broken file paths and capitalization, dial-up GIF weight, hit-counter odometers, circular webring pacts, and community guestbooks. I recorded three live takes, cut the best segments together through an automated `ffmpeg` pipeline (`build_fmv_video.py`) cropped to `4:3` at a choppy `15 fps` nearest-neighbour `320 x 240` Cinepak look with scanlines and camcorder timestamps, and squeezed the voice track through a `200 Hz - 4,000 Hz` `28.8k` modem bandpass filter so it sounds like it barely survived a 1999 intranet download.

![Day 1 mandatory viewing: the Directive 98-11 compliance email open in MailBox beside the new SilverDesk Media Player](img/2026-10-23_orientation-player.png)

## 20 November 2026: rewriting the story

After letting the playable Day 1 slice sit for a few weeks, I read my original Days 2-5 draft from September top to bottom and decided to throw out the back half of the plot and rewrite it myself.

Here's what wasn't working in the first draft, and what replaced it:

- **Arthur isn't oblivious anymore.** In the early outline, weird things happened around Arthur while he acted oddly blind to them for three nights. That felt artificial. Now Arthur *notices* things going wrong and stays at his desk anyway, trapped by that very real mix of a newly promoted lead dev trying not to blow Y2K week, a pushy boss on the phone, and stubborn human denial.
- **Dale Whitlock is a Void cultist, not a slasher.** I dropped the older "Hacker serial-killer murders" subplot completely. Dale never left the building cleanly; the corrupted HTML snippets and weird scripts infecting the hosted client pages Arthur keeps patching are ritual plumbing Dale planted across Tri-County's servers to pull something through when the clocks roll over.
- **The building itself goes wrong starting on Day 2.** By day the office is staffed and ordinary; on Arthur's late shift the architecture starts lying to you. (Walt's tragic arc and the ambiguous ending stay right where they always belonged.)

Rather than hardcoding one-off jump scares tied to specific dialogue lines that might move during writing, I built a reusable, data-driven **scare toolkit** (`game.scare_kit`, backed by a 50-check `scare_kit_test`) that any day's `Beat` resource can fire in one line:

- **`ScareSight` and `WindowWatcher`**: checks whether a point is actually inside your `4:3` viewport, close enough, and unoccluded by walls. `WindowWatcher` spawns a figure (at normal human height or a **4x giant** hanging below the second-floor sill so the glass frames its skull!) outside an office window *only while that window is off-screen*, waits until you've genuinely seen it for `0.25 s`, and vanishes the instant you look away and look back a second time!
- **Impossible stairs and looping elevators**: `Building.add_stair_redirect` and `Elevator.redirect` hijack your next `N` trips so walking down a flight of stairs or pressing `1F` in the lift delivers you straight back onto the floor you just left.
- **`ServerMaze`**: swaps the neat rows of basement co-location racks for a seeded depth-first-search labyrinth of towering blinking server walls that is guaranteed solvable every time while hiding the normal room until you escape.

Finally, I replaced the hardcoded `"END DAY 1"` wall with a multi-day **week and save-file framework** (`SaveFile`), so finishing a shift advances the calendar across Monday through Friday with stand-in night shifts holding the fort while I write Days 2 through 5. Running the entire automated test suite across all systems (`192` Day 1 checks, `89` building checks, `50` scare-kit checks, `157` monitor checks) turned up just two failures, and both were older tests asserting stale print strings rather than broken game code. (Don't you love spending twenty minutes hunting a bug only to find out the test itself forgot the new sentence?)

![Looking past Arthur's dark CRT toward the second-floor window when nothing is there](img/2026-11-20_empty-office-window.png)

![WindowWatcher firing at 4x scale outside the exact same second-floor glass, counting 0.25 seconds of eye contact before vanishing on the next glance](img/2026-11-20_something-at-the-window.png)

![ServerMaze turning the basement co-location room into a seeded, always-solvable labyrinth of blinking rack walls](img/2026-11-20_server-room-maze.png)
