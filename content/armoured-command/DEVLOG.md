# Armoured Command: devlog

## 5 October 2026: An empty Unity project, set up properly

Okay, Day One had zero tanks in it. Not even a grey box pretending to be a tank. I spent the entire session setting up a blank Unity 6 project (`6000.6.3f1` on the Universal Render Pipeline) so I wouldn't hate past-me two weeks later.

Here's why: I work on Windows in the Unity Editor, while half my scripts and AI coding sessions run inside a Linux WSL2 shell against the exact same folder. If you don't lock down line endings before your first real commit, Windows writes `CRLF`, Linux rewrites `LF`, Unity re-serializes a `.unity` scene, and suddenly every `git diff` looks like a crime scene. So before a single C# gameplay file went in, `.gitattributes` forced every text asset (`.cs`, `.unity`, `.prefab`, `.asset`) onto `LF` and routed 3D meshes, textures, and audio straight into Git LFS. I also wired up `com.unity.pipeline`, which opens a local socket inside the live Windows Editor so command-line tools can trigger compiles and test runs without trying to boot a second copy of Unity against the same locked `Library` folder.

The funniest fix on Day One was splitting my own instruction file in half. Originally I put all the Windows rules AND all the WSL path-translation warnings (`/mnt/d/...` versus `D:\...`) into one big `CLAUDE.md`. That immediately backfired: native Windows sessions read the WSL warnings and started trying to run `wslpath` on perfectly good Windows paths! Splitting the file into a lean core `CLAUDE.md` and a separate `docs/CLAUDE-wsl.md` cured the split-personality issue on the spot. Still no tanks, mind you, just a clean garage to park them in. (Exciting, I know.)

![How the Windows Unity Editor and the WSL2 Linux shell share the repository without fighting over line endings](img/2026-10-05_windows-wsl-pipeline.png)

## 12 October 2026: A place for the design

This week was supposed to be "pick a place to keep the Game Design Document and set up a task board," and it somehow turned into a home-networking thriller where I nearly locked myself out of my own house VPN.

Let's start with the task board. I wrote a little helper script (`board.sh`) to read and move issues on GitHub Projects from the terminal. Right away I hit a weird trap: when you query the Project board's own item list through the API, newly moved cards can lag up to ten minutes behind reality. Ten minutes doesn't sound terrible until a script checks the board, sees a finished task still sitting in Todo, and tries to start it all over again! Switching `board.sh` from the board-level list endpoint to querying each issue's own `projectItems` connection directly cut that ten-minute lag down to zero.

Picking a wiki for the design docs was even wilder. I tried the built-in GitHub Wiki first, hated that it had no live browser co-editing, and went shopping for a self-hosted doc server. One blog post swore up and down that Docmost included a free REST API, so I pulled up Docmost's actual source code to check, and nope: the API was gated behind the paid Enterprise tier. Glad I looked before installing it! I settled on Outline `1.10.1` instead, got ready to spin up Docker on my Raspberry Pi, and paused for thirty seconds to check what else was running on that Pi. Thank goodness I did. That Raspberry Pi is my home WireGuard VPN server, and Docker rewrites `iptables` `FORWARD` chains on startup, which would have severed remote VPN access on the spot.

So the Pi stayed untouched, Outline moved onto its own isolated Ubuntu VM with Postgres, Redis, and Dex OIDC, and then I hit one last snag: ports `80` and `443` were already taken on my home router, and my free No-IP hostname couldn't run DNS-01 TLS challenges. Moving the domain to DuckDNS let Caddy grab proper HTTPS certificates without opening port `80`, serving the whole wiki cleanly on `:8443`. By evening the old placeholder PRD stub was gone, the real GDD was live (smashing *World of Tanks*, *BattleTech*, and *Company of Heroes* together), and the repo had its very first automated EditMode test: one tiny check asserting Unity `6000.6.3f1` opens and runs tests cleanly.

