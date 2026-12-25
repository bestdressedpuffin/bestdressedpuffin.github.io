# How it started / how it's going: Skyfront: Dreadnought

## How it started

![How it started on 7 August 2026: the lone 40x72 pixel 2D flagship sprite, enlarged eight times](img/2026-08-07_first-pixel-ship_x8.png)

![Ten days later on 17 August 2026: white greybox hulls hovering over an acid-yellow debug plane under the temporary title IRONCLOUD](img/2026-08-17_ironcloud-greybox-ship.png)

On 7 August 2026, *Skyfront: Dreadnought* was a `40 x 72` pixel 2D top-down sprite that lasted less than a week before I realized aerial battleships needed real 3D altitude, mountain ridges, and cloud banks. Ten days later it was called **Ironcloud**: white rectangular prisms hovering over a neon-yellow plane where my first broadside torpedoes detonated against their own cruiser on frame one! Even in those white boxes, though, one thing felt immediately right and has never changed since: you give helm and range orders like an admiral on a flag bridge, while individual turrets track, elevate, and fire on their own whenever targets enter their arcs.

## How it's going

![How it's going in battle on 24 December 2026: a fight over farmland, with the bridge dock along the bottom](img/2026-12-24_battle-today.png)

![How it's going on the campaign: the chart of Europe on its table in the flagship's cabin](img/2026-12-24_campaign-today.png)

![How it's going in the Sky-Dock: a dreadnought in the drydock](img/2026-12-24_sky-dock-today.png)

Four and a half months and two hundred and fifty or so commits later, it's a two-layer strategy game set in a 1938 where the world's navies took to the sky. You run the war on a chart of Europe, and when two fleets meet you can settle it on the chart or fight it yourself in real time.

The quickest way to say how far it's come: in August the flagship was a 40 by 72 pixel sprite, and now there are 42 modelled hulls for six navies. In August the strategic map was five markers hovering in the dark, and now it's 152 sectors.

Here's what is in today's build.

- **The campaign.** Europe redrawn from real coastlines, on a plotting table in your flagship's cabin. The panels are windows you can drag about with the map live behind them. A staff estimate tells you how an attack should go before you commit. Divisions need supply roads and come in three kinds, cities need a division to take them, and the turn stops to ask you when the enemy comes for your ground. A German admiral called von Rehden hunts your fleets and learns from his defeats. Your own admirals ask for things, sailors write letters home, and Norway, Sweden and Spain can be won or lost. Chapter 2 has two roads to Berlin, research ends in doctrines you can't take back, and a newspaper called The Daily Signal reports your war to you. Admiral Cunningham teaches all of it in six lessons.
- **The battles.** Real ships and planes over painted farmland, islands and cities, including London, Paris and Berlin laid out from real coordinates. The ground shows what you built in that sector, the seasons change the fight, and when a Flag Ship falls the battle becomes a chase. You can board a broken enemy, once, at one in five. The bridge is one riveted dock of levers and dials, and there are about 70 new sounds and music that follows the fight. The five missions, Steam 1v1 and co-op were already there.
- **The Sky-Dock.** You build your own warships in a drydock with a harbour town round it, and the Drawing Office files a blueprint traced from the ship you built.

Some of that needs saying plainly. The big playtests were run by bots. They can count, and they can't tell me what's fun. The admirals' portraits and the music were made with AI tools. And the sound levels were checked by a script and still need a proper listen by ear.

## What broke along the way

So, SO much, and the git log hides none of it:

- Multiplying a scale constant twice put every brass fleet counter's click box **two units behind the counter**, while a second bug handed your British battlefleet to **France** the moment you flew across the Channel into French airspace (and a third bug in September made newly launched HMS ships defect to neighbouring enemy fleets right out of the shipyard!).
- My first painterly varnish post-process sorted ahead of transparent materials and **erased every cloud, explosion, fog bank, and lake** in tactical combat. Two weeks later I wondered why farmland lakes looked like dark craters and realized I had literally dug holes below sea level and painted the dirt blue instead of adding water.
- Expanding tactical maps by 1.5x caused once-per-second 100 ms freezes until fog-of-war grid rebuilds were spread across multiple frames.
- A three-second campaign bot immediately caught an eight-entry modulo bug that sent World War II **backwards to Autumn 1938 on Turn 9**, alongside AI empires that marched fleets around menacingly while forgetting to build a single new ship.
- Ship engines, plane engines and the wind were **completely silent**, probably for as long as they had existed. The loops were set to run from 0 to 0, so the game was faithfully playing nothing.
- One long help text on the END TURN button opened a popup you could barely see, and it **ate the first click or key press** after the map loaded. Thirteen checks failed at once and the cause was a tooltip.
- One empty value in the code that asks a ship which navy she belongs to made **every ship in the world British**.
- Oslo was standing at the North Cape, at the very top of Norway, and nobody had noticed. That includes me.

## What's next

A proper campaign played by hand, by me and then by other people, and the tuning that comes out of it. I also need somebody who has never seen the game to try Cunningham's lessons with no help. After that it's tactical **fleet formations** and a **playable Germany**.

Long term, I'd like playable **USA, Russia, Japan and France**, and for the grey theatres round the edge of the chart to open up into a whole world war. That's the "some day" list, and it's a long way off.
