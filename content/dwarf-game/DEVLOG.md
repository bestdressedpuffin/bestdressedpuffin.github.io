# Gandogar (working title): devlog

## 7 December 2026: A dwarf, a mech and a grudge

This whole project kicked off as a massive world-building and systems brainstorm before I opened Godot even once. In ONE sitting I locked down twenty-nine design decisions for a 2D gothic grimdark action-platformer with mostly gallows humour and an absurd amount of pixel gore.

Here's the premise that came out of that afternoon: Gandogar was a Boilerwright in the deep dwarven hold of **Tumun-ghash**, meaning he maintained the pressure-seals and heavy industrial frames, right up until two different flavours of traitor cracked the hold open to Hell. (**Kalgun the Bellwright** sold the gates out of pious cowardice to buy quiet, while **Brasshand Ivruk** traded dwarven hulls for Infernal forge-secrets out of pure ambition.) Now forty surviving kin sit in cages down in the Pit, and Gandogar hops across dimensions using a stolen planar gem he refuses to call anything grander than **"the rock"** (its proper Khuzdul-rooted name is the *Nala-stone*), taking grim bounty contracts out of a ruined border-town tavern called the **Idle Anvil** in **Velmoor** while hunting a lead back down to his hold. Every survivor you eventually haul out relights another dead forge or shuttered hall in the ruined hub of **Azan-gathol**. Along the way you deal with delightful locals like **Ysolde Marrow** (whose tithe-gates run on borrowed time) and **The Hinge**, an unfortunate soul permanently wedged inside doorways.

Because I bounced ideas back and forth with an AI assistant during that session, I set one strict rule in the Game Design Document from line one: every single idea the AI pitched is tagged `PROPOSED`, and every decision I actually approved or wrote myself is tagged `CREATOR`. That way, six weeks from now, I never confuse unapproved filler lore with my own calls!

Before touching art, I also audited Godot 4.7 add-ons so I wouldn't waste my weekend reinventing wheels: **Phantom Camera** for smooth framing when boarding or ejecting, **MetSys** on standby for full metroidvania map editing later, **Aseprite Wizard** for sprite sheets, and open-source **Bread Adventure** scripts for finite state machines and enemy behaviour trees (which let me skip pulling in heavy C++ extensions like LimboAI once I saw Bread Adventure already covered both FSMs and BTs in clean GDScript). For stand-in world dressing, I grabbed the *GothicVania* town/interior packs, a *Dead Revolver* UI/mannequin prototype pack, and controller prompt icons. I'm never going to pretend bought placeholder tiles are my drawings; they're scaffolding so I can test whether stomping down a cobblestone street in a dwarven war-mech actually feels awesome.

![Close-up of the custom 34-pixel squat Gandogar sprite built later that afternoon: steel helm, glowing goggles, twin-braided beard, red cape, axe, and lantern jump-pack](img/2026-12-07_squat-gandogar-idle-zoom.png)

## 7 December 2026: Making the dummy look like a dwarf

My first attempt at putting Gandogar on screen was way too clever for its own good. The prototype pack I bought came with a super fluid grey human mannequin spanning **290 movement frames and 299 combat frames** (589 frames total!). I thought, "Hey, why animate from scratch when I can write a Lua script (`reskin_gandogar.lua`) in Aseprite to recolour the grey skin ramps into leather and steel, track each frame's head bounding box, and automatically stamp a helmet, glowing goggles, twin beard braids, a red cape, and a brass lantern jump-pack onto all 589 frames?"

And look, in a standing idle frame, it genuinely worked! Then I played the roll, flip, and heavy slash animations and burst out laughing. Whenever the mannequin tucked into a somersault or leaned deep into a lunge, the head-box heuristic guessed wrong and Gandogar's beard and helmet drifted off his skull like a loose hat in a windstorm. Worse still, even when the stamps stayed put, the mannequin was **41 pixels tall**, practically eye-to-eye with the **44-pixel** *GothicVania* townsfolk! A dwarf who is the same height as a human bartender isn't a dwarf; he's just a bloke in a novelty helmet. (Don't tell Gandogar I called him tall. Or short. Honestly, don't talk to him about height at all.)

![First try: the Lua-scripted reskin stamped across the tall 41-pixel human pack mannequin](img/2026-12-07_first-reskin.png)

