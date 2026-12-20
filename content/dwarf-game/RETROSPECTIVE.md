# How it started / how it's going: a dwarf, a mech and one long weekend

**How it started (7 December 2026):** a bought prototype mannequin that my script had dressed up as a dwarf, with a helmet, a braided beard, a cape and a lantern jump-pack stamped onto every frame. It looked like a dwarf in a still. But it was human height, and the stamps slid off in every roll and flip.

![How it started: the reskinned mannequin, 7 December 2026](img/2026-12-07_first-reskin.png)

**How it's going (15 December 2026):** a playable little slice in Godot! Gandogar runs in, climbs into his mech Baraz-Raimu, fires the fist cannon until it overheats, vents a cloud of scalding steam, jumps out and finishes the fight on foot. There's a street and a mine, a minimap, checkpoints, ore to chip, and enemies that come apart in a LOT of blood.

![How it's going: Baraz-Raimu firing its cannon, captured 15 December 2026](img/2026-12-15_mech-cannon.png)

**What I learned along the way:**

- **Proportions first.** I spent my first hours making the mannequin look like a dwarf before checking how tall it was. A scale check next to the GothicVania townsfolk showed it was the wrong size, so I rebuilt Gandogar at 34 pixels tall. The lesson is to check the scale before the details.
- **Borrow the boring parts.** The state machine and enemy AI come from the open-source *Bread Adventure* project. That let me spend my time on what makes this game different: getting in and out of the mech.
- **Placeholder art is fine as long as you say so.** The town, the enemies and the white running figure are bought packs. The mech, the gore and the loop are mine.

**What's next:** swap the white mannequin for the squat Gandogar I've already drawn, then build the first real level from the vertical-slice plan, a gothic cathedral called the Bellwright's Toll.
