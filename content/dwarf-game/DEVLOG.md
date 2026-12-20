# Gandogar (working title): devlog

## 7 December 2026: A dwarf, a mech and a grudge

This game started as a design document rather than code! In ONE sitting I wrote down 29 decisions. A dwarven hold called Tumun-ghâsh, lost to Hell. A dwarf named Gandogar, who became a bounty hunter afterwards. A refitted mining mech called Baraz-Raimu ("Red Fist"). A tavern hub called the Idle Anvil. Souls-style death. And full gore. (Of course.)

I worked the ideas through with an AI assistant. I should say that the documents mark its suggestions as PROPOSED and my own calls as CREATOR, so I can always tell later which is which. The important calls are mine!

I also researched which Godot add-ons could save me time: a metroidvania map system, state machines, dialogue, camera and Aseprite import. And I bought some placeholder art: a prototype player and enemy, the GothicVania town and interior packs, and some UI and controller-button packs. I'm not going to pretend that's my art.

## 7 December 2026: Making the dummy look like a dwarf

My first try at Gandogar was a script that repainted the prototype pack's grey mannequin. I gave it a steel helmet, a braided beard, a red cape and a lantern jump-pack, and the script stamped them onto every one of almost 600 frames. And it worked! Sort of. The stamps slid around in rolls and flips, and the figure was human height, which is far too tall for a dwarf. (Don't tell him I said so.)

![First reskin of the pack mannequin](img/2026-12-07_first-reskin.png)

So I started again, with a "squat" Gandogar built from scratch. The frames are 64 × 64 and he's about 34 pixels tall, next to the 44-pixel GothicVania humans. He has an axe, a revolver and a jump-pack, and seven animations: idle, run, jump, fall, axe attack, shooting and jetpack boost. It's the first version that looks like the character in my head!

![The squat Gandogar, all seven animations](img/2026-12-07_squat-gandogar.png)

## 7 December 2026: The mech, and how big is big?

Next came a stand-in for Baraz-Raimu, drawn the same way, with every part on its own layer: cape, boiler, arms, legs and beard plates. That way the game can break or swap one part at a time later on. A scale check put the barmaid, the dwarf and the mech side by side on a 16-pixel floor, and the mech comes out about three tiles tall. That's BIG. Good!

![Scale check: barmaid, dwarf, mech](img/2026-12-07_mech-scale-check.png)

I also squashed the pack mannequin down to dwarf proportions and then shortened its legs again. That gives the game a dwarf-sized body to animate with until the real sprites go in.

![Mannequin legs before and after](img/2026-12-07_shorter-legs.png)

## 7 December 2026: First thing that moves

That evening I set up the Godot project. Instead of writing a state machine and enemy AI myself, I took the ones from the open-source *Bread Adventure* project (Apache-2.0). Why reinvent something that already works?

The first recording is just the mech walking around a GothicVania street and firing, with the town's bearded resident watching. It's not much, but it's MY mech in a real level.

![The first workshop recording](img/2026-12-07_workshop-demo.gif)

## 8 December 2026: Getting in and out

Past midnight it became a proof of concept! Gandogar has a three-hit combo, a throwable blade, a jump-pack double jump and a dash. Walk up to the mech and press E to board it. Inside, the fist cannon builds up HEAT until it overheats and locks you out. Venting cools it quickly, but it roots you in place. Then you eject and finish the job on foot.

The grunts use a simple behaviour tree (attack, chase, patrol), and they come apart in blood and flying chunks. It's all placeholder art, because what I'm testing is the feel. And the feel is good!

![The proof-of-concept run](img/2026-12-08_poc-demo.gif)

## 8 December 2026: Rooms, a map and things worth picking up

In the next couple of hours the single test level turned into a small world. There's a street room and a mine room joined by doors, with a minimap (M makes it bigger). The mine is on foot only, so the mech stays parked outside. I also added a pile of things:

- Ore veins you chip with the axe.
- A jump-pack upgrade lying on the ground.
- Shard-anchor checkpoints.
- A revolver whose last bullet in the drum does double damage.
- Enemies that spit.
- A scalding steam cloud when the mech vents.
- A RAGE meter.

And when you die, you drop your resources and have to go back for them, souls-style. (Sorry, Gandogar.)

The last saves that night were small test scripts that check the combat and the mech without me having to play through.

## 15 December 2026: Where it stands

I recorded the game as it is today with Godot's movie maker, which saves every frame without needing someone at the keyboard. Gandogar is still the white mannequin, and the town is still bought art. But the mech, the gore and the loop (stomp, shoot, vent, eject, brawl) are mine, and they work!

Next on the list: put the squat Gandogar into the game in place of the mannequin, and fix the old showcase scene, which broke when I rewrote the HUD.

![Firing the cannon, 15 December capture](img/2026-12-15_mech-cannon.png)
