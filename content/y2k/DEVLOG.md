# Y2K_KILL_VOID.BAT: devlog

## 25 September 2026: a man, a desk, and the end of the millennium

I started a brand new game today! It's called `Y2K_KILL_VOID_FINAL_USETHIS_MK2.BAT`, which is also the file name of a script my main character writes. (Yes, that's the whole joke. Yes, I'm very pleased with it.)

Here's the setup. It's Monday, 27 December 1999. Arthur Harvey is a deadpan web developer at a small hosting company in a city called Millbrook. He works the late shift alone, fixing bugs on clients' 90s web pages before the code freeze at midnight on Friday. And the building around him is getting stranger. (Never a good sign.)

The first design document already has the cast: Arthur; Walt the night guard; Rick the boss, who you only hear on the phone; and Dale, the developer who sat at Arthur's desk before him. It also has a five-night structure and a catalogue of 63 web-page bugs. That's a lot of bugs for a first day, but I couldn't help myself.

Then I spent the evening on the look. I wanted it to look like a PlayStation 1 game: a tiny 320×240 picture, wobbly vertices, textures that warp and dithered colour. I built one office corner and rendered it under Godot's three renderers. After one colour-space fix they looked the same. But the simplest one (Compatibility) used about 19 MB of video memory, against 62 to 68 MB for the others. So Compatibility it is!

![The very first look-dev render: PSX shader on the left, plain on the right](img/2026-09-25_first-lookdev-psx-vs-plain.png)

A few hours later I had a second pass: almost-black rooms lit by pools of coloured light, grimy textures, a little bloom and colour fringing, and a "glitch" dial for scares. Now THAT looks like a game you shouldn't be playing alone at night.

![Second look-dev pass with light pools](img/2026-09-25_psx-vs-plain.png)

## 26 September 2026: walking, leaning in, and casting

Arthur can walk now! He can also crouch, use a flashlight, and pick up one thing at a time. Most importantly, he can sit down at his desk and lean into the monitor, which is basically the whole game.

I also wrote an automated test that presses the real buttons and checks what happens. It has 34 checks, and it found a bug on its very first run: the "what am I looking at" ray was being blocked by the wrong things. (Tests are great. I should write more of them.)

Next I bought some PSX-style art packs, with office props and textures. Their licences don't allow them in a public repository, so they live outside git, and the game has to run without them, using simple stand-in shapes. That's why a lot of the pictures in this devlog look a bit plain. The real game looks richer!

For the people I used a free (CC0) pack of low-poly characters, and I made a viewer to audition them. Walt is a kitbash: the body of a police officer with another character's head, cut at a height I picked so the seam misses the neck. Then I gave the cast 18 animation modes: sit, type, crossword, phone, wave, point, lunge, stalk and so on. (Yes, "crossword" is one of them. Walt has needs.)

![The look-dev desk](img/2026-09-26_lookdev-room.png)
![The cast: Arthur, Walt, Dale and the monster](img/2026-10-08_cast-lineup.png)

That second picture is the cast rendered again on 8 October: Arthur, Walt, Dale and the monster. They're all from the CC0 pack.

## 26 September 2026 (later): a whole building, and a drive to work

Later the same day I took a bigger step: the office building! It has three floors. The basement has a server room and a boiler room. The lobby has Walt's desk. And the second floor has the bullpen, Arthur's corner desk, a copy room, a break room and Rick's locked office. There are doors that lock, keys, lifts and stairs. Outside there's a parking lot, an alley and a street, all built from free city packs.

I also wrote down two ideas and started both of them. The first is an opening "drive to work" cinematic, with the car radio playing. The second is a rule that the game always keeps a 4:3 picture. (If you play on a wide screen you'll get black bars. That's on purpose!)

By the end of the day the drive was a rough prototype: a city that streams in around the car, 11 camera angles, a radio and opening credits. It was a LOT for a single day.

## 27 September 2026: the computer turns on

This is the day the game got its actual game. When Arthur leans into his desk, the monitor now opens **SilverDesk 98**, a made-up 90s desktop!

