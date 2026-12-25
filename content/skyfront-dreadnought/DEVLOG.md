# Skyfront: Dreadnought: devlog

## 7 August 2026: It started flat

Here's something almost nobody guesses looking at the painted 3D battlecruisers today: *Skyfront: Dreadnought* started its life completely flat! When I opened the very first project folder at the beginning of August, I thought I was making a top-down 2D pixel-art airship tactics game. The oldest surviving file anywhere in the archive is a tiny `40 x 72` pixel sprite of the player's flagship, complete with little grey gun turrets along its spine and dark hull plating.

Why didn't it stay 2D? Because the whole dream of aerial dreadnoughts in an alternate 1938 is **altitude, cloud banks, mountain ridges, and broadsides booming across deep valleys**. The moment I tried faking height differences and superfiring turret arcs on a flat 2D sprite sheet, I realized I was going to spend six months fighting 2D sorting tricks to imitate things a real 3D camera gives you for free on day one. I didn't even save a full-window screenshot of that flat prototype before tearing it up (I know, terrible historian behaviour), so this lone `40 x 72` sprite blown up eight times is the sole fossil from the 2D era. Look at that little guy!

![The original 40x72 pixel top-down flagship sprite from 7 August 2026, enlarged eight times](img/2026-08-07_first-pixel-ship_x8.png)

## 17 August 2026: Ironcloud, in grey boxes

Ten days after abandoning 2D, the game was running in full 3D in Godot `4.7` under the dramatic working title **IRONCLOUD**. (Cool name, right? Sounded like a heavy metal album. Lasted about twelve hours once *Skyfront: Dreadnought* clicked in my head that same afternoon!)

Those earliest morning captures look hilarious now: boxy white battleships hovering over an acid-yellow debug plane with cyan selection rings and translucent wedge-shaped firing arcs. Underneath the programmer art, though, three mechanical decisions landed here across early tickets `1` through `47` that STILL drive every battle four months later:

- **Helm orders, autonomous gunnery**: you click a warship, right-click where you want her helm to come about, and her individual gun turrets track, elevate, and fire on their own whenever a target enters their arc, complete with range-band accuracy falloff (`85%` close, `60%` medium, `35%` long) plus a manual salvo button when you want every barrel speaking at once.
- **Friendly-hull collision lessons learned the hard way**: my very first broadside torpedoes spawned inside their own cruiser's collision box and **detonated against their own hull on frame one**! Adding an explicit `shooter` collision guard stopped my captains from torpedoing themselves before leaving port.
- **Replacing Terrain3D's invisible 2048x2048 checkerboard**: I initially tried a third-party terrain plugin whose `2048 x 2048` debug grid turned invisible or checkerboarded at runtime, so I ripped it out for a clean `512 x 512` procedural heightmap generator that carved real alpine peaks for ships to duck behind.

By late afternoon the screenshots were saving as *Skyfront: Dreadnought*, and `TICKET-8` put the first 3D Strategic Map on screen: five glowing territory pins floating in the dark waiting for a real continent underneath them.

![Morning of 17 August: white greybox battleship and firing-arc wedges under the temporary IRONCLOUD banner](img/2026-08-17_ironcloud-greybox-ship.png)

![Greybox fleet engagement with early smoke plumes and automated turret fire](img/2026-08-17_greybox-battle.png)

![The very first 3D strategic map prototype: five clickable territory markers floating in space](img/2026-08-17_first-3d-strategic-map.png)

## 21 August 2026: A real repository, and a lot of tactical work in one day

On 21 August I finally stopped living dangerously out of loose folders and initialized a proper Git repository! Commit one laid down the pair-programming rules (`AGENTS.md` and `CLAUDE.md`), swept the first `47` finished tickets into `CHANGELOG_ARCHIVE.md`, and wired up a Python webhook script so edits to the Game Design Document sync cleanly with Google Docs.