![The near-miss on the Raspberry Pi VPN server and the isolated Ubuntu VM setup that replaced it](img/2026-10-12_outline-vpn-setup.png)

![A later November mockup for the mission briefing screen, built around the three-flag sector plan written into the GDD that week](img/2026-11-19_mission-briefing-mockup.png)

## 13 October 2026: The tanks arrive

THIS is the day the project actually became a game! Before starting *Armoured Command*, I had built a scrappy prototype in an older repository (`RTS-Tank-Twinstick`), and today I brought all 6,236 files of it across in two stages.

Stage one brought the core vehicle feel: driving a tank on a twin-stick gamepad while commanding a small troop of friendly AI tanks. Stage two synced the rest of that prototype's final work: the overhead RTS commander camera, an HQ building, unit veterancy, howitzers, supply sectors, rifle squads, directional hull armour (front, side, and rear plates), Victory Points, and the third-party low-poly asset packs. Bringing two Unity histories together immediately caused two classic Unity collisions. First, both projects had a scene named `SampleScene.unity` with colliding expectations, so the incoming tank playground got renamed to `TankOriginalSample` (and later `TankProto`) with clean GUIDs. Second, remember my neat Day One rule marking `*.asset` files as `LF` text? Turns out Unity saves terrain heightmaps as `*Terrain.asset` in raw binary! Treating binary terrain bytes as text mangled the desert hills until I added an explicit `*Terrain.asset` binary LFS override above the text rule.

Architecturally, the smartest thing that came across from the prototype was a strict "body versus brain" split. Every tank has a dumb physical body (`TankController` and `CommandableUnit`) that knows how to turn tracks, traverse a turret, and fire a shell, while separate brains (`PlayerTankController`, `TankAI`, or overhead orders from the commander map) feed that body instructions. That meant flipping from third-person driving to the RTS map wasn't swapping out units, it was just changing who was holding the steering wheel.

That same evening I recorded an eighteen-minute play session of *Company of Heroes 2* and pulled thirty-seven reference frames out of it to study why its HUD reads so effortlessly under fire: minimap anchored bottom-left, unit cards lined up where your peripheral vision already drops, victory ticker dead-centre up top, and orders clustered bottom-right. I also added `tools/check-repo.py`, a static Python check that audits `.meta` files, duplicate GUIDs, and scene serialization on a cheap Ubuntu GitHub runner in about one second, with no Unity licence required.

![A later Company-of-Heroes-inspired commander layout study built from the October HUD notes: minimap bottom-left, platoon cards beside it, resources and 3x3 order grid bottom-right](img/2026-10-13_coh-layout-study.jpg)

![Driving control layout from the November UI pass, pairing gamepad bumper-gas and stick steering with keyboard-and-mouse bindings](img/2026-11-19_controls-driving.png)

## 15 October 2026: The case of the 131-byte tanks

Okay, this bug was DIABOLICAL. Two days after importing the prototype, a fresh checkout opened up with invisible hulls and soldiers standing frozen like shop mannequins. When I checked the files on disk, 550 of the project's 3D models were each exactly 131 bytes long.

If you've ever fought Git LFS, 131 bytes is a number burned into your soul: it's the size of a three-line plain-text LFS pointer (`version https://git-lfs.github.com/spec/v1`, an `oid sha256`, and `size`). Here's how 550 models turned into tiny text files without a single warning: the third-party model packs named their files in ALL CAPS (`*.FBX`), while my `.gitattributes` file only listed lowercase `*.fbx`. Git matches `.gitattributes` patterns case-sensitively by default! Worse yet, running `git lfs fsck --pointers` reported ZERO errors, because as far as Git was concerned, those uppercase `.FBX` files were supposed to be plain text files tracked by regular Git, not LFS objects at all. Unity's FBX importer opened each 131-byte text file, found zero triangles and zero animation keyframes, and quietly shrugged. (A 131-byte Cromwell is not very intimidating.)

