# Skyfront: Valkyrie: devlog

## 22 September 2026: Day one, in Godot

Okay, first of all, let me tell you how this whole thing started. *Skyfront: Valkyrie* began as a spin-off of my other game, *Skyfront: Dreadnought*. Dreadnought is all about commanding fleets of flying battleships, and at some point I got curious: what would it feel like to be one of the people flying BETWEEN them? Would it be fun? There was only one way to find out!

So the very first commit is a flight sandbox in Godot. It's a grey canyon of stone pillars (not exactly a work of art), a pilot in an aether-powered flight harness, and a "feel pass" on how she turns, boosts and brakes. That's it. Nothing to shoot yet, and nothing to land on. I just wanted to fly around a bunch of pillars and see if it felt good. (It did.)

The same day I went through the story with the Dreadnought lore and made sure the two games agree on who's who. It's not much fun to write, but if both games live in the same world they need to get along!

![First flight in the Godot prototype](img/2026-09-24_first-flight-cruise.jpg)

## 24 September 2026: Ann gets a body, and something to hit

Two days later Ann, the game's lead, arrived! She came in as a 3D model with her equipment and 17 animations, including a landing dive, a sprint, a rifle and a sword. The enemies were black blobs. The "aircraft carrier" was a blue strip. It wasn't pretty, I'll admit that.

But here's the thing: you could fly in, dive onto the deck and fight on foot. And THAT is the whole idea of the game. It's a flight shooter that turns into a brawler the moment you land. Even with blobs and a blue strip, I knew right away that the idea worked.

