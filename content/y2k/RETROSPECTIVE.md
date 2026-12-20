# How it started / how it's going

**How it started (25 September 2026):** one office corner, a desk, a beige CRT and a coffee mug. I rendered it twice, once with my new PlayStation-style shader and once without, to see whether a 320×240 picture with wobbly vertices and dithered colour could look like 1999. It mostly looked like a room made of cardboard. (Honestly.) But it was the room where Arthur would spend Y2K week, so I kept going!

![25 September 2026: the very first look-dev render, PSX on the left, plain on the right](img/2026-09-25_first-lookdev-psx-vs-plain.png)

**How it's going (15 December 2026):** about three months and 101 commits later, there's:

- an opening drive through a snowy city with a car radio (news, ads, a nervous call-in caller and a dance song Arthur sings along to);
- a three-floor office building with a lobby, a bullpen, a basement server room and a parking lot;
- Walt the night guard at his desk;
- a fake Windows 98 desktop (SilverDesk 98) where you read a client's brief, spot the bugs on their 90s web page and fix them in the source;
- Solitaire for your breaks;
- a scare toolkit for when the building starts to go wrong.

Day 1 plays from start to finish, and two friends have played it and sent me bug lists.

![15 December 2026: the opening drive, rendered for this post](img/2026-12-15_drive-past-the-gas-station.png)

What I learned along the way:

- **Screenshots find bugs that tests don't.** Taking a picture of every web page showed me that text on dark pages was invisible. An audit tool showed me that every door sign in the building had been buried inside its wall since the day I made it.
- **Sound in 3D has to live in the 3D world.** My door slam and modem screech were silent for playtesters because they played from the wrong place.
- **Plans change.** In November I decided to rewrite the story after Day 1. Arthur now notices the strange things and stays anyway. Dale is a cultist rather than a killer, and the building itself goes wrong from Day 2. Walt's ending stays.

Still to do: writing Days 2 to 5, real voice recordings (the radio voices are text-to-speech placeholders) and music (the radio songs are placeholders too). Both images are the game's own renders, with stand-in textures in place of the bought PSX art packs, so the finished game will look a bit richer!