Fixing the models meant rewriting every single binary rule in `.gitattributes` as a case-insensitive glob (`*.[fF][bB][xX]`, `*.[pP][nN][gG]`, `*.[wW][aA][vV]`, all twenty extensions) and re-importing the real binary meshes into LFS. Fixing it *forever* was the fun part. A check that only looks at your local working folder isn't enough, because your own machine might still have the real megabyte-sized `.FBX` sitting on disk while Git's index holds a bad blob. So I taught `check-repo.py` an `lfs` check that inspects the actual blobs recorded in the Git index, added a `.githooks` pre-commit shim so bad blobs get refused before a commit finishes, and wrote automated regression tests that spin up a throwaway Git repo and recreate the uppercase `.FBX` bug on purpose to prove the alarm rings every time.

![Before and after on the 550 invisible models: a 131-byte ASCII pointer under uppercase .FBX versus the real binary Kaydara FBX mesh once case-insensitive LFS globs and check-repo.py went in](img/2026-10-15_lfs-pointer-vs-fbx.png)

## 23 October 2026: Fixing what the play test found

Once the tanks actually had polygons again, I sat down and played real matches instead of just running smoke checks, and within twenty minutes I had a comical laundry list of bugs.

First: my friendly AI wingmates kept driving straight up my tailpipe and parking their hulls *inside* my tank. Why? Because Unity's NavMesh agent measures arrival from the tank's centre pivot, while a Cromwell's nose sticks out three metres past its centre! Two tanks stopping three metres apart centre-to-centre are actually wearing each other like a hat. Adding three metres of `obstaclePadding` (and keeping the NavMesh obstacle alive if you opened and cancelled the command wheel instead of accidentally disabling it) finally taught the platoon personal space. While I was in there, I bumped autopilot cruise speed from `5.5` to `6.0` so wingmates could actually keep up on road marches.

Second: if two heavy hulls shoved hard enough on a slope, a tank could pop clean through the desert floor and fall toward the centre of the earth forever, while newly spawned kinematic wrecks spammed Unity's console with velocity warnings on rigidbodies that weren't allowed to have velocity. I added an underground rescue net that snaps stray hulls back onto the terrain surface and silenced the wreck rigidbody handoff.

Third: giving a move order while your camera was tilted near the horizon fired a raycast into empty sky or miles off the playable NavMesh, sending your squad marching toward Narnia. Orders now clamp and snap cleanly to valid NavMesh ground or refuse with clear feedback. On the UI side, quick-tapping the selection button versus holding and dragging to paint-select units on the RTS map used to trip over each other, all the early IMGUI HUD text stayed tiny at high resolutions instead of scaling with screen height, and losing a match didn't even print `DEFEAT` on screen. (Rude.) Every single one of those fixes got its own PlayMode test that boots a live match slice and checks the behaviour, and I configured `UnityYAMLMerge` ("Smart Merge") so scene YAML edits merge by object ID instead of line numbers.

![A later November mockup for the DEFEAT match-end screen; until the 23 October playtest sweep, losing a match didn't even tell you that you'd lost](img/2026-11-19_defeat-screen-mockup.png)

## 4 November 2026: Housekeeping

Early November looks quiet in the commit count, only a handful of commits, yet one of them saved my bacon a month later when two giant feature branches had to merge back together.

