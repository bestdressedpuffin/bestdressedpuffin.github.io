# How it started / how it's going: Skyfront: Valkyrie

**How it started (22 to 24 September 2026):** a grey canyon of pillars in Godot, floating black spheres for enemies, and a flat blue rectangle pretending to be an aircraft carrier. After building fleet-scale airship battles in *Skyfront: Dreadnought*, I wanted to see what that same sky war felt like from inside an aether-powered flight harness, flying between the warships and landing boots-first on their decks. Even with black blobs and sliced-up prototype animations, the moment Ann banked out of a dogfight, dived onto the strip, and launched into a sword combo, I knew the mashup had legs!

![How it started on 24 September 2026: blasting floating black-blob targets above a flat blue slab](img/2026-09-24_shooting-the-blob-enemies.jpg)

![Two weeks later on 13 October, after restarting in Unity: the flagship hub started as six bare procedural boxes (complete with an accidental neon-pink missing-material rug in the Office)](img/2026-10-13_recaptured-hub-rooms-as-boxes.jpg)

**How it's going (December 2026):** nearly five hundred commits later across the design archive and the Unity codebase, *Skyfront: Valkyrie* is a full free-flight dogfighting, Musou-style deck-brawling, and crew-management sequel set after *Skyfront: Dreadnought*, putting that same nameless, genderless Sky Admiral on the bridge of **HMS *Valkyrie's Rest***:

- **Dogfights, Deck Brawls, and Boarding Operations**: scream through flak and fighter screens over an eight-octave Gerstner wave ocean, slam down onto moving enemy carriers and pocket battleships (*Bismarck*, *Admiral Scheer*, Alpine fortresses), fight past shield troopers and Wyrmkult necromancer priests down into armoured boiler rooms, trigger anime split-screen **Dual Attacks** (*Mosquito Bite*, *Bombing Run*), and duel the `22`-metre bone-and-iron mechanical wyrm **Fafnir** in a midnight thunderstorm.
- **Churchill's Angels**: an eighteen-character wing of allied aces, deck crew, and captured rivals, where each pilot takes her callsign from the wartime aircraft used to build her harness (Ann's Spitfire Mk.I, Mossy's twin-dagger Mosquito, Cerby's Hurricane, Victoria's Lancaster, Rei's A6M Zero, Stella's P-51 Mustang), brought to life with `147` layered breathing-and-blinking portrait poses.
- **Living Aboard HMS *Valkyrie's Rest***: seven furnished 3D ship rooms plus private 1-on-1 quarters (including Ann's sunrise-to-sunset riveted lookout blister), rebuilt end-to-end in a cohesive 1943 ring-binder UI Toolkit paper dossier style, featuring six-stat *Dispatch*-style squad radar wheels with Keen/Reluctant morale stamps, Dot's morning **Wireless** distress-call rescues, Angus's **Yard** salvage and ship upgrades, thirteen named **Old Wounds** treated in Med Bay, and a full August-to-winter 1943 Squadron Calendar.

![How combat looks today: Ann surrounded by shield troopers and riflemen on an enemy carrier deck during a multi-ship fleet battle, with Emilia inbound and Mosquito Bite charged](img/2026-12-15_deck-brawl-surrounded.png)

![How the flagship hub looks today: furnished v3 Mess Hall and ring-binder UI Toolkit cards aboard HMS Valkyrie's Rest](img/2026-11-06_mess-hall.png)

**What I learned along the way:**

- **Prove the five-second core verb with ugly cubes before building anything around it.** Flying into a landing dive and swinging a sword felt fun on a blue plank against black spheres on Day Three; everything built since then exists to serve that transition.
- **Generate scenes and prefabs from code (`ValkyrieBuilder`).** Having one *"Build Everything"* command that constructs every scene, material, room, and UI screen from C# scripts let me rebuild all seven hub rooms in a single forty-commit day on 28 October and swap the entire menu stack to UI Toolkit in sixty commits on 4 November without losing a single Inspector reference.
- **Play your own game from a cold save without debug keys.** My first honest fresh-save playtest killed me in `25` seconds, penalized my campaign front for losing, spawned two clone Anns across the Mess Hall table, and let Ann sprint across the open North Atlantic on foot! Every single player-friendly touch in the prologue (free retries, landing guide rings, double-press End Day) came out of getting humbled by my own build.

**What's next:** continuing the character-by-character dialogue pass (backed by the new `SIGNS_OF_AI_WRITING` scanner so every pilot keeps a sharp, distinct voice), cutting a gameplay trailer, and polishing a playable public demo of the Prologue!
