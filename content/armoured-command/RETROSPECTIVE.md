# How it started / how it's going: Armoured Command

**How it started (5 October 2026):** an empty Unity `6000.6.3f1` repository, a `.gitattributes` file, and an instruction doc I had to split in two on the first afternoon because my Windows and Linux shells kept tripping over each other's file paths. A week later I nearly broke my home WireGuard VPN trying to host a design wiki on the wrong Raspberry Pi, then imported 6,236 files from my older twin-stick tank prototype, only to watch 550 of its 3D models turn into invisible `131-byte` Git LFS text pointers because their `.FBX` extensions were capitalized!

I didn't take a single screenshot during that scrappy October stretch (it is hard to photograph invisible 131-byte tanks), so the earliest full-screen visual targets came on 19 November, when I wrote the UI style guide and painted twenty-two target mockups showing what the heavy brass tank instruments and paper survey-map commander view were aiming for.

![How the visual target started: the painted driving HUD mockup from 19 November 2026](img/2026-11-19_driving-hud-mockup.png)

![The 19 November UI art overview sheet across main menu, driving HUD, commander map, build menu, mission briefing, and after-action report](img/2026-11-19_ui-overview.jpg)

**How it's going (December 2026):** a playable co-op mashup of *World of Tanks*, *BattleTech*, and *Company of Heroes* running on a unified `main` branch! Tanks roll in four-hull platoons that pitch and roll over desert dunes (`TiltPivot`), calculate real shell drop and target lead out to `110 m`, bloom an accuracy cone with live `PEN / RISKY / BOUNCE` armour previews, suffer ten-second knocked-out tracks, jammed turrets, and stunned loaders, and let you hot-swap (`Possess`) into any surviving tank in your troop at the press of a button.

Flip up to the RTS commander map (`Tab`) and there's per-team line-of-sight fog of war (`150 m` for tanks, `90 m` for infantry), a two-lane HQ production queue, six infantry squad types, combat engineers hammering together MG nests, bunkers, and sector-locking supply depots, squad-ferrying half-tracks, off-map Bf 109 strafing runs and artillery barrages, an `AICommander` with three doctrines (`Push`, `Defend`, `Economy`) that fills empty seats, two-player network co-op running over compact `< 1,000`-byte host snapshots at `12 Hz`, 138 clean sound clips (after tossing one `6.6 kHz` squealer!), and 154 automated EditMode and PlayMode tests. Better yet, the HUD designs have moved off concept paintings onto the actual desert prototype, first with the **Relay HUD** layout pass and now as live switchable Unity widgets on the **Field Telegraph** UI branch.

![Relay HUD laid directly over the desert prototype scene, 24 November 2026](img/2026-11-24_relay-hud-direct-tank.jpg)

![Commander map mockup showing the paper survey aesthetic and platoon roster](img/2026-11-19_commander-map-mockup.png)

![Live in-engine Unity capture from the merged December build testing the Field Telegraph (Company of Heroes style) HUD widgets over TankProto](img/2026-12-03_field-telegraph-tank.png)

**What I learned along the way:**

- **Set up the boring guardrails before the fun stuff, and test the guardrails too.** Spending Week One on LF rules, LFS locking, and a one-second static Python check (`check-repo.py`) felt slow right up until 550 uppercase `.FBX` models checked out as 131-byte pointers while `git lfs fsck` claimed everything was fine. Inspecting actual Git index blobs and locking `.unity` scenes read-only meant two huge November branches merged on 3 December with zero scene conflicts.
- **Keep gameplay wiring in code (`Awake()`) whenever you can.** Attaching new systems (`Platoon`, `AimDispersion`, `ModuleDamage`, `NetWorld`, `AICommander`) at match start instead of hand-editing `TankProto.unity` on every feature branch eliminated 90% of Unity merge headaches and caught stale serialized YAML numbers (like old `70 m` AI ranges and `100` VP caps) cleanly in C#.
- **Co-op bugs hide until two copies run side by side.** Unit tests caught logic mistakes, yet running two Unity Editors in Multiplayer Play Mode uncovered ten bugs in one afternoon, including client infinite ammo, `20`-second disconnect stalls, and Unity turning a `null` recipient list into an empty list after domain reload so network packets went to nobody.
- **Paintings set the mood; greybox screenshots keep you honest.** Lush painted hills flatter every HUD. Dropping the exact same panels over flat desert sand, low-poly asset-pack tanks, and yellow selection rings immediately exposed contrast and clutter issues before I spent days coding widgets.

**What's next:** finishing the live in-engine HUD widget pass (closing the last few sprite gaps on the minimap bezel and placement footprint, and picking the winning pieces between Relay and Field Telegraph), replacing third-party placeholder art piece by piece, and running proper two-machine co-op playtests outside the Editor.
