# Skyfront: Valkyrie: devlog

## 22 September 2026: Day one, in Godot

Okay, first of all, let me tell you how this whole thing started. *Skyfront: Valkyrie* is technically a sequel to my strategy game, *Skyfront: Dreadnought*, set later in that same alternate-history sky war, with the same nameless, genderless Sky Admiral now commanding a carrier squadron up close instead of pushing brass counters from London. After weeks of watching tiny aeroplanes buzz between huge aerial battleships on the *Dreadnought* battle map, one question wouldn't leave me alone: what would it feel like to actually *be* one of the pilots in an aether-powered flight harness, dogfighting through flak and landing boots-first on an enemy deck?

There was only one way to find out! Commit one was a barebones flight sandbox in Godot: a grey canyon of tall stone pillars, yellow hoop rings floating in the haze, and a yaw/pitch heading controller where I tuned bank responsiveness, afterburner boost, air brakes, and barrel-roll deflection until weaving between pillars felt snappy rather than floaty. Early on I briefly wondered if missions should run down fixed *Star Fox*-style on-rails corridors, and five minutes in this sandbox killed that idea stone dead: banking freely in a full 360-degree dogfight, bleeding speed into a tight turn, and tapping `Tab` to drop out of flight stance onto a flat grey runway plank with a yellow centreline had ten times more energy. Nothing shot back yet, yet skimming two metres over that strip immediately had juice.

Before going to bed, I did the unglamorous homework too: cross-checking the early *Valkyrie* world notes against *Dreadnought*'s 1938 timeline (how aetherite lift works, when the Wyrmkult breaks away from the regular Luftmarine, and why each Valkyrie pilot takes her callsign from the wartime aircraft used to build her harness) so the two games wouldn't immediately contradict each other on page one.

![First flight cruise in the Godot pillar-and-ring sandbox](img/2026-09-24_first-flight-cruise.jpg)

![Switching from flight stance onto the flat grey prototype runway strip](img/2026-09-22_first-flight-deck.jpg)

## 24 September 2026: Ann gets a body, and something to hit

Forty-eight hours later, our red-haired lead pilot **Ann** (whose harness is built from a Spitfire Mk.I) had a 3D body, a sword, a bolt-action rifle, and somebody to bully!

Getting her moving in two days took some shameless prototype surgery. She came out of Meshy across three model iterations (`v1` through `v3`) carrying seventeen raw animation clips at `30 fps`. Most auto-generated sword swings wind up way too slow and theatrical for an arcade brawler, so I sliced three snappy light-combo slashes out of the middle frames of the longer weapon clips, wired up a heavy launcher, and added a **mid-air landing dive cancel** so you don't have to gently parallel-park on an enemy carrier: you scream in at `200` knots, hit the dive key above the flight deck, and slam boots-first into a shockwave right in the middle of a crowd!

Look at those screenshots honestly: the enemy troops were floating black spheres, the carrier was a bare blue slab, and half the animation transitions popped by three frames. None of that mattered. The exact moment you banked out of a dogfight, dived onto the strip, and started juggling ten enemies across the deck in a Musou-style melee brawl, the core hook was 100% proven. Fly, land, hit things with a sword, leap off the bow back into open sky. Game on.

![Blasting floating black-blob targets in flight before diving onto the blue carrier slab](img/2026-09-24_shooting-the-blob-enemies.jpg)

![Touchdown from a mid-air landing dive onto the Godot prototype deck](img/2026-09-24_landing-dive-touchdown.jpg)

