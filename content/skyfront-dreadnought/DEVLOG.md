# Skyfront: Dreadnought: devlog

## 7 August 2026: It started flat

Here's something you probably wouldn't guess: before this was a 3D game, it was a 2D, top-down, pixel-art one! The oldest file in the whole project is a 40 by 72 pixel sprite of the player's ship. The README still remembers the switch, too: "the game moved from a 2D pixel-art top-down view to full 3D".

I didn't keep a screenshot of that version (I know, I know), so that tiny sprite is the only picture left of it. Here it is, blown up eight times. Look at that thing. It's adorable.

![The original 40x72 pixel player ship, enlarged eight times](img/2026-08-07_first-pixel-ship_x8.png)

## 17 August 2026: Ironcloud, in grey boxes

For a while this project was called IRONCLOUD. (Cool name, right? It didn't last.) The earliest 3D screenshots have "IRONCLOUD - Tactical Combat" across the top, and what's underneath is white block ships on a yellow plane, with a cyan selection ring and big translucent firing arcs.

But look closely, because the control scheme that is still the core of the game was already there. You click a ship to select it, you right-click to send it somewhere, and the turrets fire on their own. I haven't touched that since, because it works!

By the afternoon the screenshots were being saved under the name Skyfront: Dreadnought, so the new name was in. The Strategic Map had also become 3D, with five clickable territory markers floating in the dark. That was TICKET-8 in the old backlog. Everything from this stretch, tickets 1 to 47, is archived in the project's changelog archive.

![Ironcloud grey-box battleship](img/2026-08-17_ironcloud-greybox-ship.png)
![Grey-box battle with smoke](img/2026-08-17_greybox-battle.png)
![The first 3D strategic map](img/2026-08-17_first-3d-strategic-map.png)

## 21 August 2026: A real repository, and a lot of tactical work in one day

On 21 August I finally put the project into git. The first commit set up the rules I work by (AGENTS.md and CLAUDE.md, because I build this with AI coding assistants), moved the 47 finished tickets into an archive, and added a script that syncs the design document with Google Docs.

And then, in the SAME DAY, I built tickets 57 to 63. Here's the list: right-click orders on the minimap, deployment zones at the map edges, an artillery reticle with a scatter circle, a radar ship whose beam really sweeps round (I'd been testing that on the 19th), dive-bombing aircraft and flak bursts. The clouds also became soft particle volumes instead of boxes, and a Python script generated 15 sound effects!

