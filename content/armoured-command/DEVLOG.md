# Armoured Command: devlog

## 5 October 2026: An empty Unity project, set up properly

The first day was all groundwork. I made a fresh Unity 6 project with the Universal Render Pipeline, and I set up Git LFS so big binary files (pictures, models and sounds) don't clog the repository. I also wrote a setup guide for Windows, WSL, Linux and macOS. There's no game yet, just a place to put one. (Exciting, I know.)

## 12 October 2026: A place for the design

That week went into tooling. I set up a GitHub Projects board for tasks, and I tried the GitHub wiki for the design documents. Then I moved the Game Design Document and the Lore to a self-hosted Outline server instead.

The same day the project got its first automated test: one tiny check that the right Unity version is running. It's small, but it proves the test setup works, and everything after it builds on that.

## 13 October 2026: The tanks arrive

THIS is the day the project became a game! I imported my earlier tank prototype from its own repository. You can drive a tank with a gamepad, command a platoon of AI tanks, and flip to an RTS map when you want to think bigger.

Later that day I synced its final version too. That brought the commander layer, the HQ, veterancy, howitzers, supply sectors, infantry, directional armour and victory points, along with the third-party asset packs it uses. I also added a cheap check that runs on every pull request.

## 15 October 2026: The case of the 131-byte tanks

This one's a nasty one. 550 of the 3D models were named `*.FBX` in capitals, but my Git LFS rules only listed lowercase `*.fbx`. Git matches those names case-sensitively. So every fresh checkout got tiny 131-byte text files instead of the models, including the animations behind the soldiers. Yes, that means I had 550 models that were each 131 bytes. (Not very scary.)

I fixed the rules, and I also wrote a check that fails if this ever happens again. It comes with tests that rebuild the bug on purpose, to make sure the check really catches it.

## 23 October 2026: Fixing what the play test found

After playing it properly I fixed a whole list of bugs. Allied tanks were parked inside my tank, a tank could end up under the ground, move orders could point at the sky, the HUD text didn't scale with the screen, and losing didn't say DEFEAT. (Rude.)

Each fix got a test that enters Play Mode to prove it stays fixed. I also set up Unity's Smart Merge, so two people editing a scene don't wreck each other's work.

## 4 November 2026: Housekeeping

Late October and early November were quieter. Builds now start in the tank scene, and the Outline server kit moved to its own repository. Scenes and prefabs also became lockable in Git LFS, so only one person can edit one at a time. It's not glamorous, but it saves a lot of pain later.

## 18 November 2026: Platoons and seats

This was the first step of a multiplayer plan, plus a feel pass on the tanks and the RTS side. Tanks are sorted into platoons at the start of a match, and you can jump into any tank in your platoon. The one you leave becomes an AI tank that follows the leader. It's a great way to feel like you're commanding a whole force instead of one tank!

## 19 November 2026: The big day

The busiest day in the history, with 17 commits! Here's what landed:

- AI platoon leaders, and an AI commander that fills the commander's seat when no human does. It has three stances: Push, Defend and Economy.
- Co-op. At first a second player could only steer a tank on the host's screen, but by the end of the day a client could see and play in the host's match.
- Mouse-and-keyboard RTS controls and a production queue.
- Engineers who build defences and repair depots.
- Off-map support: strafing runs, artillery and recon flights.
- A build menu, supply buildings and demolition charges.
- 139 sound clips, a Bf 109 flying over and a half-track that carries a squad.

Testing co-op between two Unity Editors found ten bugs, and all of them are fixed. By the evening there were 154 tests!

The same day the UI got its art direction. I wrote a style guide (brass instruments for the driver, a paper survey map for the commander) and made 22 full-screen mockups. These are paintings of what the menus and HUD should become, not screenshots of the game.

![Main menu mockup](img/2026-11-19_main-menu-mockup.png)
![Driving HUD mockup](img/2026-11-19_driving-hud-mockup.png)
![Commander map mockup](img/2026-11-19_commander-map-mockup.png)

## 23 November 2026: Two other ways to draw the HUD

To compare, I looked at two alternative HUDs. "Pit Wall" is laid out like a racing timing board. "Rangefinder" keeps your eye on the tank with a bearing strip. Both show the same Cromwell, the same speed and the same score, so the comparison is fair. Which one would you pick?

![Pit Wall and Rangefinder side by side](img/2026-11-23_alternate-huds.jpg)

## 24 November 2026: The Relay HUD, over the real game

Then I did a third pass: the Relay HUD, laid over views from the game itself! You can see the low-poly desert, a Cromwell, infantry and tank traps, with real match messages like "Sector A captured!". This is the closest picture to what the game looks like right now. (The tank, soldiers and scenery models come from third-party asset packs.)

![Relay HUD over a game view: driving the command tank](img/2026-11-24_relay-hud-direct-tank.jpg)
![Relay HUD: the command wheel](img/2026-11-24_relay-hud-command-wheel.jpg)

## 3 December 2026: Merged

The two big branches finally got merged into the main line. One had the platoons, the AI commander and the first co-op. The other had the new units, engineers, support and PC controls. Merging two big branches is always a little scary, so I'm glad it's done!

## 4 December 2026: The squeal

One of the tank-track sound loops was almost all high frequency, a thin whine around 6.6 kHz. So whenever a moving tank picked it, it squealed. I deleted it and kept the two good track loops. Not every fix is code!
