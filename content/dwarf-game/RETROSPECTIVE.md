# How it started / how it's going: a dwarf, a mech and one long weekend

**How it started (7 December 2026, afternoon):** twenty-nine world and combat decisions typed out in one sitting (a fallen boiler-hold called Tumun-ghash, forty caged kin, a planar travel gem Gandogar stubbornly calls "the rock", and a refitted civilian forge-hauler named Baraz-Raimu), followed immediately by an overly clever Lua script that tried to turn a bought 589-frame human mannequin into a dwarf by stamping a helmet, goggles, beard braids, cape, and lantern pack onto every frame.

In a frozen idle pose, I briefly thought I'd pulled off a miracle. Then the mannequin rolled, the beard floated three pixels off his chin, and a scale check next to the 44-pixel *GothicVania* townsfolk revealed my "dwarf" was 41 pixels tall. Back to the drawing board!

![How it started: the Lua-stamped reskin on the 41-pixel human mannequin, 7 December 2026](img/2026-12-07_first-reskin.png)

![Rebuilding Gandogar properly at 34 pixels tall next to a 44-pixel human, alongside the 59-pixel Baraz-Raimu war-mech](img/2026-12-07_mech-scale-check.png)

**How it's going (15 December 2026):** a playable, blood-soaked vertical-slice foundation in Godot `4.7` built over one intense long weekend! On the surface street of **Velmoor**, you sprint and double-jump at `148 px/s`, climb into **Baraz-Raimu** (`75 px/s` stomp, 12-layer modular pixel art), hammer shells downrange until the fist cannon redlines its `100`-point heat gauge, blast a `70 px` cloud of scalding boiler steam to cool the gun while cooking anything foolish enough to hug your legs, and auto-eject or dash out when the mech's four independent armour zones (`r_arm`, `l_arm`, `legs`, `boiler`) take a beating.

Duck through the doorway into **THE DIG** and the mech stays parked faithfully outside on the cobbles while you explore a `2 x 2` underground mine on foot, tracking both areas on a live corner and `M`-toggle minimap, chipping `scrap_brass` and `bone_iron` veins, unlocking the double-jump pack, fanning a six-shot revolver whose final chambered round hits for double damage, resting at Shard-anchor crystals, and scrambling back to your `blood_cairn` if the spitting subterranean locals drop you first. Even better, headless GDScript probes (`probe_combat`, `probe_mech`, `probe_rooms`) verify the whole loop automatically in seconds.

![How it's going on the street: Baraz-Raimu turning a pack of grunts into pixel gibs, captured 15 December 2026](img/2026-12-15_mech-cannon.png)

![How it's going underground: exploring THE DIG on foot with ore veins, Shard-anchor checkpoint, jump-pack upgrade, and minimap](img/2026-12-08_the-dig-mine.png)

**What I learned along the way:**

- **Check pixel scale before rendering 589 frames.** Measuring silhouettes against a 16-pixel tile grid and a 44-pixel human bystander *first* would have saved the entire mannequin-stamping detour. Once Gandogar dropped to 34 pixels and Baraz-Raimu hit 59 pixels (3.2 tiles), the whole visual comedy and menace of a tiny furious Boilerwright climbing out of a walking furnace clicked immediately.
- **Make the mech strong by giving it awkward problems, not weak guns.** Letting the fist cannon hit hard while forcing redline lockouts, stationary steam vents, four breakable limbs (including a `0.4x` legless skid-crawl), and narrow `mech_allowed = false` mine doors makes hopping *out* of the mech feel just as tactical as climbing *in*.
- **Borrow clean plumbing, build your own hook.** Pulling the Apache-2.0 state machine and behaviour tree from *Bread Adventure* saved a full day of boilerplate so that same weekend could go into heat venting, part destruction, revolver last-round crits, and headless combat probes.
- **Be upfront about placeholder packs.** The *GothicVania* buildings, the grunts, and the squashed white test body are bought scaffolding; the custom squat Gandogar sheet, Baraz-Raimu, the gore system, and the combat/room architecture are mine.

**What's next:** wire the finished 34-pixel squat Gandogar sprite sheet into the live player scene in place of the squashed white mannequin, fix the stale `hud.bind` call in the standalone `demo_show.tscn` capture scene so the `HEAT` bar renders there again, and build the first full stage from the vertical-slice plan: **The Bellwright's Toll**, a ruined gothic cathedral where Kalgun's bells still ring over the Pit.
