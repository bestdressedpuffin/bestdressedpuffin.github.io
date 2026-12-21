# How it started / how it's going: Skyfront: Dreadnought

## How it started

![How it started on 7 August 2026: the lone 40x72 pixel 2D flagship sprite, enlarged eight times](img/2026-08-07_first-pixel-ship_x8.png)

![Ten days later on 17 August 2026: white greybox hulls hovering over an acid-yellow debug plane under the temporary title IRONCLOUD](img/2026-08-17_ironcloud-greybox-ship.png)

On 7 August 2026, *Skyfront: Dreadnought* was a `40 x 72` pixel 2D top-down sprite that lasted less than a week before I realized aerial battleships needed real 3D altitude, mountain ridges, and cloud banks. Ten days later it was called **Ironcloud**: white rectangular prisms hovering over a neon-yellow plane where my first broadside torpedoes detonated against their own cruiser on frame one! Even in those white boxes, though, one thing felt immediately right and has never changed since: you give helm and range orders like an admiral on a flag bridge, while individual turrets track, elevate, and fire on their own whenever targets enter their arcs.

## How it's going

![How it's going in battle: cel-shaded, oil-painted warships trading broadsides over patchwork European farmland above a physical brass command dock](img/2026-12-15_battle-over-farmland.png)

![How it's going on the campaign table: Turn 11 of Spring 1941 on the 152-sector Admiralty chart, with red threat rings, War Support at 80 Resolute, and Cabinet directives under way](img/2026-12-15_campaign-map-turn-11.png)

![Designing a superfiring 14-inch dreadnought in the 3D Sky-Dock with live raycast firing arcs, boiler draught, and weight trim](img/2026-12-15_sky-dock-designer.png)

Four months and over two hundred commits later, *Skyfront: Dreadnought* is a two-layer dieselpunk grand-strategy and real-time naval tactics game set in an alternate 1938 where the world's great dreadnought navies took to the sky:

- **The Strategic Admiralty Chart**: 3,821-vertex Natural Earth coastlines cut into `54` regions and `152` Voronoi sectors styled like a paper-and-ink 1938 Naval Staff map, complete with brass silhouette fleet tokens, ground armies, marine landing parties, a 12-node Research Board, multi-slip Imperial Navy shipyards, aetherite upkeep, three-chapter War Cabinet directives, thirty branching Teleprinter diplomatic cables, historical Royal Navy admirals (Cunningham, Tovey, Somerville, Ramsay, Fraser, Harwood) with wardroom bonds and a permanent Roll of Honour, Staff Estimate battle previews, red threat rings, and full campaign Save/Load.
- **Real-Time Tactical Battles**: fought across four procedurally generated painterly arenas matched to the contested sector (*Ocean*, *Field*, *City* docking towers, and *Highland* crags), featuring five mission modes, crew morale and flagship rallies, rolling vision-blocking storm fronts, drifting aerial minefields, subsystem critical hits, momentum ramming, world-space oil brushstrokes that don't "shower-door" across your monitor, and a tactile brass bridge dock of engine telegraphs, bat toggles, rotary dials, and flip-up torpedo safety guards.
- **The 3D Sky-Dock & Steam Multiplayer**: free-placement 3D warship construction where funnel draught, fore/aft trim, three-zone armour thickness, and raycast superstructure firing-arc obstructions carry directly into battle, plus 1v1 and 2-player Co-op versus a `2x`-budget AI over Steam!

## What broke along the way

So, SO much, and the git log hides none of it:

- Multiplying a scale constant twice put every brass fleet counter's click box **two units behind the counter**, while a second bug handed your British battlefleet to **France** the moment you flew across the Channel into French airspace (and a third bug in September made newly launched `HMS` ships defect to neighbouring enemy fleets right out of the shipyard!).
- My first painterly varnish post-process sorted ahead of transparent materials and **erased every cloud, explosion, fog bank, and lake** in tactical combat; two weeks later I wondered why farmland lakes looked like dark craters and realized I had literally dug holes below sea level and painted the dirt blue instead of adding water.
- Expanding tactical maps by `1.5x` caused once-per-second `100 ms` freezes until fog-of-war grid rebuilds were amortized across multiple frames.
- Writing a three-second headless `campaign_bot.gd` player immediately caught an eight-entry modulo bug that sent World War II **backwards to Autumn 1938 on Turn 9**, alongside AI empires that marched fleets around menacingly while forgetting to build a single new ship.

## What's next

Right now the warship hulls are still clean stand-in geometry and the audio runs on procedural placeholder cues. My roadmap from here is to keep tuning the campaign by hand, finish building the custom 3D ship and environment assets solo, and then roll out tactical **fleet formations**, a proper **music** score, **supply lines**, and **playable Germany** next, with playable **USA, Russia, Japan, and France** standing as the long-term "some day" end goal!
