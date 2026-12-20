# How it started / how it's going: Armoured Command

**How it started (5 October 2026):** an empty Unity 6 project and a setup guide. A week later I brought in my earlier tank prototype: one tank on a gamepad, a platoon of AI tanks to boss around, and an RTS map you could flip to. I didn't take any screenshots that month, so the earliest picture I have is from 19 November. That's when the UI got its art direction: a painting of what the driving view should feel like, with a brass speedometer and a platoon list.

![How it started: the driving HUD mockup, 19 November 2026](img/2026-11-19_driving-hud-mockup.png)

**How it's going (24 November 2026, merged 3 December):** platoons you can hop between, an AI commander with three stances, two-player co-op over the network, mouse-and-keyboard RTS controls, engineers building defences, artillery and strafing runs, half-tracks, 139 sound effects and 154 automated tests. And a HUD that now sits on top of the real game!

![How it's going: the Relay HUD over the game, 24 November 2026](img/2026-11-24_relay-hud-direct-tank.jpg)

**What I learned along the way:**

- **Set up the boring stuff first.** The first week had no gameplay at all, just version control, large-file storage, a task board and tests. It paid off on 15 October. I found that 550 models had been silently replaced by tiny placeholder files (because of capital letters in their file names), and the repository checks were already there, so adding a guard against it happening again was quick.
- **Test with two copies running.** Co-op bugs only showed up when I ran the game in two Unity Editors at once. The first pass found ten.
- **A mockup is a target, not a screenshot.** The paintings set the mood. The Relay HUD is drawn over the real game, and it looks plainer. That's fine for now!

**What's next:** wiring the HUD designs into the game's real interface (that work is under way on my machine, not committed yet), and more co-op play-testing.