![Contact sheet from slicing Ann's 17 raw prototype animations into a snappy 30-fps deck combo](img/2026-09-24_moveset-contact-sheet.jpg)

![Ann's third Godot prototype mesh with her Spitfire wing harness, goggles, rifle, and sword](img/2026-09-24_godot-ann-v3.jpg)

## 6 October 2026: Starting again in Unity

Two weeks in, I made a call that looks slightly unhinged on paper: I threw away the Godot prototype and restarted the entire codebase in **Unity**.

Why? Pure solo-dev math. For a stylised anime character-action game with dozens of humanoid sword/idle animations, toon shaders, cloth physics, and complex paper-and-ink hub menus, Unity's ecosystem and humanoid animation retargeting pipeline could save me months of building low-level character tooling by hand. Moving engines two weeks in stings for a weekend; wishing you'd moved engines eight months in kills projects.

Of course, Day One of the Unity port welcomed me with a classic 3D horror show: raw glTF character exports from my prototype pipeline didn't match Unity's Humanoid avatar bone hierarchy out of the box, which meant my very first cast test spawned **Ann and rival ace Emilia fused inside the exact same spot on deck in a four-armed, four-booted double T-pose**! Writing an automated bone-mapping and clip-retargeting importer untangled their skeletons and got Ann sprinting, shooting, and slashing across a block-built stand-in enemy carrier before the day ended.

Even better, porting from scratch prompted the single best engineering decision in the whole repository: **`ValkyrieBuilder` ("Build Everything")**. Instead of dragging prefabs around Unity's Inspector by hand and praying `.unity` YAML files never corrupt, one Editor menu command regenerates **every scene, prefab, material, animator controller, and UI binding from C# code and raw art folders**. If something breaks, I fix the builder script, click *Build Everything*, and the whole game rebuilds clean in seconds. Trust me, that one button is about to earn its keep ten times over.

![First playable deck assault after restarting in Unity: block-built stand-in enemy carrier, KO counter, and cel-shaded outlines](img/2026-10-06_first-unity-deck-assault-standin-carrier.jpg)

![Early Unity intro camera framing Ann on deck once her sword grip and toon outline shader compiled cleanly](img/2026-10-07_intro-screen.jpg)

![Comedy bug from the glTF skeleton retargeting pass: Ann and Emilia spawned inside each other in a four-armed double T-pose](img/2026-10-10_ann-and-emilia-t-pose.jpg)

## 10–11 October 2026: Inside the ship, and a HUD

Landing on a flight deck is a great opening punch, yet if the motto of the game is *"sink their ship from the inside"*, you can't just loiter on the roof forever! By 10 October you could blast open the superstructure blast doors, drop down into the armoured corridors and engine bays of the enemy carrier, and brawl your way to her reactor core. On the 11th, combat got its slanted, halftone comic-print **HUD** (airspeed, altimeter, attitude horizon, hull/aether bars, and KO tally), while the Game Design Document leaped from `v0.6` to `v1.0`, locking in **Mossy** (built from a de Havilland Mosquito, fighting with twin daggers and bouncing bombs!), wingmate support calls, Operation Edelweiss in the Austrian Alps, and the flagship hub.

Getting inside that ship uncovered **four** bizarre Unity bugs in forty-eight hours:

1. **The `5.2 - 5.2` blinding white doorway**: an interior bulkhead header accidentally computed its height as `5.2f - 5.2f = 0.0f`. Feeding a zero-thickness mesh into normals and bloom post-processing produced `NaN` pixel values that made the entire corridor glow like the surface of the sun!
2. **Showcase-tilted Bf 109s**: the enemy fighter meshes parked on deck had been exported posed at a dramatic museum bank angle, meaning their landing gear floated half a metre in the air on one side and sank through the steel planks on the other until I baked a level deck transform.
3. **Radioactive toon skin**: standard HDR point lights inside the dim ship corridors multiplied straight past `1.0` on my stepped toon ramp, blowing Ann's face out to pure featureless white chalk until I clamped light intensity inside the cel shader.
4. **The Windows `CRLF` T-pose zombie army**: a helper script (`StripNestedMeshOverrides`) used a regular expression expecting Unix `\n` line endings; on Windows `\r\n` files it silently missed every match, leaving whole squads of enemy deck troopers sliding toward Ann in rigid T-poses! Fixing that one `\r?\n` regex taught twenty soldiers how to hold rifles again.

![Fighting down inside the enemy carrier's armoured interior corridors after fixing the zero-thickness NaN glow](img/2026-10-10_ship-interior-brawl.jpg)

![Overhead look at the block-built stand-in enemy carrier with parked fighters and twin propulsion pods](img/2026-10-10_standin-carrier-above.jpg)

![The slanted wartime comic-print HUD running on deck on 11 October](img/2026-10-11_deck-with-hud.jpg)

![Mossy's first 3D model, bringing twin daggers and Mosquito bouncing-bomb strikes to the roster](img/2026-10-11_mossy-model.jpg)

## 12–13 October 2026: A home base made of boxes

Between sorties, *Skyfront: Valkyrie* switches gears completely into a character-driven crew hub and team-management game *a la Dispatch* aboard your own flying aircraft carrier, **HMS *Valkyrie's Rest***. You are her commanding officer, and I wanted coming back from a brutal sortie to feel like stepping into a noisy, lived-in wardroom full of pilots who bicker, tease, remember who backed them up, and care whether everybody made it home.

Of course, before a ship can look lived-in, it starts out looking like **six shoeboxes floating forty metres apart in empty grey space**! Thanks to `ValkyrieBuilder`, I procedurally generated six diorama boxes (`War Room`, `Mess Hall`, `Armoury`, `Training`, `Bridge`, and `Office`) spaced `40 m` along a row so `Q` and `E` whipped the camera cleanly from room to room, and dropped `690` lines of branching support dialogue into them on the very first weekend.

Looking back at those recaptured box rooms makes me grin every time. My favourite detail is the **Office**: the procedural material lookup missed the circular floor rug and the desk globe, so Unity rendered both of them in screaming **unlit neon magenta**, making the Sky Admiral's dignified cabin look like a 1970s disco! Two hilarious UI bugs hit the same night: a disabled parent `CanvasGroup` left dialogue choice buttons permanently dimmed at `50%` alpha so you thought every reply was locked, and the triumphant brass mission-victory fanfare forgot to stop when loading back to the hub, blasting heroic horns straight over quiet bedtime tea in the Mess Hall.

![All six original hub rooms lined up forty metres apart as bare procedural diorama boxes](img/2026-10-13_recaptured-hub-rooms-as-boxes.jpg)

![The very first War Room box on 12 October with support-rank debug meters in the bottom corner](img/2026-10-12_first-war-room.jpg)

![The accidental disco Office: missing material assignments turned the Admiral's floor rug and desk globe screaming neon pink](img/2026-10-13_office-pink-rug.jpg)

![Branching conversation choices working inside the early box hub once the dimmed CanvasGroup bug was fixed](img/2026-10-13_dialogue-choices.jpg)

## 14 October 2026: Writing the world down

Zero flashy shaders landed on 14 October, because I spent the entire day auditing my own story documents with a red pen and wincing!

When you write fast across two connected *Skyfront* games AND hundreds of lines of pilot banter, little timeline fibs sneak in everywhere: how long the aether-harness programme had been active, which battles happened before the Sky Admiral took over *Valkyrie's Rest*, who knew whom before joining **Churchill's Angels**, and how many Valkyrie frames Britain and the Axis had actually fielded. Instead of papering over them, I opened a formal **contradiction register (`C-01` through `C-08`)** in the Lore and Character Bible and forced myself to rule on every single conflict one by one.

The best story turn in the back half of the game actually came straight out of fixing one of those contradictions! My early notes casually mentioned older Valkyrie prototypes without explaining where their pilots were during Act I. Rather than retconning the numbers down, I leaned right into the gap: **the Six absent early Valkyries** didn't retire peacefully, and they come roaring back together as an entire rival boss wave in Act IV. (Tiny spoiler, I know, yet turning a continuity plot hole into a boss fight is too satisfying not to share!) That clean bible also laid out the eighteen-folder **Wing** personnel archive that now lives on the Admiral's desk in the Office.

![The eighteen Wing personnel folders in the rebuilt Office, grown straight out of the 14 October lore bible and contradiction audit](img/2026-11-06_office-wing-files.png)

## 19–20 October 2026: Boarding, a better Ann, and the first private room

Huge two-day leap! First, Ann swapped her auto-rigged prototype mesh for **Ann V2**, hand-rigged in Blender so her shoulders, flight harness, and facial rig finally deformed cleanly. Well, *almost* cleanly on the first export: my first Blender weight-paint pass accidentally bound her **jaw bone to a strand of her front hair**, so every time Ann opened her mouth to shout a battle line, her fringe stretched down past her chin like taffy! Re-weighting the head bones fixed the cursed hair-jaw, and **Rei** (the A6M Zero ace) joined the Armoury too. Rei brought **80 dangling kimono-sleeve and tassel springs** that turned Unity's built-in Cloth solver into a knotted pretzel within three seconds of sword combat; replacing Unity Cloth with a custom lightweight bone-grid spring solver (and swapping her facial expressions via a crisp `440`-vertex face tile rather than whole-head blendshapes) kept all eighty tassels flowing at `60 fps`.

On the mission side, true multi-ship **boarding** arrived alongside the complete playable Act II boss operation, **Operation Storm Petrel**, hunting the heavy pocket battleship ***Admiral Scheer*** through rough skies and fighting down into her central armoured boiler room to scuttle her from within.

Back home aboard *Valkyrie's Rest*, pilots started getting **private 1-on-1 quarters** unlocked through trust! Ann got the **Observation Blister**, a glass-domed lookout bubble bolted to the carrier's flank (at this point literally a flat orange cylinder where poor Ann sat on a crate in near-pitch-black silhouette!), while captured rival ace **Emilia** got **The Cabin of the Chooser**, draped in black cloth, forty flickering candles, and fortune cards.

![Blender-rigged Ann V2 on deck (after un-binding her jaw bone from her hair!)](img/2026-10-19_deck-ann-v2.jpg)

![Fighting across the flak-swept flight deck during a carrier boarding assault](img/2026-10-19_boarding-the-enemy-carrier.jpg)

![Bringing down the pocket battleship Admiral Scheer from the inside at the climax of Operation Storm Petrel](img/2026-10-20_the-admiral-scheer-has-fallen.jpg)

![Rei in the early Armoury after taming her 80 sleeve and tassel springs with a custom bone-grid solver](img/2026-10-20_rei-in-the-armoury.jpg)

![Ann's very first private room (v1 of the Observation Blister) once interior light was added to the orange bubble](img/2026-10-20_anns-room-v1-with-ann.jpg)

![Emilia's private quarters aboard Valkyrie's Rest: black drapes and forty candles in The Cabin of the Chooser](img/2026-10-19_cabin-of-the-chooser.jpg)

## 22 October 2026: The sea gets waves

Sometimes one focused graphics commit transforms the entire mood of a game overnight. Up to 22 October, the "ocean" two thousand feet below every dogfight was a **completely flat blue quad** scrolling a tiled normal map. From high altitude it looked like blue linoleum flooring; dive down near a battleship's waterline and all sense of speed or scale evaporated.

Today I replaced that flat plane with a real **eight-octave Gerstner wave ocean** evaluated in lockstep on both the GPU vertex shader and C# CPU height queries, stacking wavelengths all the way from tight `0.5 m` wind chop up to rolling **`16 km` North Atlantic swells**, topped with `96` scrolling whitecap foam stamps and horizon haze blending.

Look at the difference below compared to the flat grey-blue floor in the earlier October shots! Suddenly diving off *Valkyrie's Rest* toward a smoking cruiser feels windy, cold, and genuinely high up, and having matching CPU wave heights meant floating wreckage and splash triggers actually knew where the water surface was at any `(x, z)` coordinate. (Little did I know that three days later, giving the ocean a physical surface was going to cause the funniest bug of the month.)

![Eight stacked Gerstner wave octaves and whitecap foam stamps replacing the old flat blue floor plane](img/2026-10-22_the-sea-gets-real-waves.jpg)

![Cruising at 329 metres above the new swelling sea on approach to the enemy flagship Bismarck](img/2026-10-22_flying-over-new-sea.jpg)

## 24 October 2026: The war map

Today the carrier's War Room grew the strategic **Dispatch and Operations Board**, directly inspired by the team-triage pleasure of *Dispatch*! You aren't just flying Ann into every single skirmish across Europe by yourself anymore: from the War Room chart, you steer *Valkyrie's Rest* toward main chapter operations while assembling two- and three-pilot squads out of your roster to handle timed side dispatches (Narvik bombing raids, Scapa Flow intercepts, Alpine supply drops).

To make picking the right squad feel personal rather than "always click your highest level numbers," every dispatch job and every pilot uses a **six-stat radar wheel** (`Combat`, `Speed`, `Stealth`, `Strike`, `Endurance`, and `Heart`), overlaid with live **Keen / Neutral / Reluctant** morale stamps and a personal quote showing how *that* pilot actually feels about the target! Ann might have `7 / 3` Combat for a raid while stamping `RELUCTANT -` if she doesn't trust that civilians near the works are clear.

Structuring the campaign into five Acts also put the war's big mid-game catastrophe right onto the War Room wall. Early chapters revolve around containing the localized **Somme Breach**; then at the climax of Chapter V, the **global Nether-Rift** tears open across Europe, and when you walk back into the War Room afterwards, the physical brass-and-ink map mounted on the bulkhead behind the table has visibly cracked open in crimson fissures to match!

![Assigning squads to European theatres on the 24 October Operations and Dispatch chart](img/2026-10-24_operations-dispatch.jpg)

![How the six-stat Dispatch radar wheel and pilot Keen/Reluctant morale stamps read in the rebuilt team-picker sheet](img/2026-11-04_dispatch-wheel.png)

![The War Room bulkhead map after the Chapter V Rift tears the European theatre open](img/2026-10-24_war-room-the-rift.jpg)

## 25 October 2026: The first full playtest

Today I did the thing every solo dev dreads and puts off: I deleted my dev test flags, started a brand-new save file from `Day 1`, and played straight through from the Prologue carrier approach across the *Bismarck* battle into Chapter I's Alpine stronghold, writing down every single flaw in `PLAYTEST_2026-10-25.md` without excusing anything.

Guess what happened twenty-five seconds into my own game? **I DIED.** Shot out of the sky on the opening carrier approach with `0 KOs`, while the red `ANN HAS FALLEN` banner printed itself directly on top of `SCORE 0`! Worse yet, when I returned to the flagship after losing, the campaign **docked me calendar days and dropped the war front**, so even after I replayed and won, my front meter sat stuck down at `35` instead of feeling victorious. Talk about punishing a new player for learning the buttons!

By the time I reached the Alps, my notebook had **twenty-nine issues** across fourteen bug clusters, including three all-time hall-of-famers:

- **Jesus Ann walking on the North Atlantic**: remember my proud Gerstner ocean from three days ago? Pressing `Tab` (`Land / Deck Stance`) while flying low over open water snapped Ann onto the ocean's collider in `STANCE: DECK BRAWLER`, letting her **sprint indefinitely across the middle of the sea** swinging her sword at seagulls! I replaced the solid ocean floor with a splash-bounce trigger that deals `20` hull damage, throws up spray, and kicks your harness straight back into flight.
- **Attack of the Clone Anns**: walking into the Mess Hall for a quiet meal spawned **TWO Anns sitting across the table from each other**, staring dead-eyed over the plates because both the ambient room-filler seat AND the active meal-partner slot picked pilot index `0` without checking duplicates!
- **Blind landings and untextured Alps**: newcomers couldn't tell when they were slow and low enough to touch down on an enemy carrier, and the Alpine valley stronghold loaded in stark untextured grey rock with overlapping victory/combo banners.

Eleven of the worst offenders got fixed before midnight: losing a story sortie now offers an immediate **free retry** without burning campaign days or front morale, enemy decks project a glowing **hold-`Y` landing ring** when you're in approach envelope, the defeat/victory typography stopped colliding, clone Ann got evicted from the Mess Hall, and Ann's ocean-walking career ended forever.

![Twenty-five seconds into my own fresh-save playtest: shot down with 0 KOs and ANN HAS FALLEN overlapping SCORE 0](img/2026-10-25_defeat-overlap.jpg)

![The opening playtest HUD on approach to the enemy fleet](img/2026-10-25_playtest-opening-hud.jpg)

![Bug #9 from the playtest report: pressing Land over open water let Ann stand and sprint across the North Atlantic](img/2026-10-25_standing-on-sea.jpg)

![Bug #19 in the Mess Hall: two separate Anns seated across the table from each other!](img/2026-10-25_mess-two-anns.jpg)

![Surviving round two: bringing down the enemy flagship Bismarck during the full prologue-to-Alps playtest](img/2026-10-25_the-bismarck-has-fallen.jpg)

## 26–27 October 2026: Menus and painted faces

Up to 25 October, launching the executable threw you straight into flak fire without a title screen or save slots! Across the 26th and 27th I built `MainMenu` and multi-slot save/load cards (`SAVE 1..3`) showing your current Day, Chapter, Squadron roster count, and Front status, plus **Dot's three-panel comic crash intro** where our hapless telegraphist tumbles out of a sparking valve cabinet when you first come aboard.

Even bigger for the VN half of the game: the crew finally got **painted 2D conversation portraits** with full seven-expression sheets (`neutral`, `happy`, `angry`, `sad`, `surprised`, `smug`, `blush`, plus `flirty` and `battle` callouts)! Of course, batch-generating transparent character portraits immediately threw me a hilarious image-processing curveball: half the raw portrait renders came back with **fake grey-and-white Photoshop transparency checkerboards baked into the actual RGB pixels** instead of real alpha channels! Standard flood-fill background keying failed whenever pale hair or white shirt collars touched the grey squares, so I wrote a local **texture-variance checkerboard stripper** that detected repeating `N x N` low-variance checker tiles up to the character outline and reconstructed clean alpha fringes automatically.

Oh, and look closely at the 26 October Med Bay capture below for a fun piece of cut-and-renamed history: for twenty-four hours the ship's no-nonsense medical officer was a dark-coated Welsh doctor named **Morwen** (`"Dr Pryce's ward. Nobody flies until she says so."`) before I redesigned and renamed her into **Dr Keane** on the 27th!

![Multi-slot campaign Save Screen giving the game a proper front door instead of booting straight into flak](img/2026-10-26_save-screen.jpg)

![Telegraphist Dot's seven-expression portrait sheet after stripping baked checkerboard backgrounds cleanly](img/2026-10-26_dot-expressions.jpg)

![A 24-hour historical fossil from 26 October: the Med Bay when the ship's doctor was still named Morwen before becoming Dr Keane](img/2026-10-26_med-bay-morwen.jpg)

## 28 October 2026: The biggest day

**FORTY commits in a single day.** Forty! Remember back on 6 October when I swore that building every scene and prefab from C# code (`ValkyrieBuilder`) instead of hand-placing objects in the Unity Editor was going to pay off? 28 October was payday.

First, I got tired of staring at those six bare shoebox rooms from two weeks ago. I mocked up paper-and-3D layout options (`A`, `B`, `C`) for every room aboard *Valkyrie's Rest*, picked the winners, and **rebuilt all seven ship rooms in one afternoon**: portholes looking out onto real sky, bulkhead ribs, red carpet replacing that accidental neon-pink disco rug in the Office, a gleaming scale model of the carrier on the Bridge table (where you can now repaint her livery and fit support workshops!), "in the room" character cards, and a proper **AM / PM / EVE day clock** with a double-press `END THE DAY` guard so an accidental `Y` tap never skips an evening conversation.

Second, HMS *Valkyrie's Rest* herself got her real exterior 3D warship model! The raw sculpted hull came in at a GPU-melting **1.78 million triangles**; decimating straight down to `150k` chewed up her flight-deck edges, so I ran a Laplacian-smoothed **`350k`-triangle** remesh with **8K-baked normal and albedo maps** so you can fight right across her riveted deck when enemy boarding parties flip the script and attack *your* carrier!

Third, combat exploded with team energy: **Dual Attacks** (`Mosquito Bite`, `Bombing Run`) complete with anime split-screen cut-ins when your Aether bar fills, wingmates flying `2.3 m` off your wingtip instead of `6 m` away in another postcode so they actually stay inside the camera frame, aether-rocket salvos threatening your carrier's hull bar, and **Wyrmkult Priests** on enemy decks who chant dark rituals to **raise fallen troopers back onto their feet** (which briefly resurrected zombies floating out over open water until I parented their revive anchors into the moving warship's local coordinate space!).

![Before the 28 October rebuild: the bare dark-brown War Room box](img/2026-10-28_war-room-before-redesign.jpg)

![After the 28 October rebuild: the Mess Hall with brass portholes, bulkhead ribs, steaming galley counter, and Maggie's Day 1 checklist](img/2026-10-28_mess-hall-redesign.jpg)

![The rebuilt Office (goodbye neon-pink missing-material rug, hello crimson carpet and 16-folder Wing roster) with the new AM/PM/EVE day clock](img/2026-10-28_office-redesign.jpg)

![The rebuilt Bridge showcasing a scale model of HMS Valkyrie's Rest where you pick ship liveries and support-call fittings](img/2026-10-28_bridge-redesign.jpg)

![The 350k-triangle, 8K-baked HMS Valkyrie's Rest carrier model flying in Unity](img/2026-10-28_valkyries-rest-model-in-unity.jpg)

![Incoming Aether-Rocket Salvo threatening HMS Valkyrie's Rest while Victoria calls out over the flight radio](img/2026-10-28_air-war-rocket-salvo.jpg)

![Triggering the Mosquito Bite dual attack with Ann and Mossy on deck](img/2026-10-28_dual-attack-mosquito-bite.jpg)

## 29 October 2026: Fafnir

Up to today, every boss in the game was either a massive steel warship or a rival Valkyrie ace. Today the Wyrmkult unleashed their first true biomechanical horror: **Fafnir**, a `22`-metre-long (`28.5`-metre wingspan!) stitched bone-and-iron mechanical dragon that went from concept sketch to rigged 3D boss fight in ONE day!

Animating a 28-metre dragon without hand-keying fifty clips meant building a procedural **`WyrmRig`** driven entirely by live sine-and-ik dials: wingbeat amplitude and phase lag down the wing fingers, sinuous spine undulation across tail segments, banking neck tracking, and **`87` bone-attached hit spheres** so your rifle rounds, air-to-air cannons, and sword combos connect accurately against his skull, ribs, claws, and armoured flank canisters rather than whiffing against one giant capsule collider in the middle of empty air!

Better yet, Fafnir doesn't just spawn in a sterile boss arena. His arrival caps an atmospheric story night: the carrier is grounded in a black rainstorm at `23:40` on **Ann's birthday night**, quiet wardroom cake gets interrupted by alarms screaming across the flight deck, and you scramble out into pouring rain and lightning to drive Fafnir off *Valkyrie's Rest*'s own planks before chasing him into the storm clouds! Seeing `FAFNIR IS DOWN` flash across the storm sky that night felt unreal.

![Side profile of the 22-metre bone-and-iron Fafnir mesh wired up to the procedural WyrmRig](img/2026-10-29_wyrm-model.jpg)

![Standing on the rain-lashed flight deck of Valkyrie's Rest at night as Fafnir sweeps a claw attack cone across the planks](img/2026-12-15_fafnir-fire-breath.png)

![Bringing Fafnir down in the storm sky at the climax of the 29 October boss fight](img/2026-10-29_fafnir-is-down.jpg)

## 30–31 October 2026: Tools, portraits and a calendar

Two super nerdy pipeline days that made every conversation in the game feel ten times more alive!

First, with the script ballooning toward thousands of lines across eighteen characters, editing C# string literals or raw JSON files whenever I wanted to punch up a joke was killing my writing flow. So I built a bidirectional **Google Docs Character & Mission Bible sync tool**: I can edit scenes in a formatted Google Doc from anywhere, and one command pulls changed lines straight into Unity or pushes new scene stubs up to the Doc. Funniest API quirk I hit all year: **Google Docs flatly refuses to let any API request delete the final trailing `\n` newline character of a document segment!** My first full-replace push crashed with an HTTP `400` until I learned to slice every replacement range one character shy of `endIndex - 1`.

Second, static JPEG portraits during long visual-novel scenes started feeling a bit stiff, so I split every character's painted portrait into **layered animated rigs across 147 poses**: separate torso, arms, head, hair back/front, half-blink and closed-eye frames, and talking mouth shapes! My first motion pass added gentle vertical breathing AND a slow horizontal sway, which looked fine on one character and immediately made two people talking across a dialogue box look like they were **seasick on a rolling trawler**! Killing the lateral sway and keeping subtle chest breathing, natural eye-blinks, and hair settle hit the sweet spot.

To wrap up October, I rebuilt the grey **Alpine stronghold** from the playtest notes with proper snow-dusted stonework, and gave the carrier a two-page wartime **Squadron Calendar** starting on `16 August 1943` (tracking chapter deadlines, away dispatches, and every pilot's birthday!) plus a conversation **Skip** button that fast-forwards cleanly and pauses automatically whenever a real player dialogue choice pops up.

![How the layered living-portrait rig splits Ann into independent breathing torso, arms, hair, blink states, and talking mouth tiles](img/2026-10-30_ann-portrait-layers.png)

![The rebuilt Austrian Alps stronghold replacing the bare grey rock from the 25 October playtest](img/2026-10-31_alps-stronghold-rebuilt.jpg)

![The Squadron Calendar opening on August 1943, tracking operation deadlines and crew birthdays](img/2026-10-31_calendar.jpg)

## 1 November 2026: Ann's lookout

Remember that flat neon-orange cylinder from 19 October where poor Ann sat on a wooden box in pitch-black silhouette and we generously called it **"The Observation Blister"**? Today Ann finally got the sanctuary she actually deserved!

I tore out the orange drum completely and built a proper **riveted steel carrier lookout blister** cantilevered out over the clouds: curved mullions bolted with brass rivets, a heavy dogged watertight hatch with a handwheel behind her, a red cushioned bench, a little side table holding her thermos, mug, and paperback novel, and dynamic time-of-day sky lighting that shifts outside the curved glass from pale pink **sunrise** through bright **midday** cloud decks to warm golden **sunset** depending on which slot of the day you visit her!

Look at the three-step progression below from the original orange silhouette box to the first midday steel pass to sunset. It went from the ugliest placeholder room on the ship to my single favourite place to hang out between sorties. The same afternoon I ran a side-by-side character model test (`Ann V2` on the left versus a higher-detail `Tripo P1` sculpt on the right) to judge whether sharper facial/jacket geometry kept her readable anime silhouette under our toon shader before committing to a full cast upgrade.

![How it started on 19 October: the flat orange Observation Blister box with Ann in total black silhouette](img/2026-10-19_observation-blister-orange.jpg)

![First pass on 1 November: riveted steel mullions, watertight hatch wheel, red bench, and thermos overlooking pink cloud decks](img/2026-11-01_lookout-first-pass.jpg)

![Finished lookout at sunset, with warm golden light pouring across the steel deck plates](img/2026-11-01_lookout-sunset.jpg)

![Side-by-side mesh test: current hand-rigged Ann V2 on the left next to the higher-detail Tripo P1 candidate on the right](img/2026-11-01_ann-v2-vs-tripo-p1-front.jpg)

## 3 November 2026: Rooms with furniture

Once Ann's lookout looked like part of a real 1943 warship, the rest of the carrier's rooms suddenly looked embarrassingly bare beside it! So on 3 November I built and placed **thirty-eight custom 3D furniture and shipboard props** (generated via Tripo Studio, cleaned up, and wired straight into `ValkyrieBuilder`) and gave every single main room AND every crew member's private quarters a distinct painted steel bulkhead palette.

The Mess Hall got proper galley stoves, locker banks, and serving trays; the Med Bay got hospital privacy curtains, rolling surgical trolleys, and medicine cabinets; the Armoury got glass-fronted rifle racks, flight lockers, and red workshop stools; Training got sparring ring lines, heavy punching bags, and brass stanchions; the Bridge got helm wheels, binnacles, and chart chests; and the Office got timber wainscoting, stuffed leather armchairs, filing cabinets, and a proper brass-ringed globe (R.I.P. neon-pink sphere, October 2026 - October 2026).

Funniest side effect of dropping thirty-eight real pieces of furniture into existing rooms: on the very first build, **half the crew spawned waist-deep inside filing cabinets, medical trolleys, and radio consoles** because their old standing marks had been picked back when the floors were empty! One quick mark-audit pass nudged everyone out of the furniture so Dr Keane stopped standing inside her own bedpan cart.

![All six main flagship rooms (Mess Hall, Med Bay, Armoury, Training, Bridge, and Office) furnished with the 38 new shipboard props and custom room palettes](img/2026-11-03_main-rooms-v3.png)

![Six of the crew's private 1-on-1 spaces after the v3 furniture and lighting pass](img/2026-11-03_crew-rooms-v3.png)

## 4–6 November 2026: Rebuilding the menus

**Sixty commits on 4 November ALONE**, followed by two more full days to finish the sweep. (I know, I have a problem.)

Why throw out working menus in November? Because the old October UI had grown organically out of temporary grey boxes and slanted strips, and whenever three panels opened at once (like picking a sortie wingmate while checking her file and reading a radio intercept), the screen turned into a loud soup of clashing fonts and dark rectangles. So I rebuilt the **entire hub and front-end UI from scratch in Unity UI Toolkit**, giving the whole game a cohesive **1943 Royal Air Navy ring-binder, vellum paper, brass eyelet, and cloth-tape dossier aesthetic**!

To keep myself disciplined across more than a dozen screens (Main Menu, War Room At-a-Glance, Operations Map, Sortie Deployment, Dispatch Wheel, Mess Hall meal picker, Office Wing folders, Armoury, Radio Calls, Letters, and Pause), I followed a strict four-step loop on every single screen: paint/HTML-prototype the target first, build the UI Toolkit UXML/USS, capture a live `1920 x 1080` frame in Unity, and compare them side by side. Doing that visual diff caught four gems I love:

- **The 2,000-pixel eyelash halo (`PortraitThumb`)**: scaling huge `2000 px` transparent character portraits straight down into tiny `96 px` roster cards produced ugly dark alpha-premultiply halos around eyelashes and hair tips until I wrote `PortraitThumb` to pre-downsample crisp mip-clean mugshots.
- **Tactile details everywhere**: `PaperScroll` gave long dossiers real paper grain and red index tabs; radio transmissions split cleanly with **Dot on the left** and the airborne pilot's live **oscilloscope waveform on the right**; hitting Pause triggers `PauseFreeze` plus a warm archival sepia `PauseLook` grade over the frozen battle.
- **Maggie's backwards chair**: capturing the high-res Office screen revealed that poor intelligence officer Maggie's desk chair had been rotated **180 degrees backwards** behind her desk the entire week, so she was technically sitting through the wooden backrest! Spun it `180°` and pretended nobody saw.

![The rebuilt UI Toolkit Main Menu](img/2026-11-06_main-menu.png)

![The new ring-binder Operations Map: cream vellum Europe chart, Chapter arrival banner, and priority Dispatch list](img/2026-11-06_operations-map.png)

![Sortie Deployment dossier in the new UI Toolkit paper-and-cloth-tape style](img/2026-11-04_sortie-deployment.png)

![The rebuilt Mess Hall screen combining the furnished v3 room with crisp paper action cards](img/2026-11-06_mess-hall.png)

## 9–10 November 2026: The wireless and the yard

With the clean paper-dossier UI in place, two brand-new shipboard systems moved into HMS *Valkyrie's Rest* across 9 and 10 November, turning Dot and Chief Bosun Angus from flavour NPCs into core parts of your daily command loop!

First is **Dot's Wireless** in the War Room (`COMMS / wireless`). Each morning, Dot pulls enemy fleet traffic, weather reports, and faint **distress calls** out of the static. Choosing how to answer and who to scramble on wireless intercepts isn't just flavour text: tracking down those emergency signals is now how you rescue and recruit two fan-favourite  pilots (or they might be if I had fans) into the wing, **Sasha** and **Dixie**!

Second is **Angus's Yard** off the Bosun's Locker (`THE YARD | repairs, work orders, salvage`). Earlier in October, if *Valkyrie's Rest* took rocket hits during a fleet battle, hull repairs just invisibly subtracted Aetherite between missions. Boring! Now battle damage comes home with you to Angus's clipboard: you spend salvaged **PARTS** to patch damaged carrier systems, commission shipboard **Work Orders** (from armoured belt plating and extra flak gun tubs up to a better galley, proper hot baths, a deck garden, or a pigeon loft!), and crack open **salvage crates** fished out of combat zones.

Angus is awesome, he's got that Armstrong vibe but smashed together with Braum and made him Scottish. He's a delight. 

Right next door, I rebuilt the **Armoury & Gear Locker** in UI Toolkit with staged `COMMIT` fitting (so you can preview stat changes before spending resources), a shared squadron **`GearPool`** of flight and kit modules (*Quiet Rotors*, *Cloud-Cutter Fairing*, *Admiral's Lucky Compass*, *Bottomless Thermos*), and **`13` named `OldWounds`** (*Cracked Ribs*, *Ringing Ears*, *Gun-Shy*, *Stiff Shoulder*, *Survivor's Guilt*) that pilots pick up when shot down instead of generic `-10%` debuffs, treated over in Dr Keane's Med Bay. Finally, the hub got its **first proper audio pass**: `39` custom SFX cues (boosted `2.6x` on UI paper/stamp clicks so buttons feel crisp) layered over subtle room ambience beds so the Bridge hums with wind and engines while the Mess Hall clinks with cutlery.

![Dot calling across a live wireless signal at the War Room table alongside the new COMMS wireless card](img/2026-11-06_radio-call-dot.png)

![Chief Bosun Angus at the Bosun's Locker in the Armoury, doorway to The Yard's ship repairs, work orders, and salvage crates](img/2026-11-06_armoury-bosuns-locker.png)

## 19–20 November 2026: Tidying up

Not every session can be a forty- or sixty-commit fireworks show (which mostly happens when I forget to commit for weeks); 19 and 20 November were about paying down all the funny shortcuts left behind during the October sprint!

Managing tech debt... one month at a time as I build it... one month at a time. 

Let's start with the funniest shortcut in the whole project: **how characters "sat" on benches**. Remember that 25 October playtest screenshot of the Mess Hall? For an entire month, nobody in the hub actually had a seated animation! Whenever a scene called for pilots to sit at a mess table or on a bed, my room builder literally **sank their standing 3D models halfway through the floorboards so their shins disappeared under the bench** and hoped the table hid their knees! Which it did. That is until the rooms all were updated. Today I integrated the Quaternius Universal Animation Library (`UAL`) alongside custom seated and sword poses, giving the cast **five distinct hub idle and true seated animations** so pilots shift their weight, cross their arms, and actually bend their knees on benches like human beings!

There's still quirks to work out there but 

While cleaning house, I knocked out three nasty release-hygiene traps before they could ever bite a demo player:

- **The European comma save-file bug**: `SaveSlots` was formatting floats without `CultureInfo.InvariantCulture`, meaning a Windows PC set to French or German locale wrote `1,5` instead of `1.5` and choked on reload! Fixed that, and decoupled player audio/display **Settings** from campaign slot wipes so starting a fresh save doesn't reset your volume sliders.
- **Evicting debug keys from release builds**: twenty-four `Experimental` editor test scripts got wrapped cleanly inside `#if UNITY_EDITOR`, and I deleted leftover `F9` / `F10` debug roster overlays. You only have so many keys on a key board to use as hotkeys...

![Testing proper seated animations on Ann in four views so we could finally stop sinking standing models' shins through the Mess Hall floor!](img/2026-11-01_ann-seated-poses.jpg)

![Sharing a hot meal in the Mess Hall with Victoria, Stella, and Rei actually seated at the table](img/2026-12-15_mess-hall-meal-stella.png)

## 19 December 2026: Hearing people over a gunfight

The pilots now shout, grunt and complain while they fight: about a third of light swings, most heavy ones, near misses, low health, a good streak. Wingmates chip in over the radio, and enemy Valkyries taunt you from under their own health bar. The clips are generated voices, cast one by one using ElevenLabs. A pretty good service but absolutely no replacement for real live VAs, some day I dream of being able to recruit actual VAs to give life to these characters. I'm not really happy with any of them but reading exposition dialogue during a mission is so hard...

**The problem:** you couldn't hear any of it anyway. On a busy deck the voices sat well underneath the guns and explosions. Turning the voices up only made everything loud.

**What fixed it:** the game now listens to its own mix. When a deck gets busy all the effects come down together, and they dip a little further whenever somebody speaks. In the test fight on the Bismarck, it used to hit maximum volume. Now none of them do, and nearly every line can be heard.

**The pitfall:** all of this runs at master volume, so my first version quietly fought the volume slider in the pause menu.

## 20 December 2026: Dodging out of anything

This one is all about not feeling stuck. You can now dash out of a swing once it has connected, pick your combo back up after the dodge, bounce off an enemy's head to get your double jump back, and chase somebody you just launched into the air.

The rule that keeps it fair: **you only get to cancel if you hit.** Swing at empty air and you have to live with it.

On the defensive side there's a **Guard Counter** (block, then answer with a heavy), a stance bar you can break, and floor sweeps you can jump over. An arrow at the edge of the screen warns you about an attack starting behind the camera, because being hit by something you couldn't possibly see is not difficulty.

**The pitfall:** a flying deck bobs. For a frame or two at a time the game believed Ann was airborne and swapped her ground combo for her air one. She now has to be off the deck for a quarter of a second before it counts.

## 21 December 2026: Four ways to fight

Until today every pilot fought with Ann's sword moves. That was fine with one pilot, and got sillier with each one I added.

Moves now live in data files, one per weapon type: **claymore, twin blades, spear and heavy**... Also shield but it's just claymore with a better block kinda... Each has its own light and heavy strings, launchers and finishers. Mossy is the first to benefit. She has twin daggers now, and after a hit she can flip backwards and leave a bomb where she was standing.

**Why data files?** I can tune a swing without touching code, and a new pilot only has to say what she is holding.  I also suck at animation and while I have an animation pack or two this is just so much better to work with and looks good for now.  I have a todo to go back and actually animate it when I am more competent. 

**The pitfall:** the joins. One swing has to end roughly where the next one starts, or the arm teleports. I measured the jump at every hand-off, and the worst were three quarters of a metre. Most are now under 35 cm. Two are still around half a metre, and I know exactly which two.

And this is one of those hard things in game dev that you don't really think about until you're in it... just how many elements and little things go into making the FEEL of a game, every piece changes so much. Even a half second in a swing, locking into an animation you cant pivot from, sounds it makes when the weapon swings, sound it makes when it hits, sounds the npcs make when they get hit... how much damage.... The list goes on.  

Rule one of game design... Always have a notebook handy. 

Rule two... keep playing your game. 

![The first combat bodies with weapons of their own](img/2026-12-21_combat-archetypes.jpg)

## 22 December 2026: A Bismarck of her own

Until now the Bismarck was wearing HMS Hood's model. Today she got her own, built from the real ship's measurements, with a large golden eagle on the bow because subtlety is for smaller ships in smaller navies.

The plates, rivets and deck planks aren't painted textures. The shader draws them from measurements in metres, so the deck is as sharp under your boots as it is from the air.

**HMS Valkyrie's Rest** and the enemy carrier **Kaiserin** followed. The Rest keeps her carved hull and gets a new deck, island and gun galleries, it's like the 5th time I've done a big overhaul of her and I really hope this one sticks, at least mostly... The Kaiserin is new from the keel up.

**The pitfall:** my first Bismarck deck looked perfect, and everybody fell straight through it. The surface was facing down. You could see it from both sides but only stand on it from underneath, fun right? It's the interesting little things and a neat little learning lesson lol. 

![The Bismarck's golden eagle prow](img/2026-12-22_bismarck-golden-eagle.jpg)

![Valkyrie's Rest and the Kaiserin](img/2026-12-22_new-carriers.jpg)

## 22 December 2026: Setting a valley on fire

The dragon mission used to borrow the Alps map. Fafnir now has a night of his own: a mountain village, half of it burning, with a ruined church in the middle where you finally bring him down.

The difficult part was light. Hundreds of fires should light the whole valley, and hundreds of real lights would melt your graphics card. So the valley has one painted map of where the fires are, and the ground, the houses, the trees and the dragon all read their glow from it.

This is something I had to learn and thankfully AI is pretty good at researching and explaining this crap when you get stuck.

**The pitfall:** the forest. Its first version was a 347 MB file. Packing each point of each tree into 20 bytes instead of 48 brought that down to 143 MB.

Fafnir himself moves more like an animal now, and he has lost the purple glow that made him look less scary. Also the movements are so coooool.  This is one of those moments where I played this mission and looked up at the moon, strategically placed behind the cathedral, and The Rest flew in front casting a shadow over this dragon who now has a proper walking animation...AND THE FIRE.  Man it was cool seeing my vision and work all come together like that... Especially when you see what V1 of the town and church looked like. 

I got some packs in a Humble Bundle for Unity and they have been extrememely helpful to adding more than just basic squares to my building block repertoire. I'd recommend keeping an eye out on those if you're a newbie starting out or just one guy who doesn't have the skills to sculpt everything by hand yet.

![The burning valley](img/2026-12-22_burning-valley.jpg)

![Fafnir, before and after](img/2026-12-22_fafnir-before-after.jpg)

## 22 December 2026: Three castles, one Heinkel, and explosions made of ink

*Operation Edelweiss* had three identical box forts. It now has three castles you can tell apart: **Adlerhorst** with its cable car, **Eisentor** the ironworks, and **Wolfsklaue** with its claws. The courtyards kept their size, so the fights in them play as before.

Explosions changed too. A normal game explosion fades out by going see-through. These get eaten away in holes, like ink flaking off a page, and it makes a surprising difference to how drawn they look. Attack warnings are easier to read as well: yellow and dotted means deflect it, red with arrows means get out.

The enemy's stand-in bomber is now a proper **He 111**, glazed nose and all.  This was an interesting test with a different workflow, leaning on Claude to throw together a mesh and have me clean it up. It seemed fine, for something like this it's much better than trying to fight Tripo or getting frustrated with you're 5th try at making Blender give you the wing shape you want and forgetting too late that you didn't actually mirror that one edit, you've moved too far on from it and only when you look at it later you find out the base model is quite skewed from one perspective... hypothetically speaking... 

**The pitfall:** the sword slash kept vanishing. One point in it was working out a fractional power of a tiny negative number, which isn't a number at all, and one bad point hides the whole mesh.

![The Alps, before and after](img/2026-12-22_alps-before-after.jpg)

![Drawn explosions, before and after](img/2026-12-22_drawn-effects.jpg)

![The He 111](img/2026-12-22_he111-bomber.jpg)

## 23 December 2026: Playing my game, with a notepad
<!-- address: 2026-12-23-playing-my-own-game-with-a-notepad -->

A practice I don't think I talked about but is very important to say is actually playing your game. It's so helpful to check in on things, see if anything unintentional shifted, try to find ne bugs and make sure you bring a notepad! I sat down and played this session after adding a lot of features and testing them one at a time so this was my first through test in a while. SoI started the game and wrote down everything that annoyed me. It was a long list. Today's share of it:

- **The menus stopped listening after a mission.** Mouse and pad both dead, though you could still walk between rooms. Unity's menus listen to whichever input system woke up last, and the mission's one input system had a stranglehold on it stopping the menu from working.
- **Feet slid across the deck.** Running was 14 metres a second, which did not match the actual running along the deck. It's 9.5 now, and a planted foot stays put until it lifts. The full sprint still slides, so her jets light up instead.
- **Attacks dragged you forward.** This was intentional design decision in the begging but after playing it a bit recently...it's just not feeling right. So now it's swing on the spot and you stay on the spot. Dash first yourself if you want the lunge.
- **Shields were worn like handbags.** They're held in front now, and they stop bullets far better than a bare blade does...makes sense right?
- **Soldiers fell overboard and lived.** They don't any more...now they drown. Good.

Rei's bow can be drawn and held, and her big shot sends a raven down the whole length of the deck.

![Rei's raven, her bow, Cerby's shield, and Tanya with an ammunition counter at last](img/2026-12-23_deck-feel.jpg)

## 23 December 2026: Jetpacks!
<!-- address: 2026-12-23-jetpacks-without-propellers -->

Thirteen pilots can fly missions now, and eleven of them wear a jetpack (so far) made from my own drawings, each based on her plane but without propellers... just doesn't make logistical sense (says the guy making a game where these women sign up to be special plane hybrid super soldiers...). 

The exhaust, the vapour trails and the wing guns all come from the right places on each pack, and Rei's wings fold when she lands. Ann keeps her old harness because I got it right the first time.

Twelve melee weapons got painted as well. They'd been flat colours, which looked odd next to a fully painted character.

**The pitfall:** the pack models and the weapon paint both came through an AI model tool Tripo, which I've had mixed success with through my game dev process here. One cavalry sabre came back with its entire blade painted red. I had to find the steel again from the unpainted version and turn only that part back to grey...just to name a couple issues I ran into.

![The jetpacks](img/2026-12-23_jetpacks.jpg)

![The painted weapons](img/2026-12-23_painted-weapons.jpg)

## 23 December 2026: Fair warning

Boss fights had a problem I'd stopped noticing: enemy Valkyries just hit you. There was a wind-up, but nothing told you *now*.

Every swing has three beats now: she draws back, she hangs there, she snaps. A star flashes on the point of her weapon a little over a quarter of a second before the blow lands. The testing bot counted 26 swings over two test fights and every one of them was warned.

**The pitfall:** while testing the flash I found that enemy Valkyries had been turning solid white whenever they glowed or got hit. It was an old bug I just kept putting off.

There's also a new look in the pause menu for anyone who doesn't love heavy ink lines: **ANIME**, with softer shading and no outlines.

![The warning star on a rival's weapon](img/2026-12-23_rival-warning.jpg)

![Painted Cel, Anime and Crisp Cel](img/2026-12-23_graphics-styles.jpg)

## 23 December 2026: Tidying up a dragon

Fafnir's hide has German crosses painted on its armour plates, and up close they turned into kind of a mess: doubled, skewed, some torn in half by the edge of a plate.  The issue came from the original texture and model having some structural issues so I tried to use Tripo to help me solve them since I just couldn't figure it out. Mixed success... so I just marked these as "todo:" and well.. Today is do.

There were nine and in the end it was really as simple as each one got lifted off, the plate underneath filled in with its own grey, and a single clean cross laid back on top with the scratches and rust still over it.  I was really making a chicken out of a feather on that one. 

He also used to die with his head through the floor. His neck now turns until his jaw is resting on the ground, and the victory screen waits until everybody has finished talking.

You get to enjoy watching the light in his eyes going out, and sit with the moment of victory over killing this "volunteer". 

![Fafnir's crosses and his resting head, before and after](img/2026-12-23_fafnir-crosses.jpg)

## 23 December 2026: The bunker in the mountain

A new mission, and the biggest one so far. Break a blockade, silence two gun towers, land in front of a cathedral that somebody has built into a mountain, and keep the guards off Angus while he opens the door. Angus has an enormous claymore on his back. He's a Scotsman and you never know when you might need it going into battle. 

Behind the door it starts as an ordinary bunker. Or is it?

You choose who flies and who is on her wing, and the rest of the squadron stays outside, telling you over the radio how badly it's going through this ill advised assault.

**The pitfall:** in the first version the enemy kept bombing our carrier while you were stuck on the ground protecting Angus. In a test where nobody went back up to help, she sank in about half a minute. Two places to be at once isn't tension, it's just unfair. The raids now stop when the fight at the door begins.

![The bunker mission, from the mountain to the bottom of it](img/2026-12-23_bunker-mission.jpg)

## 25 December 2026: Merry Christmas!

Merry Christmas, everybody!

No patch notes today. Just Ann, who feeling festive.

Thank you for reading along while I build these games. Have a lovely day, eat too much, and relax.

![Ann, very excited about Christmas](img/2026-12-25_ann-christmas.jpg)