So I threw out the stamp trick and built a proper **"squat" Gandogar** from scratch on `64 x 64` cels using a thirteen-layer Python-and-Lua Aseprite pipeline (`CapeBack`, `JumpPack`, `PackFlame`, `LegBack`, `Torso`, `Beard`, `Head`, `Helmet`, `ArmBack`, `LegFront`, `ArmFront`, `Weapon`, and `MuzzleFlash`). He clocks in at **34 pixels tall**, roughly chest-high to a 44-pixel human and nearly as wide across the pauldrons as he is tall. Across seven custom animations (idle, run, jump, fall, axe chop, revolver shot, and jump-pack boost), he finally looks like a grumpy Boilerwright built like a cast-iron stove.

![Second try: custom 34-pixel squat Gandogar across all seven animations](img/2026-12-07_squat-gandogar.png)

![Scale check putting the new 34-pixel squat Gandogar beside a 44-pixel GothicVania townswoman](img/2026-12-07_squat-gandogar-scale-check.png)

## 7 December 2026: The mech, and how big is big?

Once Gandogar was the right height, I needed his ride: **Baraz-Raimu** ("Red Fist"), which in the lore isn't some sleek military Gundam, it's a riveted civilian forge-hauler frame that Gandogar bolted armour plates, twin smokestacks, a bronze beard-grille, and a massive crimson piston-fist onto.

Learning my lesson from the dwarf sprite, I drew the Baraz-Raimu stand-in on `96 x 96` cels split across **twelve independent part layers** (from `Smoke` and `Boiler` at the back through `Torso`, `Beard`, `Pauldrons`, `Arms`, `Legs`, and `FX` up front) across five core animations: idle, heavy stomp walk, piston punch, axe swing, and fist-cannon blast. Keeping every limb and boiler plate on its own layer wasn't vanity; it meant the gameplay code could later damage, spark, or blow off individual parts (left arm, right arm, legs, boiler) without redrawing the whole sheet!

Before importing anything into Godot, I ran a proper pixel ruler lineup on a 16-pixel floor: the 44-pixel *GothicVania* barmaid, the 34-pixel squat Gandogar, and Baraz-Raimu. The mech's armoured crown hits **51 pixels** (**59 pixels** to the tops of its twin chimneys), which puts it right around **3.2 tiles tall**, towering over both dwarf and humans while still fitting under cathedral arches and street gantries. That hit the exact silhouette I wanted! Meanwhile, so I could start coding fast movement and melee hitboxes immediately without waiting to slice all 589 combat poses for the custom dwarf, I also ran a second quick squash pass on the white prototype mannequin: dropping its torso down by four pixels and chopping three pixels out of its shins so the temporary test body matched Gandogar's short 34-pixel hitbox right away.

![Twelve-layer animation sheet for the Baraz-Raimu war-mech stand-in: axe swing, fist cannon, idle, piston punch, and walk](img/2026-12-07_mech-standin-animations.png)

![Scale check on a 16-pixel tile floor: 44-pixel barmaid, 34-pixel squat Gandogar, and 59-pixel Baraz-Raimu](img/2026-12-07_mech-scale-check.png)