![Shooting blob enemies](img/2026-09-24_shooting-the-blob-enemies.jpg)
![Ann's third Godot model](img/2026-09-24_godot-ann-v3.jpg)

## 6 October 2026: Starting again in Unity

Now for the big decision. I moved the whole project over to Unity. Why? Mainly the Asset Store! It has animation packs, character tools and UI kits that I just can't make myself yet, and I'd rather spend my time on the game than reinvent them. Is it a pain to move engines two weeks in? Absolutely. Was it worth it? So far, yes!

The very first Unity screenshot already has a stand-in enemy carrier (a dark, block-built ship), a KO counter and the on-deck controls.

One decision from this day shaped everything after it: every scene, prefab and animation clip is **built by code**. There's one menu item, "Build Everything", and it regenerates the whole game from the source art. That means I never hand-edit a scene, and nothing gets lost when something changes. It sounds a bit crazy, but trust me, it's going to save me again and again.

![First Unity deck assault](img/2026-10-06_first-unity-deck-assault-standin-carrier.jpg)

## 10–11 October 2026: Inside the ship, and a HUD

By 10 October you could fight your way through the INSIDE of the enemy carrier. Landing on the deck is cool, but now you can go in through the door and keep going. On the 11th the HUD arrived, in the slanted, wartime-print style the game still uses today.

The design document also went from v0.6 to v1.0 in two days! That covers costumes, Mossy as a playable commando with twin daggers, support calls, the flagship hub and Operation Edelweiss in the Alps. It's a lot of game to fit into one document, but now I know what I'm building.

![Ship interior brawl](img/2026-10-10_ship-interior-brawl.jpg)
![The deck with the HUD](img/2026-10-11_deck-with-hud.jpg)
![Mossy's first model](img/2026-10-11_mossy-model.jpg)

## 12–13 October 2026: A home base made of boxes

Between missions you live aboard your own carrier, the HMS *Valkyrie's Rest*, and you talk to your crew. I wanted that to feel like coming home after a rough day, so it needed a hub. The first version of that hub was six bare boxes in a row: war room, mess hall, armoury, training, bridge and office. They don't look like much, but boxes are all you need to find out where the rooms should go!

Dialogue with choices came the same week, so you can talk to people in those boxes now. (Pretty exciting conversations, I'm sure. With boxes.)

![The first hub, six boxes in a row (recaptured)](img/2026-10-13_recaptured-hub-rooms-as-boxes.jpg)
![Dialogue choices](img/2026-10-13_dialogue-choices.jpg)

## 14 October 2026: Writing the world down

This was a quiet week on screen, but a very busy one on paper! I rewrote the lore bible, and I kept a register of every place where the story contradicted itself. Then I went through them one at a time and decided each one. Why bother? Because two games in one world means two chances to contradict yourself.

(One of those decisions: the six missing Valkyries come back as a boss wave in Act IV. Yes, that's a spoiler. You're welcome.)

## 19–20 October 2026: Boarding, a better Ann, and the first private room

Lots happened here. Ann V2, rigged by hand in Blender, became her default body. You could now board the enemy carrier, and Act II (Operation Storm Petrel against the *Admiral Scheer*) was playable from start to finish!

Ann also got her own room on the ship: the Observation Blister, a glass bubble on the carrier's side. At this point it was flat orange, with a telescope and a crate for a seat. But it was HERS. Rei, the first recruit with her own model, also turned up in the armoury.

![Ann V2 on deck](img/2026-10-19_deck-ann-v2.jpg)
![Boarding the enemy carrier](img/2026-10-19_boarding-the-enemy-carrier.jpg)
![The Admiral Scheer has fallen](img/2026-10-20_the-admiral-scheer-has-fallen.jpg)
![Ann's first room](img/2026-10-20_anns-room-v1-with-ann.jpg)

## 22 October 2026: The sea gets waves

This one is a small change that changed the whole look of the game. Up to now the sea was a flat blue plane under the clouds. Now it's a real, moving sea with waves! Honestly, I wasn't expecting it to make that much of a difference, but compare the screenshot with any from before and you'll see it straight away.

![The sea gets real waves](img/2026-10-22_the-sea-gets-real-waves.jpg)

## 24 October 2026: The war map

Now you choose your operations from a map of Europe! You send squads out on dispatches and watch the front move. To make that work I wrote the campaign into Acts and Chapters, and planned the Rift, the event that tears the war open after Chapter V. When it happens the wall map in the war room changes too, so you can actually see that something went very wrong.

![Operations dispatch](img/2026-10-24_operations-dispatch.jpg)
![The war room after the Rift](img/2026-10-24_war-room-the-rift.jpg)

## 25 October 2026: The first full playtest

Today I did something scary: I played the game from a fresh save, from the prologue through the Bismarck to Chapter I in the Alps. And guess what? I DIED on the approach to the first carrier. (My own game! I made it!)

I found fourteen bugs along the way, including Ann being able to land on the open sea and WALK ON IT. (Very biblical, but not very realistic.) Eleven of them were fixed the same day. I also added a landing guide, a free retry and clearer objectives, so that the next person who gets killed on the approach at least knows why.

![The Bismarck has fallen](img/2026-10-25_the-bismarck-has-fallen.jpg)
![The opening HUD during the playtest](img/2026-10-25_playtest-opening-hud.jpg)

## 26–27 October 2026: Menus and painted faces

The front-end menus arrived, and the save screen is shown below. A game needs somewhere to start, right? The crew also got painted portraits for conversations, each with a whole set of expressions, so that people can finally look happy, annoyed or worried while they talk to you.

Here's Dot, the ship's telegraphist!

![The save screen](img/2026-10-26_save-screen.jpg)
![Dot's expressions](img/2026-10-26_dot-expressions.jpg)

## 28 October 2026: The biggest day

FORTY commits in one day. I'll say that again: forty! It was a big one. On the hub side, I mocked up every room on paper, picked a direction and rebuilt all seven rooms. The day clock and the END THE DAY button arrived, and the *Valkyrie's Rest* got her real model.

On the combat side it was just as busy. Dual attacks with cut-ins came in, along with a wingman who swoops in to help, new enemy specialists, the Bismarck fleet battle, free sorties and a last stand for when your carrier is under attack. Remember the "build the game from code" decision from 6 October? This is the day it really paid off.

![The war room before the redesign](img/2026-10-28_war-room-before-redesign.jpg)
![The mess hall after](img/2026-10-28_mess-hall-redesign.jpg)
![Valkyrie's Rest in Unity](img/2026-10-28_valkyries-rest-model-in-unity.jpg)
![Mosquito Bite, a dual attack](img/2026-10-28_dual-attack-mosquito-bite.jpg)

## 29 October 2026: Fafnir

Time for the first monster boss! Meet Fafnir, a mechanical wyrm. He went from concept to model to a fight you can actually play in ONE day. I'm not saying he's perfect, but he's big, he's mean and he's down in the screenshot below. (Spoiler: that's you winning.)

![Fafnir is down](img/2026-10-29_fafnir-is-down.jpg)

## 30–31 October 2026: Tools, portraits and a calendar

This one's a bit nerdy, but bear with me. I wrote the tools that keep the game's writing in step with a shared Google Doc. Now I can edit dialogue anywhere and pull it into the game. The portraits were also redone as layered paintings, so they can breathe and blink!

On top of that, the Alps stronghold was rebuilt, and the crew got a calendar (with birthdays, because of course they did).

![The Alps stronghold, rebuilt](img/2026-10-31_alps-stronghold-rebuilt.jpg)
![The calendar](img/2026-10-31_calendar.jpg)

## 1 November 2026: Ann's lookout

Remember Ann's glass bubble that was flat orange? It's now a riveted steel lookout with a real hatch, clouds outside, a red bench, and light that changes from sunrise to sunset. It's a really nice place to sit, and I wish I had one.

I also tried a new, more detailed model for Ann (on the right, below) next to the current one. I wanted to see if it was worth the switch.

![The lookout at sunset](img/2026-11-01_lookout-sunset.jpg)
![Ann V2 next to the new test model](img/2026-11-01_ann-v2-vs-tripo-p1-front.jpg)

## 3 November 2026: Rooms with furniture

Every main room, and every crew member's private room, got a proper detail pass. That means real furniture, painted warship walls and a colour palette for each room. Before this the rooms were pretty empty, so it's nice to finally see them look lived in!

![The crew rooms, v3](img/2026-11-03_crew-rooms-v3.png)

## 4–6 November 2026: Rebuilding the menus

Sixty commits on 4 November ALONE. (I know, I know. I did it again.) I started rebuilding the game's menus in Unity's newer UI system, UI Toolkit, and I did it screen by screen: picking your squad for a sortie, dispatch, contact cards, radio calls, letters, the mess hall, the office and the armoury. Each screen was mocked up first, then built, then captured at 1080p and checked against the mockup. It takes longer, but then I know it matches!

![Sortie deployment](img/2026-11-04_sortie-deployment.png)
![The main menu](img/2026-11-06_main-menu.png)
![The mess hall](img/2026-11-06_mess-hall.png)

## 9–10 November 2026: The wireless and the yard

Two new hub systems arrived. First there's Dot's wireless, where you pick up enemy intercepts and distress calls. Two recruits, Sasha and Dixie, join your crew that way! Then there's Angus's yard, where the ship gets repaired and salvage comes in.

The armoury was rebuilt with a gear locker, and the game got its first proper sound pass. (Did you know that a game with no sound feels weird? Well, now you do.)

## 19–20 November 2026: Tidying up

Not every day can be a forty-commit day. This one was all about tidying up. The crew got new idle animations so they don't stand around like statues, I cleaned up the save system, and I did more work on Ann's new body. I also swept through the project to keep test tools out of release builds, because test tools have no business in a release build.

Then I did a writing review: going through all of the dialogue to make sure every character sounds like an actual person. There's a LOT more of that to do.