The first ticket is Halvorsen's Bakery, and it plays from start to finish. Right-click something wrong on the page, say what kind of bug it is, then fix it. Wrong guesses cost you a strike but never a game over, because I'm not a monster. Fix all five bugs and you can close the ticket. They are the copyright year, a mis-capitalised image name, an "under construction" banner, a phone number with two digits swapped and an absurd visitor counter. (If you've ever seen a 90s web page, you've seen all five.)

I also made the building editable in Godot's own editor, so I can drag a room's walls and move props around. I wrote myself a guide for it, plus tools for dialogue lines, sound cues and "beats". A beat is a trigger that plays an animation, a line and a sound when you walk near something.

Bug of the day: I couldn't see the on-screen key list. The HUD's size never got set, so it stayed at 0×0, and the top-right label was drawn about 340 pixels off the left edge of the window. Oops.

## 28 September 2026: make it feel like Windows 98

Playtesting the desktop, I decided I wanted it to behave like a real computer. So now it has windows that drag, resize, minimise and maximise, a taskbar, and a Start button with submenus. It has proper icons and a CRT scanline filter too. There's also a browser (WebWander) with a toolbar and a Notepad-style source viewer (EditPad).

The puzzle got its real shape that day as well. Each ticket comes with the client's **site brief**. You read the brief, compare it with the live page, right-click what's wrong and pick **Flag as Bug**. EditPad then opens on that line and you choose the fix. And now I can write a puzzle page as ordinary HTML, mark the bugs in it and import it straight into the game!

Something broke along the way. The bakery ticket kept losing its source code whenever the Godot editor re-saved it, and it happened twice. I fixed it by moving the page into its own file and re-saving it over and over in a test, until I was sure.

## 29 September 2026: real 90s web pages

All eight test tickets now have proper 90s pages! There are marquees that actually scroll, an original synthesized background tune on the bakery page, and guestbooks you can click through to. It's a lot of fun to make bad web pages on purpose.

The bakery page is now drawn by a real embedded browser (Chromium, through a plugin called GDCEF) instead of my own layout code. I'm trying it on one page first before I touch the rest.

Then I took a screenshot of every page, and it turned up bugs the importer never warned me about. Body text ignored the page's text colour and was always black. So on dark pages (the X-Files fan site and UFO Watch) most of it was INVISIBLE. Text could also spill out of its box, and every little decorative icon was the wrong picture.

I also hooked up the first "fix a bug, get scared" moment. Fixing the bakery's visitor counter arms a scare for when you next look away from the monitor. (That's all I'm going to say about that.)

![The bakery ticket: site brief on the left, the page in WebWander on the right](img/2026-09-29_bakery-bug-hunt.png)
![A guestbook, captured on 1 October](img/2026-10-01_guestbook.png)

## 3 and 4 October 2026: dressing the office, and the drive

The git history goes quiet between 30 September and 6 October, but my test renders don't! On 3 October I was rendering room after room to check the lighting: cubicles, lamps, the printer, the restroom mirrors and the server room. On 4 October it was the drive. There was snow, houses, the dashboard radio and overhead shots of the car going through town.

All of it went into git on 7 October, together with the first playtest fixes.