Of course playtesting immediately showed some problems. Planes slid backwards through their turns. And the torpedo bombers could never hit anything, because they fired from about 26 units above any hull and never dived. (A torpedo bomber that can't hit things is just a plane.) I fixed that in the evening.

![Radar sweep test, 19 August](img/2026-08-19_radar-sweep.png)
![Clouds and mountains on 21 August](img/2026-08-21_clouds-and-mountains.png)

## 22 August 2026: Europe, 1938

The campaign moved onto a map of Europe in 1938! The first version was an aged sepia chart texture on a table. Later that day the countries became real polygons, first hand-drawn and a bit blocky, then rebuilt from Natural Earth map data. That took the map from about 650 points to 3,821. Once the polygons looked good, the old chart texture clashed with them, so it came out again.

I also put brass plotting pieces on the map. Why? Because a fleet that's only "2 Fleets" in small text is not something you can read at a glance, and a brass counter looks way cooler anyway.

On the battle side I added control-group camera snaps, and subsystem damage with four critical hits: rudder jam, engine fire, turret disabled and magazine detonation. (That last one is not fun if it's your ship.)

![The sepia 1938 chart on the plotting table](img/2026-08-22_europe-1938-chart.png)
![Province polygons and the first battle prompt](img/2026-08-22_province-polygons.png)

## 23–24 August 2026: Sectors, fleets and many click bugs

The 50 territories became 54 regions split into 152 sectors, so now moving from London to Berlin takes more than four clicks. It feels like a proper campaign! Fleets became named formations with their own ships, stance and movement, and you pick them up by clicking their brass counter.

Well, at least that was the idea. Most of these two days went on clicking going wrong, and it was some of the most ridiculous debugging I've done. Here's the list:

- The fleet's hitbox sat two units behind the counter it belonged to. So you had to click behind it.
- Two separate pieces of code both answered every click and raced each other.
- Fleets changed sides when they flew abroad, because moving a fleet gave it to whoever owned the destination. (Hello, France.)
- A tool rewrote a scene file and quietly dropped the map's main script, so the map was never being built at all!

Each fix is its own commit. By the 24th the AI took turns that actually attacked, neutral countries could be invaded, ground forces existed as named armies, and battles spawned the real campaign fleets instead of a test lineup.

![The sector map on 23 August](img/2026-08-23_sector-map.png)

## 8–9 September 2026: Making it look painted

After a two-week gap I came back with a big pile of things. There were combat effects (layered explosions and engine fires), ship-to-ship ramming, an options menu, fog of war on the campaign map, and sectors that can be owned and fought over one at a time. That was tickets 97 to 99. I also rewrote the art direction in the design document: stylised dieselpunk, hand-painted textures and cel-leaning shading.

Then on the 9th I tried to actually make that happen. I added a painted sky panorama, painted hull, turret and deck textures, and a cel-shade post-process. After that came brush strokes, canvas weave and an aged-varnish tint, so it reads as paint rather than just a filter.

There was one small side effect. That pass also hid EVERY transparent thing in the battle: fog, explosions, clouds and water. It took a third commit to put them all back.

![The painted battlefield on 9 September](img/2026-09-09_painted-battlefield.png)
![England on the painted strategic map](img/2026-09-09_england-close-up.png)

## 10 September 2026: Four kinds of battlefield

Battles now pick a map type from the sector being fought over: ocean, field, city or highland, all from one terrain generator. City maps got docking towers with moored hulls, and fields got farm parcels and hamlets. The open maps had nothing to steer around, so I added air mines. Then I had to thin them out again, because clipping the edge of a field set off three or four at once. (Oops.)

I also learned a new term! Brush strokes sampled in screen space stay stuck to the monitor while the world slides under them. It's called the "shower-door" effect, and it looks exactly as weird as it sounds. So I moved the strokes into world space.

![City map with docking towers](img/2026-09-10_city-docking-towers.png)
![Ocean map](img/2026-09-10_ocean-map.png)

## 16 September 2026: Objectives, quick battles and Steam

First I archived 41 finished tickets as version 0.8.0. Then I gave battles goals beyond "sink everything": Eliminate the Flag Ship, Zone Capture, Break Out and Strategic Bombing. Along with those came siege dreadnoughts, heavy bombers and an Aether Surge ability. Quickplay battles got a points budget, and you can undeploy a ship if you change your mind.

The campaign now replays where your fleets moved after you press End Turn, so you can see what happened. And then came the big one. With the GodotSteam add-on, two players could fight a 1v1 quickplay battle over Steam for the first time!

![Victory report, 16 September](img/2026-09-16_victory-report.png)

## 17 September 2026: Morale, weather and a dock full of switches

A BIG day. Ships now have morale: they waver, break and run, and the Flag Ship can rally them. The battlefield grew by 1.5 times, too. Someone reported that it "moves for a second, then lags". It turned out the fog of war was rebuilding its whole grid in one frame, about 100 ms each time, so now it spreads that work over several frames.

I also added hit sparks, tracers, a kill cam, storm fronts that block sight, an enemy fleet commander with difficulty levels and a loading screen.

The rest of the day went on the command dock at the bottom of the battle screen. I rendered three mockup directions in Godot and picked one. Then I made the controls physical: an engine-order telegraph, bat toggles, a rotary range selector and torpedo keys under a flip-up guard. (Flip-up guards are the best.)

And that night, a two-account Steam match over the internet worked with an exported build. I was pretty happy about that one!

![Command dock mockup A2](img/2026-09-17_command-dock-mockup.png)
![The engine telegraph in a live battle](img/2026-09-17_engine-telegraph.png)

## 18 September 2026: Co-op, and an Admiralty chart

Multiplayer milestones 2 to 4 landed in ONE day: abilities, carriers and aircraft over the network, bombs and flak replayed on the other player's screen, every mission and minefield, and co-op against the AI. Yes, you can now team up against the computer!

Then I wrote a new automated audit of the strategic map, and it found 11 sectors (Wales, Dover, the Midlands and others) whose outlines crossed themselves by a hair, so they drew as holes. Once those were fixed, the map room got its Admiralty chart look: paper colours, blue-grey sea and ink coastlines.

![The Admiralty chart look](img/2026-09-18_admiralty-chart.png)
![A multiplayer client's view](img/2026-09-18_multiplayer-client.png)

## 21 September 2026: A bot plays the campaign

I wrote a headless bot that plays England through the same calls the interface makes, and checks the rules every turn. Does it sound boring? It found a LOT. Its first run turned up a calendar that looped back to Autumn 1938 on turn 9, an End Turn soft-lock, and an AI that never built anything.

After fixing those, the AI powers got real treasuries. I also added a research board, the Imperial Navy screen (shipyard, build queue, repairs), upkeep, veteran crews, campaign save and load, and the first ship designer: the Admiralty Drawing Office. That's a lot of game for one day, and I wouldn't have found half of it by clicking around myself.

![The Drawing Office on 21 September](img/2026-09-21_drawing-office.png)
![Fleet tokens on the chart](img/2026-09-21_chart-tokens.png)

## 22 September 2026: Farmland and water

This one started as a day of playtest fixes. I fixed an enemy fleet that could not be killed (not great), new hulls joining the enemy's fleets, a whole sector filled with border ink north of Gothenburg, and thirty enemy planes turning up where the map said there was one cruiser.

Then I got to do art! I wanted the field map to look like wartime paintings of the French countryside, a quilt of ochre, straw and sage. The lakes kept reading as holes, and I couldn't figure out why until I realised: they WERE holes. I had dug pits below sea level and painted them blue. The fix was a real water surface.

The flat tan slab on the highland map turned out to be the ridge every highland battle is promised, so I reshaped it rather than deleting it. The loading screen with its painted airship battle also shows up in these screenshots.

![Painterly farmland](img/2026-09-22_painterly-farmland.png)
![The loading screen](img/2026-09-22_loading-screen.png)

## 1–2 October 2026: The Sky-Dock

The ship designer went 3D, and I'm really excited about this one! In the Sky-Dock you place parts freely on the real assembled ship. Here's what it can do:

- Guns snap to the centreline and mirror to both sides.
- Funnels have to draw, so too many boilers and they choke.
- Weight changes the ship's trim.
- Armour is split into belt, deck and turret plate.
- Firing arcs are worked out from whatever is in the way, and those arcs carry into battle.

There's also a Sky Trials button that flies your drawing against two destroyers and a cruiser that neither move nor fire, so you can test your new ship without being shot at. After that, all construction moved into the dock, and the Drawing Office became the place you review and file designs.

![The Sky-Dock (screenshot taken 15 December 2026 from the current build)](img/2026-12-15_sky-dock-designer.png)

## 11 October 2026: Giving the campaign a heart

I designed and built the campaign's "engagement layer" in ONE day. It gives you a reason to care about what's happening! There's a War Support meter for the home front, War Cabinet directives in three chapters that lead to victory, 30 teleprinter cables with choices in them, province powers and three stronghold capitals, and battle honours for ships that survive hard fights.

The admirals also became characters. They're alternate-history versions of real men (Cunningham, Tovey, Somerville, Ramsay, Fraser and Harwood). They have service records, skills, traits, 132 lines of temperament and a Roll of Honour. There are even wardroom conversations between pairs who have fought together. They're no longer just a number on a ship; now you'll remember who you lost.

![The Flag List (screenshot taken 15 December 2026 from the current build)](img/2026-12-15_admirals-flag-list.png)

## 19 November 2026: A front door

The game finally has a title screen! (I know, it took me long enough.) It has Continue, New Campaign (with enemy commanders at Recruit, Regular or Veteran), Load, Quick Battle, Options and Quit. There's also a Standing Orders checklist to guide you through the first turns.

The same day I worked on making turns easier to follow. There's now a dispatch card after End Turn, a staff estimate in the battle prompt that tells you how a fight would go if you settled it on the map, replays of enemy and army moves, and threat rings on sectors an enemy stack could take.

The roadmap I settled on that day: play one full campaign by hand and tune it, then formations, then music, supply lines and a playable Germany. I can't wait!

![The title screen](img/2026-11-19_title-screen.png)
![The staff estimate](img/2026-11-19_staff-estimate.png)
