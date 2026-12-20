# How it started / how it's going: Skyfront: Dreadnought

## How it started

![How it started: grey-box ships on a yellow plane, 17 August 2026](img/2026-08-17_ironcloud-greybox-ship.png)

In August 2026 this game was white boxes on a yellow plane, and it was called Ironcloud. Before that it was a top-down 2D pixel-art game with a 40 by 72 pixel ship. I was learning Godot as I went, and the first thing that felt right was the control scheme: click a ship, right-click where it should go, and let the turrets fight on their own. That's STILL how the game plays!

## How it's going

![How it's going: a battle over painted farmland, 15 December 2026](img/2026-12-15_battle-over-farmland.png)

Four months and 216 commits later, *Skyfront: Dreadnought* is a two-layer strategy game set in a 1938 where the navies took to the sky. The campaign happens on an Admiralty chart of Europe, cut into 152 sectors, with fleets as brass tokens, armies, research, a shipyard and save games.

Battles are real time and play out over four kinds of painted battlefield (farmland, city docks, highland and open ocean). They have five mission types, ship morale, storms and an enemy fleet commander. You can design your own ship classes in a 3D Sky-Dock. Admirals have service records and quarrels, and two players can fight, or team up against the AI, over Steam.

## What broke along the way

A LOT, and most of it is in the commit log. My fleet's click box sat two units behind the fleet. Fleets defected to France because flying into a country handed them to its owner. The painted-look shader made every explosion, the clouds and the water vanish. Lakes looked like holes because they WERE holes, so I had to add real water. A bot I wrote to play the campaign found that the calendar went back to Autumn 1938 on turn 9.

## What's next

The ships are still stand-in shapes, and music and sound need a proper pass. The plan is to play one whole campaign by hand and tune it, then add formations, then music, supply lines and a playable Germany. If you'd like to follow along, this devlog is where it will all go!