![Arthur's cubicle, with Gary the ficus](img/2026-10-03_arthurs-cubicle.png)
![The drive to work, from above](img/2026-10-04_intro-drive-overhead.png)

## 7 October 2026: first playtest

Today two friends played the game and sent me lists of what went wrong. Thank you, both of you! Here are some highlights:

- **Standing up in the middle of a cutscene broke the game.** You can't do that any more, and a left click now skips dialogue.
- **Nobody heard the big door slam.** From 30 m away it was about 15 dB quieter. Now it's loud, and it lands exactly as the lights die. (Much better.)
- **The modem scare was silent.** Its recording starts with two seconds of near-silence, and the 3D sounds were playing in the wrong place, so nobody could hear them. Both are fixed.
- **The car dealer's page still said "Crazy Dave" in places.** It's Big Ed's now. The logo one of the testers drew was repainted to say BIG ED'S, and I saved their original.

I also cut the opening drive from 180 to 155 seconds, and the project now has a private GitHub repository. About time!

![The opening drive, 7 October](img/2026-10-07_intro-main-street.png)

## 8 October 2026: rewards for wandering

This was a long polish day with nine rounds of fixes! I wrote an audit tool that finds what a person notices at a glance: signs overlapping on a wall, props poking through walls, and props inside each other. And what did it find? That **every door sign had been buried inside its wall since the day I made them.** Every single one!

I also wanted exploring to pay off, so I added a few things for the curious:

- A birthday card for Peggy in the break room that you can sign three different ways. She writes back on Day 2 with a reply that matches!
- Leftover sheet cake. There are four slices, and then it says no.
- Twelve odds and ends hidden in rooms.
- A coworker at each of the 17 bullpen desks, with a nameplate, a sticky note and a line from Arthur.
- Doug's computer, which lights up by itself with some strange emails on it.

Arthur pets Gary the ficus now, too. His fingers kept going through the leaves, so I hung the arm further from the camera and scaled it up so it looks the same. Oh, and Dale got a new surname (Hargrove became Whitlock) everywhere.

![Walt at the security desk](img/2026-10-08_walt-at-the-security-desk.png)
![Petting Gary](img/2026-10-08_petting-gary.png)

## 9 October 2026: restrooms, a Day 1 bug pass, and Solitaire

I have a confession. I removed the restroom mirrors by mistake on the 8th, because I thought they were blank picture frames. They're back now, with Arthur's reflection, and the restrooms got proper sinks and stalls.

The Day 1 bug pass found two hidden items nobody could reach (boxes were blocking a doorway), a 4×3 m hole in the ground behind the lift shaft, and Doug's web page showing blank in the exported build because the file wasn't packed. I also added invisible walls round the lot, so nobody walks off the edge of the world.

And SilverDesk 98 got Solitaire and a minesweeper clone called "Minefield"! Every card, suit and mine is drawn from shapes, so there are no art files at all. You have to have something to do on your break. The Beta v0.5 and v0.6 builds are dated today, too.

![Doug's computer and the "void" emails](img/2026-10-09_dougs-void-mail.png)
![Solitaire on SilverDesk 98](img/2026-10-09_solitaire.png)

## 23 October 2026: a mandatory orientation video

Arthur's computer now has a Media Player! The first email of Day 1 tells him to watch "Orientation.avi", a corporate training video about how web pages work: tags, broken image paths, hit counters, web rings and guestbooks. (Mandatory, of course. Nobody ever skips those.)

It's meant to teach the puzzle to players who've never seen HTML before. I cut together three recorded takes and gave them a 90s look: 4:3, 15 frames a second, scanlines, on-screen text and audio that sounds like it came down a 28.8k modem.

## 20 November 2026: rewriting the story

I've decided to rewrite the story after Day 1 myself. Here are the main changes:

- **Arthur notices the weird things and stays anyway**, because of the deadline, his boss and denial. He's no longer oblivious.
- **Dale is a cultist, not a slasher.** The serial-killer plot is gone. He never left the building, and the virus in the client sites Arthur is fixing is how he plans to bring something through.
- **Walt still dies at the end, and the ending stays ambiguous.**
- **The building goes wrong from Day 2.** Stairs and lifts take you to the wrong floor, the server room turns into a maze, and there are things at the second-floor windows.

To get ready for that I built a scare toolkit that doesn't depend on the story. There's a figure that appears at a window only while you aren't looking, and is gone when you look a second time. There are stairs and lifts that send you to another floor, and a server room that becomes a maze.

The game also runs as a whole week now, with a save file and a stand-in shift for the days that aren't written yet. The full test suite passes. Two things failed along the way, but they were only tests that printed the wrong wording. (Don't you hate it when it's the tests that are wrong?)

![Something at the window](img/2026-11-20_something-at-the-window.png)