First came two classic "how did I miss that?" cleanups. My standalone Build Settings still had Unity's blank default `SampleScene` sitting in slot `0` instead of `TankProto.unity`, which meant making an actual build booted you into an empty blue sky! Fixed that, moved the `deploy/outline` Docker kit out into its own `outline-server` repository so game checkouts didn't carry wiki server configs, and scrubbed a stale code comment that still claimed opening the commander map slowed down time (a remnant from single-player prototyping that obviously can't survive in co-op!).

The big move was turning on Git LFS file locking (`lockable`) for every `.unity` scene and `.prefab` file. Even with `UnityYAMLMerge`, two branches re-saving the same scene or tank prefab at the same time is asking for misery. With `lockable` switched on in `.gitattributes`, Git LFS checks out every scene and prefab as **read-only on disk** by default. If you try to nudge a transform in the Unity Inspector without explicitly running `git lfs lock`, the file refuses to save silently behind your back. Even better, that constraint nudged me into a much cleaner habit for the whole November push: instead of hand-editing `TankProto.unity` for every new mechanic, new gameplay components attach and wire themselves up in C# during `Awake()`. That one decision meant almost all of November's features shipped with zero scene edits!

![How read-only LFS scene locking, runtime Awake() wiring, and Smart Merge kept two parallel November branches from colliding on TankProto.unity](img/2026-11-04_lfs-scene-locking.png)

## 18 November 2026: Platoons and seats

This commit kicked off the multiplayer architecture AND overhauled how both tank driving and RTS firefights feel, all in pure code without touching a single `.unity` scene or `.prefab` file.

Before today, "you" were hardcoded to one player tank, and the rest were just loose friendly AI units. I replaced that with `Platoon`, `Seat`, and `Seats`. At match start, tanks are grouped into four-tank platoons, the commander seat becomes an explicit role (`Seats.HumanCommander(team)`), and pressing `D-pad right` or `4` while driving triggers `Possess`: your camera and controls hot-swap instantly into another tank in your platoon, while the hull you just left seamlessly hands itself back to `TankAI` on `Follow`! If your command tank brews up, another surviving hull in the troop gets promoted rather than stranding you. You also get two driving control schemes (`Start` or `F1` toggles between classic twin-stick and bumper gas/reverse).

On the gunnery side, shooting used to feel too much like a laser pointer, and tanks stayed awkwardly flat on desert dunes because Unity's NavMesh agent wants a level root transform. I added `HullTerrainAlign` using a child `TiltPivot` so hulls pitch and roll naturally with the sand ridges (giving you real crest gun-depression problems!) without confusing the flat NavMesh pathfinder underneath. `AimDispersion` replaced pinpoint fire with an accuracy ring that blooms when you move, traverse, or shoot, paired with a live `PEN / RISKY / BOUNCE` armour-angle readout before you pull the trigger. Shots can now knock out specific sub-systems for ten seconds through `ModuleDamage`: `TRACKS HIT` immobilizes you, `TURRET JAMMED` cuts traverse to `0.2x`, and `LOADER HIT` stretches your reload until you pop Repair or limpingly reverse into the HQ aura. `TankAI` learned to angle its front glacis toward threats and retreat to HQ when badly mauled.

The RTS view got just as much teeth: per-team line-of-sight fog of war (`150 m` spotting range for tanks, `90 m` for infantry, casting real sight shadows behind hills), one PIAT or Panzerschreck anti-tank trooper inside every five-man rifle section so infantry aren't helpless speed bumps, shell-impact suppression and pinning, and longer `250` Victory Point matches ticking every `4` seconds. (Fun Unity trick: because I refused to edit `TankProto.unity`, the scene still had the old `100` VP serialized in YAML, so I renamed the C# fields on `MatchScore` so the stale YAML values were ignored!)

![Relay HUD over a four-tank platoon on the desert prototype map, showing hull module status (TRACKS OK, TURRET OK, LOADER OK), bumper gas/reverse mode, and the platoon's Form on leader order](img/2026-11-18_platoon-wing-tank.jpg)

![Mockup for the in-tank platoon radial wheel: Follow me, Hold position, Attack target, Advance to aim, and Free roam](img/2026-11-19_platoon-orders-wheel.png)

![Mockup for driver feedback banners and world markers: command-tank promotion when a lead hull is lost, shell ricochet callouts, and damaged-track alerts](img/2026-11-19_driver-alerts-mockup.png)

## 19 November 2026: The big day

Seventeen commits across two parallel branches, 154 automated tests by midnight, 139 wired audio clips, working two-player network co-op, an AI commander, six infantry types, combat engineers, off-map air support, AND twenty-two painted UI mockups. I think I drank mostly coffee and spite on 19 November.

First, empty seats learned to play the game on their own. `PlatoonLeaderAI` takes charge of any tank platoon without a human leader, focusing platoon fire and promoting a new lead tank on death, while `AICommander` fills the overhead RTS chair whenever nobody's sitting in it, choosing between three doctrines (`Push`, `Defend`, and `Economy`) to buy replacement tanks, train squads, and plant howitzers. Right away that exposed a hilarious gunnery bug: AI tanks could engage out to `110 m`, except their old prefab YAML still clamped engagement range to `70 m` (and `55 m`), AND their guns aimed straight at enemy centres without accounting for gravity or target motion, so long-range shells ploughed harmlessly into the sand `1.4 m` to `2.5 m` low and `6 m` behind moving hulls! I overrode the stale prefab ranges in `Awake()` and wrote an iterative `Ballistics.AimPoint` solver that calculates both shell drop and target lead. Suddenly AI tanks could actually hit a moving Stuart across a valley.

Next came network co-op. Instead of slapping heavy Unity `NetworkObject` components onto every tank, shell, and rifleman (which would have required editing every prefab in the repo!), I built a custom host-authoritative snapshot layer (`NetWorld` and `NetSnapshot`) sending compact messages under `1,000` bytes twelve times a second. Step one only let a client steer a tank while watching the host's screen; by evening, clients had full world state, could claim or hand off the RTS commander seat live, and seamlessly switch between gamepad and mouse-and-keyboard (the HUD swaps prompts to whichever device you touched last). Running the match live between two Unity Editors side by side caught **ten** co-op bugs you'd never spot solo: clients had infinite ammo because reload subtraction only ran locally on the host, wrecks spawned at the origin, client speedometers read `0 KM/H` forever, disconnects hung for `15-20` seconds before timing out (cut down to `2` seconds), Victory Points didn't cap on the client, and my favourite C# trap of the month: after a Unity domain reload, a `null` `forcedRecipients` list on network messages got deserialized by Unity into an *empty* zero-length list, silently broadcasting updates to **nobody**! Slapping `[NonSerialized]` on it brought the whole battlefield back to life.

Meanwhile the second branch blew out the RTS roster: a two-lane `Headquarters` production queue (vehicles plus infantry), six infantry squads (Rifle, MG, Anti-Tank, Engineer, Sniper, Mortar), combat engineers who walk over to construction sites to hammer together MG nests, bunkers, Fuel Dumps, and Munitions Stores (locking down captured sectors) or plant timed demolition charges, `HalftrackUnit` squad transports, off-map strafing runs (complete with a Bf 109 screaming overhead), artillery barrages, recon flights, and `DistantBattle` horizon muzzle flashes outside the map border so the desert feels like part of a bigger front. To top off the night, I wrote the UI style guide (heavy brass instruments for the tank crew, paper survey maps for the commander) and generated twenty-two full-screen target paintings so I knew what all these grey IMGUI boxes should eventually grow up to look like.

![Main menu mockup from the 22-screen art direction pass](img/2026-11-19_main-menu-mockup.png)

![Driving HUD target painting: brass speedometer on the left, platoon roster top-left, ammunition bottom-right](img/2026-11-19_driving-hud-mockup.png)

![Commander map target painting: paper survey palette, platoon roster top-right, support bar and 2x3 orders grid bottom](img/2026-11-19_commander-map-mockup.png)

![Painted unit portraits for the British roster: Cromwell, Matilda, Stuart, Halftrack, Rifleman, and Engineer](img/2026-11-19_unit-portraits.png)

![Mockup for the two-player co-op session screen where one player takes the commander seat and another climbs into a Cromwell](img/2026-11-19_co-op-session-mockup.png)

![Mockup for combat engineer structure placement, checking ground clearance and facing before building an MG nest](img/2026-11-19_place-mg-nest-mockup.png)

## 23 November 2026: Two other ways to draw the HUD

Before committing to the brass-and-survey-map skin, I wanted to be sure I wasn't falling in love with the first layout just because it was first. When you're bouncing between third-person tank gunnery and an RTS map every twenty seconds, a cluttered HUD wears your eyes out fast. So I took the exact same frozen moment (a Cromwell rolling down a Mediterranean track at `24 km/h`, `84%` hull, `18` AP rounds loaded, ordered `132 m` toward Sector B) and dressed it in two radically different layouts to see what helped and what hurt.

Option one, **Pit Wall**, borrows shamelessly from motorsport timing boards: sharp dark telemetry blocks with high-contrast lime accents, a huge numeric `24 KM/H` speed readout and `84%` hull block along the bottom-left, a square grid minimap above them, and a super clean three-row platoon leaderboard top-left. It's outrageously fast to read out of the corner of your eye, though it feels fifteen years too modern for 1942 armour.

Option two, **Rangefinder**, pulls almost everything away from the corners and puts a translucent horizontal compass bearing strip (`NW 330 .. N .. 030 NE`) across the top of the sky, tucking a circular radar into the top-right and floating the move-order tag right beside the village in world space. Keeping the centre sight picture open felt great for long-range gunnery, whereas tucking the minimap top-right broke every *Company of Heroes* muscle memory I had when flipping back and forth to the commander view. Looking at them side by side taught me what to keep: big glanceable hull/ammo blocks at the bottom corners, minimap staying bottom-left forever, and world-space objective markers that don't block the aiming reticle.

![Pit Wall and Rangefinder side by side across driving and commander views](img/2026-11-23_alternate-huds.jpg)

![Full-frame look at the Pit Wall driving layout: motorsport-style speed and hull blocks bottom-left, crisp platoon table top-left](img/2026-11-23_pit-wall-driving.jpg)

![Full-frame look at the Rangefinder driving layout: top bearing tape, circular radar top-right, and world-pinned sector callout](img/2026-11-23_rangefinder-driving.jpg)

## 24 November 2026: The Relay HUD, over the real game

Paintings over lush Mediterranean concept hills are great for mood, and they are also Dirty Liars. Any HUD looks handsome when there's an olive grove and dramatic oil-painted clouds behind it! The real test is whether the panels still read cleanly over *my* actual prototype: flat desert sand, low-poly asset-pack Cromwells, blue territory boundary lines, and live match spam firing off on the left edge of the screen.

So for pass three, **Relay HUD**, I composited the dark slate-and-brass instrument frames directly on top of real Unity `TankProto` views from both the tank camera and the overhead commander camera. Right away that forced honest compromises that the pretty paintings hid. On the tank view, the bottom-left `LOCAL RADAR` needed a much darker slate backing and high-contrast numbered platoon pips (`1` through `4` with a crown on the command tank) so you could tell who was beside you against pale desert terrain, while the bottom-right split cleanly into a hull-status card (`HULL 380 / 380`, `TRACKS OK`, `TURRET OK`, `LOADER OK`, `AP x24`) stacked over the speedometer and drive-mode indicator (`GAS / REVERSE`).

Doing the same exercise over the real overhead commander view was even more revealing: when four tanks and three five-man rifle sections are all bunched inside the blue HQ ring with yellow selection circles around them, heavy bottom bars eat way too much battlefield! Keeping the `SECTOR MAP` anchored bottom-left, floating the `BUILD at the HQ` six-tile grid bottom-right only while open, and tucking the `AI COMMANDER` doctrine and `1st Platoon` card top-right left the middle of the sand completely clear for box-selecting troops and aiming radial wheel orders. (As always: the tank, soldier, and rock meshes in these shots come from third-party packs while I focus on the game systems and interface.)

![Relay HUD over a live prototype tank view: driving the Cromwell command tank with local radar, module status, and event feed](img/2026-11-24_relay-hud-direct-tank.jpg)

![Relay HUD command wheel over the desert battlefield](img/2026-11-24_relay-hud-command-wheel.jpg)

![Relay HUD commander view over the real TankProto scene: sector map bottom-left, selected platoon groups bottom-right, victory bar top-centre](img/2026-11-24_relay-hud-commander.jpg)

![Relay HUD build menu open over the HQ perimeter: six-tile infantry production grid, support call-in strip, and AI commander status top-right](img/2026-11-24_relay-hud-build.jpg)

## 3 December 2026: Merged

Both monster November branches (`#41` with platoons, seats, module damage, AI commander, and two-player co-op; `#42` with the six infantry squads, engineers, fortifications, half-tracks, off-map air/artillery support, PC mouse controls, and 139 audio clips) finally merged onto `main` today!

Normally, landing two weeks of parallel work across almost every gameplay script in a Unity repo ends in a smoking crater of broken scene references and missing prefab GUIDs. Instead, the merge went through without a single scene conflict. Every boring guardrail from October and early November paid rent at the exact same moment: read-only LFS scene locking had kept both branches off `TankProto.unity`, runtime `Awake()` component injection meant the new platoon, ballistics, network, and production systems snapped together automatically at match start, `check-repo.py` verified every `.meta` file and LFS binary blob in one second, and all 154 EditMode and PlayMode tests ran green on the combined codebase.

With `main` unified, I also started wiring real skinned HUD widgets into Unity on a UI branch (`ui/coh-option`, nicknamed **Field Telegraph**) to test a *Company of Heroes*-style brass-bezel skin directly inside `TankProto` alongside the Relay layout, complete with a `Tools > HUD Skin` toggle in the Editor menu so I can A/B test both HUDs live in Play Mode at `1920x1080`. Seeing painted brass frames, hull diagrams, shell tiles, and radial wheels running as real live Unity UI over the desert platoon instead of static Photoshop layers felt huge.

![The merged prototype running live in Unity with the experimental Field Telegraph (Company of Heroes option) HUD skin active over TankProto](img/2026-12-03_field-telegraph-tank.png)

![Opening the live radial orders wheel in Commander view on the merged prototype build](img/2026-12-03_field-telegraph-wheel.png)

## 4 December 2026: The squeal

Twenty-four hours after landing the big merge and all 139 sound effects, I drove a tank across the sand with headphones on and thought a kettle was boiling in my kitchen. Every third or fourth time a tank started rolling, instead of a heavy diesel-and-steel clatter, it emitted this piercing, metallic dentist-drill whine!

At first I assumed I'd botched a pitch multiplier in `TankAudio.cs`, maybe scaling engine RPM into ultrasonic territory. Nope! The pitch math was fine. `TankAudio` randomly picked one of three looping track-rattle clips whenever a hull started moving: two `.wav` loops from a Sonniss audio bundle, and a third file named `tank_tracks_loop_01_prunus.ogg`. When I pulled all three clips into a frequency analyser, the culprit jumped off the screen in half a second. While the two Sonniss loops had almost all their acoustic energy rumbling away nicely below `1.5 kHz` where heavy steel treads belong, `tank_tracks_loop_01_prunus.ogg` had virtually ZERO bass and packed almost its entire signal above `4 kHz`, peaking in a razor-thin siren spike right around `6.6 kHz`!

Once you see that spectrogram, you can hear it in your teeth just looking at the orange stripes. Deleting `tank_tracks_loop_01_prunus.ogg`, pulling its empty slot out of `GameAssets.asset`, and trimming its line from `Assets/Audio/SFX/CREDITS.md` took twenty-eight deleted lines and zero new code. Every tank on the map immediately went back to sounding like thirty tons of iron instead of an angry mosquito. Not every bug needs a clever code fix; sometimes you just throw the squeaky wheel in the bin!

![Actual power spectrum and spectrograms of the deleted Prunus track loop versus the kept Sonniss track loop: almost all of the deleted clip's energy sits in an oscillating whine around 6.6 kHz](img/2026-12-04_tracks-squeal-spectrum.png)