![Shortening the white gameplay test mannequin's torso and legs so its hitbox matches dwarf proportions](img/2026-12-07_shorter-legs.png)

## 7 December 2026: First thing that moves

Sunday evening was time to stop fussing over pixels in Aseprite and make something stomp down a street in Godot `4.7`.

Instead of hand-clicking forty input actions and sprite frames inside the Godot GUI (where one accidental misclick hides inside a `.tscn` diff), I wrote a small builder script (`tools/build_workshop.gd`) that wired up the input map, assembled the *GothicVania* cobblestone street and background rooftops, and dropped a scaled-up `80`-pixel test build of Baraz-Raimu onto the road. For character states and enemy brains, I plugged in the Apache-2.0 state machine and behaviour-tree nodes from *Bread Adventure*: clean, tiny GDScript classes (`FiniteStateMachine`, `Selector`, `Sequence`, `Action`) with zero bloat.

One tiny collision wrinkle popped up right away: the street buildings had one-way wooden balconies meant for nimble on-foot platforming, and an 80-pixel iron forge-hauler getting snagged on decorative second-floor window ledges felt silly. Letting the heavy mech hull ignore thin one-way balcony ledges while solid ground held firm made stomping past the townhouses feel weighty and unstoppable. That very first GIF is literally just Baraz-Raimu clanking left and right across Velmoor and blasting cannon rounds down the lane while a bearded townsman watches with his hands on his hips, and honestly? Seeing *my* custom pixel mech clomping through a real scene at midnight felt electric.

![First in-engine workshop recording: Baraz-Raimu stomping past the Velmoor townhouses and firing down the lane](img/2026-12-07_workshop-demo.gif)

## 8 December 2026: Getting in and out

Past midnight on Monday morning, the walking toy turned into an actual game loop, and the whole secret turned out to be **contrast** between the two bodies.

On foot, Gandogar is quick, scrappy, and fragile: he runs at `148 px/s`, launches `-360` on his first jump with a `-320` jump-pack double-jump puff, slips through attacks with a `0.17 s` invulnerability dash, chains a three-hit axe combo, and hurls a spinning throwing blade. Walk up beside Baraz-Raimu, press `E`, and the Phantom Camera retargets smoothly as you climb into the iron cockpit. Suddenly your run speed drops in half from `148` down to a heavy `75 px/s` stomp, your light slash becomes a `100`-damage piston-fist slam with `420` knockback, and `J` fires the heavy fist cannon.

To stop you from just camping inside the mech forever and turning every level into a turret stroll, I built the mech around **HEAT** and **part integrity** rather than a plain green health bar:

- Every cannon shot adds `28` heat out of `100` (passive cooling only bleeds off `18/s`). Hit `100` and the boiler redlines, locking your gun out completely until heat drops all the way back down to `28`!
- Holding `Shift` triggers an active **Vent** (`95/s` cooling), dumping the whole heat bar in one second, at the cost of rooting your legs to the cobblestones while grunts swarm you.
- Incoming hits don't chip a single HP pool; they break **four separate mech parts** (`r_arm` 4, `l_arm` 3, `legs` 4, `boiler` 5, for `16` total integrity). Lose the legs and Baraz-Raimu drops to a `0.4x` sparks-flying skid-crawl; lose the boiler (or hit `0` total) and the frame auto-ejects you skyward so the brawl continues immediately on foot!

The test grunts run a crisp three-branch behaviour tree (`Selector`: Attack if in reach, else Chase if spotted, else Patrol) and burst into procedural pixel gibs and blood arcs (`gore.gd`) when a cannon shell or piston punch connects. Watching that full rhythm click in one continuous run (double-jump in, board, cannon volley to redline, vent, eject-dash out, carve up the survivors on foot) was the exact "oh, THIS is a game" moment I wanted.

![Proof-of-concept loop: boarding Baraz-Raimu, overheating the fist cannon, venting, ejecting, and finishing the grunts on foot](img/2026-12-08_poc-demo.gif)

![Eject-dashing out of Baraz-Raimu onto the Velmoor cobblestones as the HUD switches back to ON FOOT](img/2026-12-15_eject-dash.png)

![Carving into an incoming grunt on foot while Baraz-Raimu idles under the timber gantry behind you](img/2026-12-15_on-foot-brawl.png)

## 8 December 2026: Rooms, a map and things worth picking up

A couple of hours later, the single street test arena grew into a connected multi-room world, and the biggest design question answered itself: *why would you ever voluntarily park a giant war-mech and walk away from it?*

Answer: tight underground shafts where a three-tile-tall forge-hauler physically cannot fit! I replaced the standalone test scene with a persistent `RoomHolder` world linking two rooms through doors: **VELMOOR** (a `3 x 1` surface street where Baraz-Raimu starts parked) and **THE DIG** (a `2 x 2` underground mine room marked `mech_allowed = false`). Step through the mine doorway in or out of the mech and Baraz-Raimu stays parked faithfully on the street outside while Gandogar drops into the dark on foot, and it's still waiting right where you left it when you climb back out. To track where you've been without pulling in the full MetSys editor overhead yet, I wrote a lightweight 64-line `minimap.gd` reading from a single room-graph dictionary: it draws a live corner map at all times, and pressing `M` pops open a centred `MAP (M)` overlay labelling `VELMOOR` and `THE DIG`.

Once there were two rooms to travel between, a whole pile of interconnected toys went in during the same late-night push:

- **Six-shot revolver** (`Shoot L`): fires crisp hitscan/projectile rounds with six brass chamber pips under the health hearts, a `0.95 s` reload, and a nasty gunslinger hook where the **sixth and final bullet in the drum deals `2x` damage**.
- **Weaponized Vent steam cloud**: remember how venting heat in Baraz-Raimu rooted you in place and felt purely punishing? Now venting blasts a `70 px`-radius cloud of scalding boiler steam that cooks nearby grunts while cooling your gun, turning a defensive cooldown into a greedy close-range gamble!
- **Mining, gear gating, and Souls-style death**: `THE DIG` holds `scrap_brass` and `bone_iron` ore veins you chip apart with axe swings (heavy hits yield double ore), red crystal **Shard-anchor** checkpoints, spitting underground enemies, and a **jump-pack upgrade** sitting on a high ledge that unlocks your double-jump (`jumppack_mk2`) once collected. Die down there, though, and your carried resources drop on the floor in a `blood_cairn` you have to fight back to recover! (Sorry, Gandogar.)
- **RAGE meter** (`+5` per hit landed, `+15` when hurt) wired into the HUD ready for Fury/Spite finishers, plus two headless Godot verification scripts (`probe_combat.gd` and `probe_mech.gd`, joined by `probe_rooms.gd`) that simulate room transitions, mining, double-jump gating, overheating, part breaks, and death drops in two seconds from the command line without me touching the keyboard.

![Inside THE DIG on foot: Shard-anchor checkpoint crystal by the door, chipped scrap-brass ore vein, jump-pack pickup on the ledge, bone-iron vein, and the corner minimap](img/2026-12-08_the-dig-mine.png)

![Pressing M inside the mine toggles the centred room-graph map showing the 3x1 VELMOOR street connected to the 2x2 underground shaft of THE DIG](img/2026-12-08_expanded-map.png)

![Venting Baraz-Raimu's boiler on the street now blasts a 70-pixel cloud of scalding steam that shreds grunts crowding the hull](img/2026-12-15_vent-steam-cloud.png)

## 15 December 2026: Where it stands

One week after writing down those initial twenty-nine design notes, I recorded a clean set of 15 December captures at `1440 x 810` using Godot's frame-locked Movie Maker mode (`--write-movie --fixed-fps 30`), which drives a scripted input run (`demo_show.gd`) and saves deterministic frames even when nobody is at the controls.

Of course, recording the showcase immediately exposed one classic fast-prototyping regression! Between the 8 December proof of concept and today, I had rewritten `hud.gd` for the new `world.tscn` room-and-revolver architecture, and the older standalone `demo_show.tscn` showcase script still expected the previous `hud.bind` wiring. The showcase scene still ran and blasted grunts into glorious crimson confetti, except the mech's `HEAT` bar quietly failed to draw during the scripted Movie Maker clip while working fine in `world.tscn`. Honestly, I'm leaving that note right here in the devlog because that is peak solo-dev reality: fix five things at 2 AM, break one older demo harness you forgot existed.

Looking at the 15 December build honestly: the Velmoor street tiles, the bearded bystander, the black-and-red test grunts, and the squashed white running mannequin are still bought placeholder packs, while the `Baraz-Raimu` pixel mech, the 34-pixel squat Gandogar sprite sheet waiting in `art/gandogar/squat/`, the four-part mech damage model, the heat-and-scalding-vent gunnery, the six-shot double-damage-last-round revolver, the street-to-mine room loop, the minimap, and the procedural gore fountain are all mine and humming along cleanly.

Next up: swap that white squashed mannequin out for the finished 34-pixel squat Gandogar sheet, repair `demo_show.tscn`'s `hud.bind` hookup so the showcase clip shows the `HEAT` bar again, and start building the vertical slice's first true boss district, a ruined gothic cathedral called **The Bellwright's Toll**.

![Velmoor street in the 15 December build: white dwarf-sized stand-in beside the parked Baraz-Raimu mech with incoming grunts and the corner minimap](img/2026-12-15_street-today.png)

![Baraz-Raimu unloading its fist cannon into a crowd of grunts in the 15 December Movie Maker capture](img/2026-12-15_mech-cannon.png)