Once version control was watching my back, I went on a tear through tickets `57` to `63` in a single afternoon: right-click helm orders straight onto the corner minimap, edge-of-map deployment zones, a ground/air barrage reticle with a visible scatter ring, flak bursts, volumetric soft-particle cloud banks in place of hard white cubes, a Python synthesizer script generating fifteen placeholder `.wav` gun/radar/engine cues, and an emerald `360`-degree **radar sweep** ship (tested in a standalone sandbox on the 19th, where I initially had the `3.5`-second sweep cone misaligned 90 degrees off Godot's `-Z` forward heading!).

Playtesting carrier squadrons that evening immediately turned up two comedy physics bugs. First, my new dive-bombers and fighters had inherited the big warships' broadside movement maths, which meant aeroplanes **slid sideways and backwards** through tight turns like drifting rally cars! Second, the torpedo bombers couldn't hit the broad side of a dreadnought because they stayed cruising peacefully at flight altitude (`26` units above the hulls) and dropped their torpedoes straight over everyone's masts without ever diving to deck level. Teaching aircraft bank-and-pitch flight physics and an actual attack dive run turned them from harmless airshow tourists into genuine fleet killers by bedtime.

![Testing the 3.5-second 360-degree emerald radar cone on 19 August after lining it up with Godot's -Z forward axis](img/2026-08-19_radar-sweep.png)

![Concept badge for the brass radar scanner unit](img/2026-08-21_badge-radar-sweep.jpg)

![Soft volumetric cloud banks and alpine ridges in tactical battle on 21 August](img/2026-08-21_clouds-and-mountains.png)

## 22 August 2026: Europe, 1938

Today those five floating pins in the void turned into **Europe, Autumn 1938**! It took three completely different tries in one day before the plotting table stopped fighting itself.

Try one laid a flat, aged sepia map texture across the 3D War Room table with sixteen clickable territory hotspots. It looked atmospheric from far away, and the moment you zoomed in, you couldn't tell where one border ended and the next began. So for try two I hand-traced `24` country polygons, which went great for France (**534 vertices**) and hilariously badly for the Iberian peninsula, which I somehow approximated with **six vertices** like a lopsided trapezoid! Try three did it properly: I wrote an importer over **Natural Earth GeoJSON** coastline and border data, taking the board from ~`650` rough points up to **3,821 crisp vertices** complete with neutral nations and playable sea zones. Fun twist: once the 3,821-vertex polygons looked sharp, their clean coastlines clashed horribly with the painted borders baked into the sepia table texture underneath, so the sepia chart texture had to come right back out again!

To represent fleets on the table, I replaced tiny `"2 Fleets"` text labels (impossible to read across Europe!) with physical 3D **brass silhouette counters** you can spot across the room. Over in tactical combat, I added `1-9` control-group camera double-taps and **subsystem critical hits**: Rudder Jammed, Engine Fire, Turret Disabled, and the dreaded Magazine Detonation. That immediately caused a catastrophic feedback loop: every tick of ongoing Engine Fire burn damage was rolling for *new* critical hits at `60 Hz`, turning one small fire into a machine-gun clang of alert bells until the ship exploded! Restricting crit rolls strictly to attributed shell/torpedo impacts (with a sensible cooldown) saved my eardrums and my battleships.

![Try one on the morning of 22 August: the flat sepia 1938 chart texture before real country polygons replaced it](img/2026-08-22_europe-1938-chart.png)

![Natural Earth 3,821-vertex country polygons, brass fleet counters, and the early battle engagement prompt](img/2026-08-22_province-polygons.png)

## 23–24 August 2026: Sectors, fleets and many click bugs

Whole-country provinces turned out to be way too coarse for a naval war: marching from London to Berlin in three giant hops felt like teleporting across a board game in ten minutes. So on the 23rd I carved the `50` territories into **54 regions subdivided into 152 Voronoi sectors**, replaced unlimited per-click movement with named fleet formations carrying real per-turn movement budgets and **four operational stances**, built a 3D War Room cabin around the table with clouds drifting past the windows, and moved province management onto a **tabbed clipboard dossier** after watching my construction buttons get squashed down to an unreadable `28 pixels` tall in the old sidebar!

Sounds smooth, right? Haha, NO. Almost forty-eight hours of this weekend vanished into the single most cursed chain of mouse-clicking bugs I have ever written. Enjoy my pain:

- **The ghost hitbox**: multiplying `row_z * PIECE_SCALE` twice placed every brass counter's invisible click box **two whole world units behind the brass piece**, so clicking directly on a ship selected nothing while clicking empty cardboard behind its stern picked it up!
- **London's fleet swimming to Dover**: a display offset (`ROW_MILITARY_Z`) pushed London's stationed counter far enough south that it visually sat inside Dover across the sector line, while non-uniformly scaled `Area3D` collision shapes warped raycast hits.
- **Two click handlers racing to ruin your turn**: both an unhandled `_input` raycast AND Godot's `Area3D` physics-picking callback were answering every left-click in unpredictable order, selecting a fleet and immediately ordering it somewhere else on the exact same click!
- **The accidental French defection**: `move_fleet()` updated a fleet's `owner` field from the destination sector's `controller` instead of keeping the fleet's own faction. Fly a Royal Air Navy battlefleet across the Channel to help an ally, and congratulations: **your fleet just defected to France.** (Bonjour, HMS *Hood*!)
- **Spawning backwards & the vanishing universe**: `_spawn_campaign_fleets` briefly spawned attackers from the target sector instead of their origin, and at one glorious point an automated scene-editing script overwrote `ExtResource("1")` on the root node with `SkyboxAnimator.gd`, silently detaching the entire strategic map script so Europe didn't even build!

Every single one of those got hunted down and committed separately. By Sunday night on the 24th, clicking a brass piece selected *that* brass piece, English fleets stayed loyal to England, neutral nations could be invaded, named ground armies marched alongside air fleets, the campaign AI actively attacked across borders, and tactical battles spawned the exact hulls sitting in those campaign formations.

![The 152-sector Voronoi campaign board inside the 3D War Room cabin on 23 August](img/2026-08-23_sector-map.png)

## 8–9 September 2026: Making it look painted

After two weeks away, I came back determined to ditch the clean plastic greybox look and give *Dreadnought* a real visual identity (`TICKET-97` through `99` plus the full painterly art pass).

First came tactical weight on the 8th: multi-stage debris and fireball explosions (fixing a nasty `BarrageShell` node leak that had been piling up orphaned shell instances in memory every salvo!), momentum-based **ship-to-ship ramming** where mass and closing speed crunch hulls together, campaign-map fog of war, sector-by-sector conquest, an Options screen, and a single-speaker `VoiceComms` radio queue so selecting five warships and right-clicking didn't trigger a deafening **five-captain choir** shouting `"AYE, FULL AHEAD!"` in unison.

Then on the 9th I rewrote the art-direction bible around **oil-painted wartime illustration** (inspired by classic Admiralty naval canvases and dieselpunk concept art) and built the shader stack to match: a sweeping painted cumulo-nimbus sky panorama, impasto brushstroke hull/deck/turret camo textures with riveted plate seams, a stepped cel-shade lighting pass, and a full-screen painterly compositor adding directional brush strokes, subtle canvas weave, and warm aged varnish.

It looked gorgeous on opaque battleships, and for about twenty minutes it also caused a minor apocalypse: because the canvas post-process quad sat on the wrong render-priority order among transparent materials, it **erased every single transparent effect in the entire battle**! Fog banks, flak smoke, fireballs, volumetric clouds, and water all vanished into thin air. Re-ordering the screen-space compositor pass after the transparent queue brought the explosions and clouds right back, now sitting *under* the oil varnish where they belonged.

![Oil-painted sky panorama painted for the 9 September tactical battle overhaul](img/2026-09-09_painted-sky-panorama.png)

![Close-up of the riveted impasto camouflage hull plating texture](img/2026-09-09_texture-camo-hull.png)

![Tactical battle on 9 September once the transparent-pass ordering fix restored smoke and clouds under the painterly shader](img/2026-09-09_painted-battlefield.png)

![Close-up of southern England and the Channel on the painted strategic table](img/2026-09-09_england-close-up.png)

## 10 September 2026: Four kinds of battlefield

Fighting over snow-capped alpine crags when your fleets actually collided over the North Sea or downtown Rotterdam felt silly, so today I taught the single procedural battlefield generator to read the **campaign sector's terrain type** and build four distinct arenas on the fly:

- **Ocean**: open water and scattered archipelagos under low cloud decks.
- **Field**: rolling patchwork farmland, hedgerows, and country hamlets.
- **City**: dense urban blocks bristling with tall **mooring and docking towers** where civilian hulls sit tethered at combat altitude, acting as vertical line-of-sight cover!
- **Highland**: steep mountain ridges that block low-trajectory broadsides and radar sweeps.

Because open Ocean and Field sectors initially had almost no vertical cover to steer around, I seeded drifting **aerial minefields** across tactical lanes. Guess what happened on playtest one? I packed the mines densely enough that clipping the corner of a field triggered a sympathetic chain reaction of **three or four mines detonating at once**, vaporizing a healthy cruiser before the helmsman could turn five degrees! Thinning out cluster spacing and blast radii turned minefields into area-denial hazards you skirt under fire rather than instant delete buttons.

Today also taught me a classic graphics term: the **"shower-door" effect**! Yesterday's brush-stroke and canvas-weave overlay sampled its texture coordinates in *screen space*, which looked awesome in a still screenshot and super weird in motion, as if someone had smeared oil paint across your glass monitor while the 3D battleships slid underneath it! Projecting the brush-stroke UVs in **world space** pinned the paint marks onto the hills and hulls themselves, curing the shower-door illusion immediately.

![Fighting among vertical airship docking towers over a City sector battlefield](img/2026-09-10_city-docking-towers.png)

![Sweeping across an open Ocean sector map with world-space painterly water and cloud banks](img/2026-09-10_ocean-map.png)

## 16 September 2026: Objectives, quick battles and Steam

Morning started with some satisfying spring cleaning: archiving another `41` completed tickets as milestone **`v0.8.0`**. Then I tackled a problem that hits every tactics prototype eventually: if every single fight is just "annihilate 100% of the enemy fleet," light cruisers and fast destroyers lose half their job description once heavy dreadnoughts show up.

So tactical combat grew **five distinct mission types**: *Annihilation*, *Eliminate the Flag Ship* (snipe the enemy admiral's hull and break their line), *Zone Capture*, *Break Out* (escort your formation across the far map edge under fire), and *Strategic Bombing*. Alongside them came lumbering **Siege Dreadnoughts**, heavy bomber wings, the **Aether Surge** emergency power ability, and a points-budgeted Quickplay deployment phase where clicking an already placed ship cleanly refunds and undeploys it instead of locking misclicks forever. Over on the strategic table, pressing `End Turn` now plays a sequential movement replay so you don't blink and wonder how three German squadrons suddenly appeared off Jutland.

And then came the milestone I'd been nervously putting off for weeks: integrating **GodotSteam** and peer-to-peer networking! By late night, two players could lobby up over Steam, spend deployment points, and fight a full **1v1 quickplay airship battle** across the network for the very first time.

![Post-battle Victory Report breaking down flagship survival, ships sunk, and tactical objective outcome](img/2026-09-16_victory-report.png)

![Painted airship broadside key art added for the battle loading screen that week](img/2026-09-17_loading-airship-battle.jpg)

## 17 September 2026: Morale, weather and a dock full of switches

What a monster day! First, crews stopped fighting like fearless robots: every warship now tracks **Morale**, wavering under concentrated broadsides or when a sister ship explodes nearby, breaking and running when panicked, and rallying back into line when your Flag Ship blows its **Rally** horn or sinks the enemy flagship (`ENEMY FLAG SHIP FK BISMARCK IS LOST - THEIR CREWS ARE SHAKEN`).

At the same time I expanded tactical battlefields by **1.5x** so flanking cruisers had room to breathe, and immediately got a bug report: *"the game moves smoothly for one second, freezes, moves for a second, freezes."* Profiling nailed it in two minutes! Expanding the map by `1.5x` had more than doubled the cell count of the tactical fog-of-war visibility grid, and my code was rebuilding the **entire grid on a single frame once per second**, burning `~100 ms` in one spike! Amortizing that visibility sweep across several frames smoothed frame times right back to butter. The bigger maps also got rolling **storm fronts** registered on the `vision_blocker` physics layer (`0.45x` sight range and `0.78x` helm speed inside a squall), muzzle tracers, armour hit sparks, a dramatic kill cam, and an `EnemyFleetAI` commander that actually holds a battle line across difficulty settings.

The second half of the day went into replacing flat UI buttons along the bottom of the screen with a tactile, dieselpunk **physical command dock**. I mocked up three layouts directly in Godot, picked direction **A2**, and built every control like brass bridge hardware you want to flick with your thumb:

- A clunking brass **Engine Telegraph** lever with physical speed detents (`STOP`, `SLOW`, `HALF`, `FLANK`).
- Over-centre spring **Bat Toggles** for `FOLLOW` formation and firing `ARCS`.
- A knurled brass **Rotary Selector** for engagement range bands (`CLOSE / MED / LONG`).
- Hazard-striped **flip-up safety guards** covering the port and starboard torpedo firing keys (`FiringKey`), plus a `4 x 3` socketed ability rack and a fix for a minimap bug that had been scattering contact blips like confetti!

Capping off the night: an exported standalone `.exe` ran a real **two-account Steam battle over the internet** with zero desyncs. Fist-pumped at my desk at 1 AM.

![Godot layout mockup A2 chosen for the physical brass bridge command dock](img/2026-09-17_command-dock-mockup.png)

![The live physical command dock in battle: brass Engine Telegraph set to Flank, rotary range dial, bat toggles, and hazard-striped torpedo key guards](img/2026-09-17_engine-telegraph.png)

![Morale and subsystem crits working together in battle: enemy crews shaken after losing their flagship while a shell salvo jams FK Emden's rudder](img/2026-12-15_battle-crit-rudder-jammed.png)

## 18 September 2026: Co-op, and an Admiralty chart

Riding the momentum from last night's 1v1 Steam test, I knocked out **Multiplayer Milestones 2, 3, and 4** in a single push! Active ship abilities, carrier flight-deck launches, dive-bomber drops, flak bursts, drifting minefield triggers, and all five objective modes now replicate deterministically across the network. Better still, I added **two-player Co-op versus the AI**, where two human admirals split command of an Allied fleet against an `EnemyFleetAI` given a `2x` points budget so both players have plenty of steel to shoot at.

With multiplayer humming, I turned back to the strategic Europe board because eleven sectors had been nagging at my eye with weird visual glitches. Rather than hunting polygon vertices by hand, I wrote an automated geometry auditor (`tools/audit_strategic_map.gd`) to test every single one of the 152 sectors for self-intersecting edges and winding errors. Boom: **eleven sectors** (including Wales, Dover, and the Midlands!) had coastline segments that crossed over themselves by a fraction of a unit, causing Godot's polygon triangulator to punch missing triangular holes right through Britain!

Once all eleven self-crossings were untangled, the War Room got its signature **`ChartStyle` Admiralty chart overhaul**: warm cream-and-vellum paper fills by faction, slate blue-grey seas, crisp drafted ink coastlines, latitude/longitude grid lines, and subtle coastal hachuring. Suddenly the strategic layer looked like an actual 1938 Naval Staff plotting table rather than coloured plastic tiles.

![The strategic map after untangling the 11 self-crossing sector polygons and applying the paper-and-ink Admiralty chart style](img/2026-09-18_admiralty-chart.png)

![Connected multiplayer client view during the Milestone 2-4 network sync sweep](img/2026-09-18_multiplayer-client.png)

## 21 September 2026: A bot plays the campaign

Here is my favourite testing story of the whole project. Clicking through twenty turns of a grand-strategy campaign by hand takes ages, which means you subconsciously avoid testing weird edge cases on Turn 14. So today I wrote `tools/campaign_bot.gd`: a headless automated player that plays England through the exact same UI controller calls a human uses, asserting economy, calendar, fleet, and battle invariants after every single turn.

On its **very first three-second run**, `campaign_bot.gd` exposed three catastrophic bugs I hadn't noticed in days of manual clicking:

1. **Groundhog Year 1938**: my season calendar array had `8` hardcoded strings and wrapped with modulo `8` without incrementing the year counter properly, so on **Turn 9** the Second World War quietly time-travelled backwards to **Autumn 1938**!
2. **An `ENGAGE` soft-lock**: triggering certain border skirmishes during turn resolution left the End Turn state machine waiting forever on a modal prompt nobody could click.
3. **Pacifist AI shipyards**: rival powers were moving their starting fleets around menacingly while **never constructing a single new hull**, because their build-queue check exited early before spending treasury income!

Once the bot could play thirty straight turns clean, the strategic game exploded in depth in one afternoon: AI powers got real resource treasuries and neutral-country mobilization (stopping the Luftmarine from steamrolling undefended neighbours unopposed), **Marine landing parties** arrived to seize sectors after air-fleet victories, a **12-node Research Board** unlocked radar/propulsion/ordnance upgrades, the **Imperial Navy** screen gave you multi-slip shipyard queues, repairs, **aetherite upkeep**, and veteran crew ranks, `store_var`-backed **Campaign Save & Load** went live, and version one of the ship designer opened its doors as a 2D blueprint screen called the **Admiralty Drawing Office**.

![First slot-based blueprint version of the Admiralty Drawing Office on 21 September](img/2026-09-21_drawing-office.png)

![Brass fleet and army tokens manoeuvring across the Admiralty chart during automated campaign-bot testing](img/2026-09-21_chart-tokens.png)

## 22 September 2026: Farmland and water

Morning was pure comedy bug-fixing from longer campaign runs, and every single bug sounded like an intelligence scandal:

- **The undying enemy fleet**: fighting an `ENGAGE` battle over a multi-sector city region cleared combat without decrementing the defeated formation properly, creating immortal ghost fleets that contested the sky forever.
- **Treason at the slipway**: newly commissioned `HMS` warships rolling out of British shipyards briefly joined **enemy** formations parked in neighbouring contested zones because fleet-merge lookup checked sector proximity before checking faction alignment! (Nothing hurts quite like spending three turns building a battlecruiser and watching her immediately hoist German colours on launch day.)
- **The Great Gothenburg Ink Flood & the 30-plane cruiser**: a broken border loop north of Gothenburg flooded an entire Scandinavian sector solid black with border ink, one lone enemy cruiser somehow spawned **thirty carrier aircraft** in tactical combat due to an uninitialized wing multiplier, runaway France was conquering half of central Europe by Turn 8 before Britain fired a shot, Quickplay's `100`-point cap felt cramped (doubled to **`200` deployment points**), and sinking wrecks kept cheerfully firing their anti-aircraft batteries all the way into the dirt!

Once all six of those were squashed, I rewarded myself with a terrain art afternoon. My first procedural **Field** maps had used cellular FBM noise that wound up looking like green military camouflage trousers rather than European countryside. Replacing that noise with Voronoi hedgerow parcels painted a warm quilt of **ochre, straw, and sage** straight out of 1940s gouache landscape illustrations. Even funnier: the "lakes" on that map kept looking like dark concave craters, and after ten minutes of tweaking shaders I realized **they WERE dark concave craters**. I had literally just dug pits below elevation zero, painted the dirt floor blue, and let SSAO shadow the rim! Putting an actual flat reflective water plane across the basins turned craters into lakes instantly. Over on the **Highland** map, a weird rectangular tan slab in the middle of the arena turned out to be the central tactical ridge promised by every highland briefing, so instead of deleting it, I sculpted it into proper jagged crags that block low broadsides cleanly.

![Painterly patchwork farmland of ochre, straw, and sage with actual water planes replacing the blue-painted craters](img/2026-09-22_painterly-farmland.png)

![Reshaped jagged Highland crags dividing firing lanes across an alpine battle](img/2026-09-22_battle-highland.png)

![The painted airship battle loading screen in place between strategic map and tactical deployment](img/2026-09-22_loading-screen.png)

## 1–2 October 2026: The Sky-Dock

The 2D slot-based Drawing Office from 21 September worked, yet clicking dropdown slots on a flat blueprint felt like filling out tax forms when what you *actually* want is to bolt four triple 14-inch turrets onto a hull and see if the funnels choke! So across 1 and 2 October, ship construction went full 3D with **The Sky-Dock**!

In the Sky-Dock, your warship sits suspended in a 3D gantry crane (`Destroyer`, `Cruiser`, `Battlecruiser`, `Carrier`, and massive `Dreadnought` frames) and you place turrets, superfiring barbettes, Slim/Standard/Heavy Cowled funnels, conning towers, radar masts, pom-pom flak tubs, and broadside torpedo tubes **freely anywhere on the deck**:

- **Magnetic centreline snap and flank mirroring (`M`)**: hover near the keel and main batteries snap dead-centre; slide outboard with Mirror active and port/starboard casemates or torpedo mounts place in symmetric pairs automatically.
- **Real 360-degree raycast firing arcs (`A`)**: instead of fake stat penalties, the Sky-Dock sweeps rays around every gun barrel against the actual 3D superstructure, funnels, and barbettes you placed, computing exact obstructed dead zones and **carrying those exact firing-arc polygons straight into tactical battle**! Put a funnel right in front of X-turret and X-turret genuinely cannot shoot forward.
- **Boiler draught, weight trim, and three-zone armour**: packing big turbines without enough funnel draught chokes your smoke (`DRAUGHT 114%`), piling four triple 14-inch turrets onto the bow tips your fore/aft **TRIM** nose-heavy (hurting helm response), and armour sliders split tonnage independently across **Belt**, **Deck**, and **Turret** plate in millimetres.

To test a wild new pattern without risking a campaign fleet, I added a **Test Flight (`Sky Trials`)** button right in the top bar that launches your custom hull immediately into the sky against two stationary, non-firing target destroyers and a cruiser so you can feel her turn circle, trim, and obstructed gun arcs firsthand. All live building moved into the 3D Sky-Dock, while the 2D **Admiralty Drawing Office** stayed on as the crisp blueprint filing cabinet where you compare displacements, bills of parts, and yards costs across your fleet classes.

![The 3D Sky-Dock ship designer: free-placed superfiring triple 14-inch turrets, twin smoking funnels, Belt/Deck/Turret armour sliders in millimetres, and live Lift, Power, Crew, Trim, and Draught gauges](img/2026-12-15_sky-dock-designer.png)

![The Admiralty Drawing Office transformed into the blueprint filing room, listing freely placed deck parts and launching straight into the 3D Sky-Dock](img/2026-12-15_drawing-office.png)

## 11 October 2026: Giving the campaign a heart

By early October the campaign had sectors, shipyards, research, and custom dreadnoughts, yet turns could still feel like pushing abstract brass counters around a spreadsheet. On 11 October I designed and built the entire **campaign engagement layer** in one marathon day so every turn pulls you into tough human and political calls:

- **Home Front (`War Support`) and the War Cabinet**: a national `HOME FRONT` morale gauge sits top-left, driven by victories, lost sectors, and **three-chapter Grand Directives** issued by the War Cabinet (starting with *Secure the Home Skies* before pivoting to offensive operations) alongside optional timed Operational Directives that reward steel, aetherite, and public confidence.
- **Thirty branching Teleprinter Cables**: urgent buff-paper cables clatter onto your desk mid-war (like the French Admiralty pleading for a cruiser squadron or 150 steel as the Luftmarine masses beside Strasbourg), giving you three concrete choices with transparent tradeoffs, plus a two-turn timer that defaults to the cautious bureaucratic answer if you ignore Paris!
- **Thirteen regional province powers and two-mode Stronghold Capitals**: holding industrial, ministry, or dockyard provinces grants distinct strategic powers, while **London, Berlin, and Paris** cannot be auto-resolved away cheaply; taking or losing a capital triggers decisive multi-stage stronghold battles, and surviving hulls earn permanent named **Battle Honours**.
- **Historical Royal Navy Admirals, Wardroom Bonds, and a Roll of Honour**: formations are now led by alternate-history portraits of six real commanders (**Cunningham, Tovey, Somerville, Ramsay, Fraser, and Harwood**), each with his real temperament (*Bold*, *Dogged*, *Methodical*), historical bio notes, `132` authored reaction barks, level-up skills (*Quartermaster's Eye*, *Long Sight*), **Wardroom Bonds** that grow when two admirals fight side by side, and a permanent **Roll of Honour** recording the turn, squadron, battle tally, and final words of any admiral lost in action (`"Cdre. Henry Harwood, Commodore - lost with the Channel Squadron, turn 12. 4 battles, 3 won. 'Do give them my regards.'"`). Losing a flagship hurts ten times worse when Andrew Cunningham or Henry Harwood goes down with her.

![A Priority Turn 4 Teleprinter cable from the French Admiralty clattering in over the War Cabinet directive board](img/2026-12-15_war-cabinet-teleprinter.png)

![The Flag List: Vice-Admiral Andrew Cunningham's service record, skill promotion choice, Wardroom bonds, and Commodore Harwood remembered on the Roll of Honour](img/2026-12-15_admirals-flag-list.png)

## 19 November 2026: A front door

Confession: for three and a half months, booting *Skyfront: Dreadnought* dropped you straight onto Turn 1 of the plotting table without so much as a "Hello"! Today the game finally got a proper **front door**: a full painted **Title Screen** with `Continue`, `New Campaign` (letting you pick enemy commander difficulty across *Recruit*, *Regular*, or *Veteran*), `Load Campaign`, `Quick Battle`, `Options`, and `Quit`, paired with a collapsible seven-item **Standing Orders** checklist on the left edge of the War Room so a brand-new Sky Admiral isn't staring at 152 sectors wondering which brass knob to touch first.

The rest of 19 November went into **map legibility**, fixing every moment where an End Turn resolution used to make you squint and say *"wait, who moved where, and am I about to die?"*:

- **End Turn Dispatch Card**: every new season opens with a crisp Admiralty summary card breaking down treasury income (`+104 aetherite, +229 steel`), Home Front shifts, enemy captures, wider-war mobilizations, and unanswered cables or idle formations awaiting orders.
- **Staff Estimate auto-resolve preview**: before choosing between fighting a battle in 3D tactical mode or settling it on the chart, the engagement dossier now gives an honest Staff Estimate of likely outcome and hull losses if auto-resolved, while disabling auto-resolve outright on Stronghold Capitals.
- **Fog-clipped turn replays and Red Threat Rings**: enemy movement replays now clip strictly to sectors your radar and patrols can actually see (no cheating through fog of war!), and any friendly sector that a neighbouring enemy stack can reach and overwhelm flashes a **crimson threat ring and dashed reach arrow** (`2 EXPOSED`) so surprise Channel raids are your own fault rather than the UI's!

That locked in the roadmap ahead: keep tuning the campaign balance, finish building out the remaining custom 3D ship and environment assets solo, then layer in fleet **formations**, proper **music**, **supply lines**, and **playable Germany** next, with playable **USA, Russia, Japan, and France** waiting down the road as the long-term "some day" end goal!

![The new painted Title Screen finally giving the campaign and quickplay modes a proper front door](img/2026-11-19_title-screen.png)

![Season Dispatch summary card and urgent Teleprinter cable arriving together at the start of Spring 1939](img/2026-11-19_dispatch-card.png)

![Red threat rings, dashed cross-Channel reach arrows, and the 2 EXPOSED warning chip highlighting vulnerable British sectors](img/2026-11-19_threat-rings.png)

![The Staff Estimate battle dossier previewing auto-resolve odds before launching into 3D tactical combat](img/2026-11-19_staff-estimate.png)

## 21 November 2026: Windows you can move

Two days ago the game got a front door. Then I went inside and had a proper look round, and every screen had its own colours and its own style of panel. Worse, the panels sat in fixed places on top of the campaign map (the big chart of Europe where you move your fleets), so to read one you had to stop using the map.

So the whole game has one look now. The design is called **Iron Admiralty**, which means gunmetal plates, brass edges and dark wells where the numbers go. There are six palettes, one for each power, so a German screen can look German without me writing new code for it.

The bigger change is that nine of the campaign panels are real windows now. You can drag them, pin them, snap them to an edge or fold them up to just the title bar, and the map stays live behind them the whole time. You can have two papers open side by side. I'm a big Hearts of Iron and Total War fan, and HoI4 is the feeling I'm trying to match here, where the map never goes away and the paperwork floats over it.

A few other things came along with it:

- Tooltips are paper slips. Hold the pointer still for 0.8 seconds and the slip locks in place. Then you can point at the underlined words inside it and open another one, up to three deep. That idea is EU5's and I took it without shame.
- Resources sit in number drums across the top of the screen.
- Alert flags hang under the drums, and clicking one takes you to the job. Any kind of alert can be muted for good.

**The pitfall:** clicks. A click on a panel used to fall straight through it and give orders on the map underneath. Escape had its own version of this. It now closes the panel in front, one at a time, and only pauses the game once there's nothing left to close.

Also the research board opened right on top of the list on the right hand side, the very first time you opened it, at both of the window sizes I tested. I fixed that. But windows only look for a clear spot the first time they're opened, so I'm fairly sure I haven't seen the last of them sitting on each other.

![The campaign chart with the new panels, the resource drums along the top and a paper slip tooltip](img/2026-11-21_campaign-map-windows.png)

## 23 November 2026: The bridge, in one piece

Until now, if you selected a ship in a battle, the interface might call her Ship3. That's the engine's own internal name for her and it had been leaking onto the screen. Ships go by their real names now.

That was the small job. The big one was rebuilding the whole battle interface as a single riveted dock along the bottom of the screen: tactical plot, engagement, telemetry, bridge helm, torpedoes, abilities. The physical controls all stayed. There's still an engine telegraph, a range knob, a bearing lever and firing keys under their guards. I want this game worked with real levers, dials and switches and not flat buttons, but they still have to read clearly, and getting both is most of the work.

If you select several ships, each one gets a tab.

There's also a new window called the Gunnery Solution. It shows your chance to hit, how much the range and the crew are taking off it, how many guns bear on the target and what's in the way. The guns fire using the very same sums the window reads from, so the window can't fib to you.

While I was in there I deleted 52 old pieces of interface. Most of them were already hidden, and the game was still dutifully updating every one of them for nobody.

Two things went wrong. The first was simple: clicking an enemy ship to have a look at her used to change what you had selected and what your ships were doing. A click on an enemy only looks now.

The second one was sneakier. I have an automatic check that opens the Gunnery Solution on one ship after another and reads the figures back, and it kept failing three readings at random. Was the window wrong? No. The game was fine the whole time. The window works its sum out every 0.2 seconds. The check waited 20 frames and then looked. When the game runs with no screen attached, 20 frames go by faster than 0.2 seconds, so the check was reading the previous ship's figures and blaming the new ship for them.

The window now says when it has refreshed, and the check waits to be told.

![The new dock: tactical plot, range knob, ship telemetry, engine telegraph and the ability keys](img/2026-11-23_bridge-dock.png)

## 25 November 2026: Eleven things I broke on purpose

I broke the interface eleven times, deliberately, one break at a time. I have a set of automatic checks that look over the screens for me, and I wanted to know if they would really notice something going wrong. They caught all eleven.

That's good news, because a lot of the campaign screen moved around and I needed something watching it. Here's what's different:

- **The Staff Interception Estimate.** Before you attack, the staff tells you each side's weight (its fighting strength as one number) and what that weight is made of, the likely losses, and whether the garrison can be taken afterwards. It uses the same sums the game uses to settle the battle, so it isn't guessing.
- The departments are on F1 to F7.
- There's a folding Outliner down the right hand side, which is another thing borrowed from HoI4. It lists your directives, fleets, armies and the ships being built.
- A few buttons that did nothing are gone.
- The title screen sheets, the save slots, options, pause and the after action report all share one sheet design.
- The dispatch you get each turn is a teleprinter slip on paper. The log stamps every line OURS, ALLY or ENEMY, so colour isn't doing all the work.
- The two ship designer screens had been laid out for a window of exactly 1920 by 1080. They fill other sizes now.

And here's what I found broken along the way, none of which I'd planted:

- Land sectors didn't answer the pointer at all.
- Picking up a fleet dropped the sector you were reading.
- You could press the stance buttons (how a fleet behaves, like cruising or patrolling) and the order never reached the fleet.
- The hint text about fog ran out of the bottom of its plate.

The stance one bothers me most. A button that looks pressed and does nothing is worse than no button at all.

![The Staff Interception Estimate for an attack on Potsdam](img/2026-11-25_staff-estimate-window.png)

## 28 November 2026: Real ships

Until now a cruiser in this game was a camouflaged box with orange cylinders on it. The carrier was a plank with a box on top, and the planes were made of blocks.

So I built real ones, and the first set I built was wrong.

It had gas bags over the hulls to explain how they stay up. Japan got temple roofs and red lacquer. There was a golden prow. Russia had observatory domes. Any one of those might have been fine. All together it looked like a different, sillier game, and I threw the whole set out.

The rule I should have started with is that **this world refits real warships**. The lift comes from armoured tanks inside the hull and ballast tanks along the sides, so nothing has to balloon over the deck. That changes what each navy gets. Japan has a real grey pagoda mast now. Britain has sloops, Town class cruisers and Hood. Germany has the raked, single funnel look of Bismarck.

What's in: 42 hulls. That's seven types of ship (the gunboat and the heavy cruiser are new) for six navies, which are Britain, Germany, France, America, Japan and Russia. Only England is playable so far. There are also 24 planes, and each side has its own types.

I don't build these by hand. Scripts in Blender make them, and the first full set was 200 files in 49 seconds (there are more now). The nice part is that one change to a kind of gun reaches every ship that carries it.

Three things went wrong once they were in the game.

One empty value in the code that asks a ship which navy she belongs to made every ship in the world British. That is one way to win a war.

Then the ink. The game has a painted look with ink lines drawn over everything, and those lines were tuned for simple boxes. On the new ships they flooded all the small detail and the hulls came out almost solid black. A softer, tinted ink fixed it.

And adding all those small parts moved the centre of weight. Three of the stock ships started flying nose-down until I worked their trim out again.

![One ship from each of the six navies: Britain, Germany, France, America, Japan and Russia](img/2026-11-28_six-navies.png)

![Before and after: the plank carrier and block planes on top, the ships that replaced them underneath](img/2026-11-28_fleet-before-after.png)

![The 24 planes](img/2026-11-28_planes.png)

## 30 November 2026: A yard to build them in

Now that the ships look like ships, the place you build them looked a bit sad. The Sky-Dock (that's the ship designer, where you bolt turrets and funnels onto a hull) used to float your design in the air beside a text list of parts.

It stands in a modelled drydock now, with cranes, gantries and a workshop, and there's a harbour town round the outside. The parts are picture cards, and the picture is the real part in your own navy's style. Empty mounts are marked on the ship, the part under your pointer tells you its name, and there are four set camera views for when you've spun the thing round and lost track of which end is the bow.

The Drawing Office is the other half of this. It's where your designs are filed as blueprints, and the blueprint is now traced from the ship you actually built, in plan and in side view.

It didn't go in cleanly:

- The first traced blueprint had the plan mirrored, so port and starboard were swapped. It also had no side view at all.
- The new quay was so high that it covered the planks of the dock.
- The turrets and funnels went black, in the dock and nowhere else. The paint was being put on after the scripts that do the painting had already been stripped out, so there was nothing left to do the job.

I also have 40 test designs that go through the dock's sums automatically (lift, power, crew, that sort of thing), and they came back with 0 problems. That only tells me the sums are right. Whether the dock is nice to use is a different question and I'll have to spend a proper evening building ships to answer it. I'm not complaining about that.

![The Sky-Dock, with a dreadnought in the drydock and the part cards down the left](img/2026-11-30_sky-dock.png)

![The yard from further back, with the harbour town behind it](img/2026-11-30_yard-and-town.png)

![The Drawing Office, with the plan and side view traced from the ship](img/2026-11-30_drawing-office.png)

## 2 December 2026: Painting the battlefields

The battle maps were ugly. The water was a chalky grey with no waves. Clouds were white smudges sitting on hard blue discs. Storms were stacks of dark plates and the mountains looked like wet clay. Where the sea met the sky there was a white void.

The ships had their turn, so now it was the ground's. There's painted ground now with hedges, woods, cottages and churches on it. The water moves and has foam at the coast. The clouds look solid, and the land carries on to the horizon where the void used to be.

I was half expecting to pay for all that in speed. In my test, with two battles open at once, it held 75 to 115 frames a second, and I'll happily take that.

Three things that went wrong, in order of how silly they were:

- The first forests came up snow white. The paint never reached the leaves.
- The land beyond the edge of the map was there the whole time and you couldn't see it, because its triangles were facing down.
- The shader that draws the ground refused to compile at all. The cause was a single # character.

The fields and woods are still made by a generator, so no two maps come out the same. I like that and I'm keeping it. It does mean I can't promise every map looks as good as the two below, because I haven't seen every map and nobody ever will.

![The same farmland, before and after](img/2026-12-02_farmland-before-after.png)

![A carrier over the islands, with the new water](img/2026-12-02_carrier-over-the-islands.png)

## 4 December 2026: The engines were silent the whole time

Ship engines, plane engines and the wind have been completely silent in this game, probably for as long as they've existed.

The recordings were in the project. The code was asking for them to be played, and nothing reported an error. What was wrong was the loop. A looping sound has a start point and an end point, and these were set to run from 0 to 0. So the game was faithfully playing nothing, over and over, for every engine in every battle.

How did I not notice? I don't have a good answer. There were guns and explosions going off, and I suppose a battle with guns in it doesn't feel quiet. But a flying battleship with no engine noise is a strange thing to have missed.

All this turned up in the middle of what was meant to be the sound pass. There are about 70 new sounds:

- guns in three weights
- shell hits in three strengths
- wrecks, flak and thunder
- engines and wind (audible ones)
- a sound for each lever and switch on the bridge

The battle music follows the fight now too. There's a piece for getting ready, one for calm, one for battle and one for when you're losing, and then a victory or a defeat piece at the end. I should be plain that the music was made with Suno, which is an AI music tool. I didn't compose it.

A big fight can have 13 engines and up to 172 sounds going at once, which is a lot more than zero engines. A limiter keeps the total from crackling. The peak I measured was 0.93 of maximum, with no clipping.

That word "measured" is doing some work. The levels were checked by a script, and a script can tell me nothing is too loud but it can't tell me if it sounds good. It still needs a proper listen with real ears, mine to begin with. Also the boat horn, the barrage launch and the repair noise are still synthesized.

## 7 December 2026: London, Paris, Berlin

The old city map was bare brown ground with lattice towers standing on it. There wasn't a city. For a game where the three capitals are the biggest fights in the war, that was a bit thin.

London, Paris and Berlin are now laid out from real coordinates, at ten metres to one game unit. Each has its river, its main avenues, its parks and bridges, and about 11,000 street blocks. Between them there are 41 modelled landmarks. So you get the Thames and Tower Bridge, the Arc and Notre-Dame, the Brandenburg Gate and the Tiergarten.

The war has 51 other city sectors and I wasn't going to do that 51 more times. Five smaller plans cover them: a harbour, a steel town, an old cathedral city, a southern bay and some nordic isles. Those thin out into fields at the edges.

The tall lattice mooring masts are still there, and they're the cover you fight around. The Eiffel Tower reaches the height the fleets fly at and it's solid, so steer round it. Every city can be picked by name in Quick Battle if you just want to go and look.

**The pitfalls**, of which there were four:

- The first Paris swallowed its own islands. Notre-Dame needs somewhere to stand.
- One of the small cities has a castle on a hill, and the castle stood up through the height the fleets fly at. Ships went straight through it. The hill is shorter now.
- Berlin had bridges crossing dry land.
- I put in far too many masts at first. It was like flying through a comb.

On speed, the eight cities ran at 47 to 112 frames a second with two copies of the game going. That's a wide range, and 11,000 blocks is a lot of roofs to draw twice.

![London, with Tower Bridge on the Thames](img/2026-12-07_london-tower-bridge.png)

![Paris, looking down on the Arc and its avenues](img/2026-12-07_paris-arc.png)

![Berlin, with the Brandenburg Gate at the edge of the Tiergarten](img/2026-12-07_berlin-brandenburg-gate.png)

![All eight city plans from above: the three capitals and the five smaller ones](img/2026-12-07_city-plans.png)

## 9 December 2026: A notepad full of complaints

There was a button in this game that said FIGHT IN 3D SKY. I wrote that. It says ENGAGE THE ENEMY these days, because nobody in 1938 has ever said "3D sky".

That came out of playing the campaign with a notepad next to me and writing down everything that annoyed me. The biggest thing on the list was a rule.

Once a fleet had a course, you couldn't change your mind. On paper that sounds properly military. Orders are orders and ships are slow. In your hands it's just a game that won't let you fix a misclick, and I changed my mind about it.

So now a new destination replaces the old one. The course stays drawn on the chart so you can see where everybody is headed, and you can call it off by right-clicking the sector the fleet is in, or with a CANCEL COURSE button.

The rest of the list was smaller:

- The staff estimate shows both sides as drawings of the actual ships from the yard.
- WASD pans the map. (Not while you're typing in a box. Imagine naming a ship and watching Europe slide away.)
- A flashing FLEETS ENGAGED tab along the top steps you from fight to fight, with the estimate beside each one.
- Long part lists in the ship yard fold up by type.

**The pitfall:** Paris. There's a limit on how far the map can pan, and it was too tight, and Paris ended up stuck underneath the info plate where you couldn't get at it. A capital city you can't click on is not ideal in a game about taking capital cities. It took me two goes at widening the limit before it came free.

![A fleet with a course to London, and the CANCEL COURSE button in its panel](img/2026-12-09_locked-course.png)

## 11 December 2026: Redrawing Europe, again

For a while the Home Fleet was parked in Ulster.

Each sector on the chart is drawn from several pieces, and a fleet's counter goes on the biggest piece. The biggest piece was Ulster, so that's where the pride of the Royal Air Navy sat.

This came from redrawing the coasts and borders from Natural Earth data. The August chart already used it, only more roughly. The countries outside the campaign are on the chart now too, in grey. Each is named as another theatre of the war and takes no orders. One day they might open up. I'd love this to be a whole world war eventually, but that's a long way off.

The other half of the job was names. Before, the sea names printed over each other and over the towns, and nation names ran across the borders. There was also a blank red floor round the table. Every name now keeps clear of the other names, the capitals and the fleet counters.

Then there was a decision, and it wasn't free. The proper fix would be to redraw every sector round its real town. But the sectors are joined by movement links (which sector you can sail to from which), and redrawing them would have broken about 100 of those. So the old layout stayed and only the drawn edges wobble to follow the real coast.

What that cost: about 50 of the 152 towns still print just outside their own sector. I know about it and it's still like that.

I also wrote a small audit tool that measures the chart as it's drawn and paints the result in false colours. At first it was measuring the wrong thing, each sector's gameplay centre and not the drawn one. (A tool for finding mistakes, with a mistake in it.) Once that was sorted it finished on 0 holes and 0 stray anchors.

![The redrawn chart, with the names keeping clear of each other](img/2026-12-11_redrawn-europe.png)

![The audit tool's view of the chart in false colours. Magenta is where it's unhappy](img/2026-12-11_sector-audit.png)

## 13 December 2026: The flagship's cabin

I built a whole room and you can hardly see it.

The plotting table used to stand in a dark nowhere with a red floor. It now stands in the great cabin of your own flagship. There's wood panelling and riveted plate, brass windows with a painted sky and escort ships outside, her nameplate on the wall and a carpet in your navy's colour.

And when you're playing, the camera looks down at the table. So in normal play what you mostly see of all that is the edge of the carpet and the gramophone horn. I should have thought of that first. I do still like knowing it's there, and you can see it properly in the first picture below.

The gramophone at least did well out of it. It used to be tiny and sat at the edge of the table. It's far bigger now and has its own side table, the record turns while it plays, and you can change records.

Then the admirals. There are 18 painted portraits: the six real Royal Navy admirals, eleven invented commodores, and you, the Sky Admiral. The older portraits were stand-ins. These were made with an AI image generator, from written descriptions, all in one oil painting style so they look like they hang in the same corridor. I'd sooner say that here than have somebody work it out.

Commodores who get promoted during a campaign now have full names, picked from a list of 20. Eleven of them have a portrait and the other nine keep a drawn badge.

Last thing, and it's a small one that I'm really happy about. The interface sounds (the typewriter, the teleprinter, the bell and the hum of the room) had been synthesized by a script, and they got on my nerves. They come from recordings now. The other clicks are lower, shorter and quieter. It's a campaign screen you might look at for hours, so it shouldn't tick at you.

![The great cabin, with the plotting table in the middle](img/2026-12-13_flagship-cabin.png)

![The gramophone on its own side table, in the German version of the cabin](img/2026-12-13_gramophone.png)

![The 18 painted portraits](img/2026-12-13_admirals-painted.png)

## 16 December 2026: Supply lines, and a bot that lost Britain

Supply lines have been on the to-do list since summer and they're finally in. A division (a ground army, the thing that holds land once your fleets have won the sky over it) now needs a road back to a friendly city within three provinces, or a friendly fleet overhead. Without one it loses 10% of its strength a turn, or 15% if the enemy holds the sky. At 10 strength it surrenders. The enemy's divisions live by the same rules, so you can do it to them as well. Hold V and the roads show on the chart.

With that in, I wanted a long look at the whole campaign, and I let bots do the looking. One bot plays England with a plan, and it ran eight campaigns of up to 40 turns. Six more campaigns ran with nobody giving any orders, and ten 3D battles ran on autopilot.

A bot can't tell me if something is fun. It can count, though, and here's what it counted:

- England lost 136 sectors and was asked to defend 12 times. Everything else was decided behind the player's back during the enemy's turn.
- Marines (the landing parties a fleet carries) took 157 of the 183 sectors captured. So armies hardly mattered.
- Between 3,000 and 11,000 steel was left unspent at the end. A Dreadnought costs 800.
- The bot won all 198 attacks it made. In half its campaigns it was still stuck on Chapter 1 at turn 41, because Chapter 1 wanted eight quiet turns in a row.
- The first battle didn't come until turn 5 or 6.
- Flag Ship battles (where you sink the other side's leader) were over in under two minutes.

That's a rough read. You lose your country while you're not looking, you win every fight you pick and the story doesn't move, and you end up sitting on a mountain of steel with nothing to spend it on.

It found plain bugs too. Troops aboard a fleet couldn't land on ground that same fleet had just won. Fleets sailed straight into enemy ground when there was a clear way round. And a French ally's blockade was cutting England's own income, which is some ally.

What I got out of it was a list of 38 ideas. I went through every one of them and picked.

![Hold V and the supply roads show on the chart](img/2026-12-16_supply-roads.png)

## 18 December 2026: Defending your own sky

The staff estimate (the sheet that tells you how an attack should go before you commit to it) could say FAVOURABLE in green, right above a red line saying you couldn't take the ground. Both were true. You'd win in the air and then have nobody to hold the sector. It still read like the game arguing with itself.

It opens with one line for the whole answer now, like WE WIN THE SKY, NOT THE GROUND, and there's a button to fetch the nearest division that would change it.

Most of the rest is about the number from last time: England lost 136 sectors and the player was asked to defend 12 times.

**Enemy Sighted.** When the enemy attacks ground where you have a fleet overhead, or one move away, the turn stops and asks you what to do. You can fight it yourself, let the staff settle it, or fall back and save the ships. You can send fleets in from next door too. This came up 23 times in three bot campaigns, against 12 in eight before.

**Cities need a division.** Marines can still take the outlying sectors, but a city needs an army. The enemy has to follow the same rule, so its fleets go and collect troops first.

**Shelling.** A fleet that holds the sky can shell the garrison below. That's 15% a turn and more with heavy ships, though never below a third. The enemy gets those turns to come and stop you.

**Digging in.** Captured ground digs in over four turns, or two if a division is there. You can also spend steel on flak, trenches and supply depots. In the bot campaigns, conquests lost straight back went from 104 to 54, and the steel mountain fell to about 1,000.

Intelligence now reports what an enemy fleet is preparing to attack. In testing it was right 51 times out of 59. The other eight are the fun part.

Marines still take most sectors, though. They took 160 of 193 in the later run, because most sectors aren't cities. All 13 cities did fall to divisions, so the rule works where it applies. Is that enough to make armies feel important? I don't know yet, and a bot can't tell me.

![The estimate for Hamburg: we win the sky, not the ground](img/2026-12-18_hamburg-needs-a-division.png)

![Dover's sector file, with field flak, a trench line and a supply depot to buy](img/2026-12-18_field-defences.png)

## 20 December 2026: Cunningham would like a word

The war now opens with the German cruiser Köln sitting in the North Sea and Admiral Cunningham pointing at her. Your first battle comes by turn 2. It used to be turn 5 or 6, which is a long time to push counters about before anything shoots.

Chapter 1 used to want eight quiet turns in a row. Now it fills up. A quiet turn is worth 1 of the 8, beating an enemy fleet in home waters is worth 2, and nothing you've counted is ever taken away. No bot campaign gets stuck there any more. It was 4 of 8.

Two things to keep a turn moving. SPACE walks you through everything that's waiting for you, and a second press ends the turn. And if you hold END TURN down on a quiet stretch, the turns run on until something happens.

There's also BRING TROOPS. You pick a target and the staff plans the fleet, the division, the port and the arrival turn as one order. That used to be about six orders. (In an early test the target was Hamburg, and the staff's first plan was to go to Berlin instead. Ambitious. No.)

Then the tutorial, which is Cunningham's. It's six short lessons in his voice, and he's bold and dry about it. A brass frame follows whichever control he means, and he waits until you've done the thing before he carries on. The last lesson is a small battle that changes nothing in the war. I wrote the lessons after all the rules above went in, so I wouldn't have to write them twice. The card for the battle lesson was hanging half off the screen the first time.

The best bug of the lot was this one. After the map loaded, the first click or key press did nothing. Escape did nothing. Thirteen of my checks failed at once, which usually means something large has fallen over.

It was a tooltip. One long help text on the END TURN button was opening a popup you could barely see, and the popup ate the first thing you pressed.

What I still need is somebody who has never played this going through the lessons with no help from me. I can't test a tutorial on myself.

![Lesson 1 of Cunningham's six, with the brass frame on London](img/2026-12-20_cunninghams-lessons.png)

![A landing plan for Bremen, waiting to be approved](img/2026-12-20_landing-plan.png)

## 21 December 2026: Battles with a second act

The after-battle report has a new line called the Turning Point. It names the one blow that decided the battle, and the ship that struck it keeps it in her record. In testing it once congratulated a ship for sinking her own flagship. Friendly fire is, technically, a decisive blow. It doesn't hand out that particular honour now.

That's the end of a battle. Most of this post is about the middle.

The battlefield now shows what's in the sector on the chart. If you bought flak there, the flak is on the ground, and so are the trenches, the depot, the factories and a division's camp with its tents. Ground guns shoot for whoever owns them. There are seasons too. Winter has snow, a low sun, more cloud and shorter gun range, and summer has clear skies and longer range.

Then the new part. When a Flag Ship falls (she's the one leader ship each side has) the battle turns into a **chase**. The losers run for a line of light at the edge of the map and the winners have 100 seconds to stop them. The report counts who got away. This is in Quick Battle only for now.

Some smaller things:

- One last run. When only your bombers are left, you get 20 seconds to decide whether to bring them home or go once more at the factories.
- Two small side goals in every campaign battle.
- Boarding. Once a battle you can try to board an enemy whose crew has broken, and it works one time in five. If it does, she's towed home, refitted and flies in your colours with her own lines.
- Salvage, after about one win in four.

Boarding and salvage are rare on purpose. I don't want anybody drowning in free ships.

What went wrong: in the snow, the trees stayed cheerfully green. A camp got pitched inside somebody's house in a city. And enemy carriers ignored the chase completely and stayed for the scenery.

All that extra clutter on the ground could have slowed the game down. It didn't. A full field ran at no lower a frame rate than a bare one, over farmland and over Berlin.

![The same field in summer, autumn and winter, with a division's camp on it](img/2026-12-21_same-field-three-seasons.png)

![The chase: the enemy Flag Ship is down and her fleet is running for the line of light](img/2026-12-21_the-chase.png)

## 23 December 2026: A man called von Rehden

From turn 5 a German fleet belongs to Vizeadmiral Konrad von Rehden, and he hunts yours.

He remembers what beat him. If it was planes, he refits against planes, and the same goes for big guns and for light ships. Beat him four times and he's done. In eight bot campaigns he was finished off in six, and he won battles of his own in three.

His picture is a drawn "surveillance photograph" for now. I'm open to giving him a proper portrait later.

He's the enemy getting a face. The rest of this is your own side getting one.

Your admirals ask you for things now. Agree and the bond with that admiral grows, refuse and it costs you. Sometimes they're right, which is the annoying part. There are six requests so far.

You also get letters home, written by sailors aboard ships you know, about what that ship has been through. The one in the picture is from a stoker on Hood with a hole by his hammock.

Divisions come in three kinds now:

- **Infantry** holds ground.
- **Armour** hits 35% harder and holds 30% worse, and it may drive on after a win.
- **Airborne** drops from the fleet and can fight for two turns without a road.

That last one leans on the supply rules from a week ago. So does this: starving out an enemy division is now an event, with prisoners, and a cable arrives asking what you'd like done with them.

Two things that were wrong. A division at sea was being offered marching orders, which would have been a short march. And when the staff settled a battle on the chart, a battlecruiser used to weigh the same as a cruiser. The bigger ships count for more now, as they should have all along.

![Von Rehden taken, with his surveillance photograph](img/2026-12-23_von-rehden-taken.png)

![A letter home from a stoker aboard HMS Hood](img/2026-12-23_letter-home.png)

## 24 December 2026: A different war each time

In the first version of this, every neutral country joined England by about turn 17. It didn't matter what you did.

The idea is that Norway, Sweden and Spain lean somewhere between Germany and you, and you move them with convoys and cables. So why did they all end up on my side? One rule. Every time Germany invaded any small country, all three neutrals got nervous and shifted toward England. And Germany invades a lot of small countries. You could ignore all three of them for the whole war and they'd still come round out of fright.

I took the rule out. In 16 bot campaigns after that, the countries the bot courted joined one at a time and the ones it ignored mostly stayed out. And Sweden once went over to Germany.

That's one of three things meant to make a second campaign different from the first.

The second is in Chapter 2, which now has two roads to Berlin. You go through France with allies, or north over the Baltic alone.

The third is research. Each branch ends in two doctrines. Take one and the other shuts for good, so the board asks you twice. The board was also a mess to look at, and it's now a tree on one sheet with a line from each upgrade to what it opens and no scrolling. Worse than the mess, research bonuses had been shown on screen and never paid. All that careful choosing, for nothing.

Then there's the newspaper. The first version was a popup with news in it. My note on it said "make it look like a newspaper", and that was fair. It's now **The Daily Signal**, folded newsprint lying on the desk with a masthead, a halftone photograph, columns, side stories from your own campaign and small ads. The photograph is made live from the ship's own 3D model. The map picture picks out the country in the story. (One sneaked into the last post's picture, if you were wondering what that was.)

And Oslo. Oslo was standing at the North Cape, at the very top of Norway. Nobody had noticed, me included, and I redrew that chart about two weeks ago.

Next is people playing it by hand. After that, fleet formations, a playable Germany, and one day the grey countries round the edge of the map.

![The Daily Signal on the desk: GREAT VICTORY OVER BREMEN](img/2026-12-24_the-daily-signal.png)

![The research board as a tree, with two doctrines at the end of each branch](img/2026-12-24_research-tree.png)

![Chapter 2's two roads, with Norway, Sweden and Spain underneath](img/2026-12-24_two-roads.png)
