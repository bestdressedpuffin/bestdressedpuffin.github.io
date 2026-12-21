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
