# Doom 64 Splitscreen

Splitscreen multiplayer and bots for **Doom 64 on the Nintendo 64**: two to four players on one console in
co-op, deathmatch, Team Deathmatch or Capture the Flag, with bots to fill the empty slots, mutators, and a pack-in
episode of eleven deathmatch levels. Runs on real hardware (with the Expansion Pak) and in emulators.

Built on [DOOM64-RE](https://github.com/Erick194/DOOM64-RE), the complete reverse engineering of Doom 64 by [GEC].
No Doom 64 data is included: a small patcher builds the game from **your own Doom 64 (USA) ROM**.

![Two players, horizontal split, on LIMEWAR](docs/screenshots/02-2p-horizontal-limewar.png)

| | |
|---|---|
| ![4 players, BFG](docs/screenshots/05-4p-bfg-limewar.png) | ![4-player co-op](docs/screenshots/06-4p-coop-doom64.png) |
| *4 players, LIMEWAR* | *4-player co-op, Doom 64* |
| ![Capture the Flag](docs/screenshots/21-ctf-flag-taken-limewar.png) | ![Team DM pause menu](docs/screenshots/23-team-dm-pause-scoreboard-limewar.png) |
| *Capture the Flag: the flag is taken, LIMEWAR* | *Per-player pause menu with team scores, LIMEWAR* |
| ![3 players](docs/screenshots/17-3p-bd64.png) | ![Multiplayer menu](docs/screenshots/01-multiplayer-menu.png) |
| *3 players and a bot, Brutal Doom 64* | *The multiplayer setup menu* |

More in [docs/screenshots](docs/screenshots/README.md). Every screenshot is a real capture; each caption says which
mapset it is from (Doom 64, LIMEWAR or Brutal Doom 64).

## Features

- **Splitscreen for 2 to 4 players** on one N64.
  - 2 players: horizontal or vertical split. 3 players: one wide view and two small ones. 4 players: quadrants.
  - Every view has its own HUD, weapon, sky and automap, and players wear different colours (green, red, aqua,
    blue; in team games the team's colour).
- **Game modes:** co-op, deathmatch, **Team Deathmatch** (red, blue, green and aqua teams, chosen per player slot)
  and **Capture the Flag** (red and blue).
  - **Capture the Flag works on any map with no editing.** The two deathmatch starts farthest apart become the
    bases; every other start joins the nearer base's team. The flags are the red and blue demon keys. Taking one
    plays the Cyberdemon's sight sound, dropping it his death sound, and a capture the Arachnotron's. A dropped
    flag returns after 10 seconds, or at once when its own team touches it. Every pickup, drop, capture and return
    is announced to everyone with the names in team colours, and the carrier's HUD shows the flag above the team
    score. The score is captures (Capture Limit 0-100, default 5).
  - Frag limit and time limit; Team Deathmatch counts team frags.
- **Bots** with four skill levels. They fill empty player slots or play against a single human (skirmish). They
  route through the map, pick up items and weapons, open doors, ride lifts, press one-shot switches they see, and in
  CTF take, return and carry flags.
- **DM flags** (deathmatch and co-op where they apply):
  - Item Respawn (off / deathmatch / co-op / both) and Item Respawn Time (10, 15, 30, 60, 120 s; PSX Doom's is 30);
    Powerups Respawn; Weapons Stay (off / deathmatch / co-op / both); Monsters;
  - **Mutator**: None, Item Randomizer, Full Randomizer, Instagib, Rocket Arena, Super Shotguns, Slappers Only
    (details below);
  - Player Collision (off / deathmatch / co-op / both); Parallel Scripts (level scripts can run side by side, so two
    players setting off sequences at once no longer break a map);
  - Friendly Fire and Coop Keep Keys (co-op and team games);
  - Allow DM Exit, Suicides Subtract Frags, Spawn Farthest, Unmaker Upgrades (deathmatch);
  - Doom 64 maps: DM Weapons, DM Powerups, DM Trigger Fixes.
- **Mutators:**
  - *Item Randomizer*: every pickup becomes a random pickup, rerolled each time it respawns.
  - *Full Randomizer*: everything a map placed can become anything else placeable (after PsyDoomX's randomizer:
    weighted, never blocks a passage that was open, things a script waits on stay killable or collectable), and
    every spawn hands the player a random weapon with ammo.
  - *Instagib*: no weapons or ammo; everyone has the fist and the Unmaker with infinite ammo; any hit kills and gibs.
  - *Rocket Arena*: rocket launcher with infinite rockets and the fist; weapons become health bonuses and ammo armor
    bonuses.
  - *Super Shotguns*: super shotgun and fist; all ammo and weapons become shells.
  - *Slappers Only*: fists only; weapons become berserk packs and ammo health bonuses.
- **Deathmatch on the original Doom 64 levels**, which were built for one player going forward:
  - everyone carries all six keys;
  - bars, doors and walls that a switch or walk line opens start open, so nobody spawns walled in;
  - doors that shut behind you and other one-way traps reopen a few seconds after they settle;
  - extra deathmatch weapons and powerups (up to one BFG or Unmaker per level), and co-op and deathmatch starts
    added to every map.
- **LIMEWAR**: eleven deathmatch levels by Vio, the romhack author, converted from Doom 2 to Doom 64 (maps 40-50,
  the "Limewar" episode). Included in the patcher and on by default.
- **Brutal Doom 64 deathmatch maps** (optional): the patcher can convert the nine deathmatch maps of
  [Brutal Doom 64](https://www.moddb.com/mods/brutal-doom-64) from your own copy (maps 60-68). They are not included.
- **Per-player pause menu.** Start pauses everyone, and every player gets the pause menu in their own view, driven
  by their own controller, all at once. Every view shows the scores (by team in team games); each player sets their
  own autorun, control preset, stick sensitivity, brightness and sound volume.
- **Attract mode**: the title screen plays live four-bot LIMEWAR matches instead of the recorded demos.
- **Controls**: the original Doom 64 layouts plus two modern presets; Modern 2 is the default for every player.
- Settings are saved to the cartridge EEPROM. A fixed 30 Hz simulation, PSX Doom's co-op and deathmatch rules
  (from [PsyDoom](https://github.com/BodbDearg/PsyDoom)), spawn fog, and a multiplayer intermission that counts up
  the players' own scores.

## Setting it up

You need:

- your own **Doom 64 (USA)** ROM, the original release (revision 1.0), in any byte order (`.z64`, `.v64`, `.n64`);
- an **Expansion Pak** for multiplayer (single player runs without it), or an emulator with it switched on;
- on Windows, nothing else if you use the `.exe`; otherwise Python 3.8 or newer.

Steps:

1. Download the latest release from the [Releases page](../../releases): `doom64-splitscreen-patcher-X.Y.Z.exe`
   (Windows) or `doom64-splitscreen-patcher-X.Y.Z.zip` (any system with Python).
2. Run the patcher (the `.exe`, or `Doom 64 Splitscreen Patcher.pyw` / `python tools/patcher/patcher_gui.py`).
3. Pick your Doom 64 ROM. The patcher checks it straight away (MD5) and tells you if it is the wrong release or a bad
   dump.
4. Leave *LIMEWAR deathmatch levels* on (hover it for details), or untick it.
5. Optional, under *Advanced*: point it at your unzipped Brutal Doom 64 v2.0 folder to add its deathmatch maps.
6. Click **Patch**. It writes `doom64-splitscreen.z64` next to your ROM (16 MB) in about a minute. Your ROM is never
   changed.

Play the patched ROM on a flashcart (it declares a 4K EEPROM save) or in an emulator with the Expansion Pak on.
There is also a console version: `python tools/patcher/patch.py --rom "Doom 64 (USA).z64"`.
See [tools/patcher/README.md](tools/patcher/README.md) for every option.

### Brutal Doom 64 maps

The patcher can add the nine deathmatch maps of Brutal Doom 64 as the "Brutal Doom 64 DM" episode. They are
third-party and **not included**: download Brutal Doom 64 v2.0 from
[ModDB](https://www.moddb.com/mods/brutal-doom-64), unzip it, and point the patcher at the folder. It finds
`skins\bd64mapsV2.pk3` and converts the maps on your machine (tested with `Brutal_Doom_64_V2.zip`, `bd64mapsV2.pk3`
70,485,838 bytes, MD5 `6d72f5ee485da0856341ce8d11f8cdc2`). Brutal Doom 64 is by Sergeant Mark IV, based on Doom 64
Absolution by Kaiser and GZDoom 64 by Nightshade.

## Playing

Main menu > **Multiplayer**:

| Row | |
|---|---|
| Game Mode | Deathmatch, Cooperative, Team Deathmatch, Capture the Flag |
| Players | 1 (against bots) to 4 humans |
| 2P Split | horizontal or vertical (two players) |
| DM Flags | the rules page (see Features) |
| Difficulty, Bots, Bot Skill | bots fill empty slots; Easy, Normal, Hard, Nightmare |
| Episode, Map | Doom 64, Secret Levels, Limewar, Brutal Doom 64 DM (if added) |
| Frag Limit (Capture Limit in CTF), Time Limit | |
| Player Setup | each player's control preset; each slot's team in team games |

Plug in a controller per player. A player who dies presses a button to respawn.

### Controls

Every player starts on **Modern 2**:

| Input | Action |
|---|---|
| Analog stick | Turn and move |
| D-pad up / down | Move forward / back |
| D-pad left / right | Strafe |
| Z | Fire |
| L | Use; hold to run |
| R | Automap |
| B / A | Previous / next weapon |
| C-up | Super shotgun / shotgun |
| C-right | Chaingun / pistol |
| C-down | Rocket launcher / chainsaw |
| C-left | Unmaker / BFG / plasma rifle |

Each C-button picks a weapon group, strongest first; press it again to move through the group. The original Doom 64
layouts are still there: Options > Control Pad for single player and player 1 (Default 1-5, Modern 1, Modern 2, or
your own), and Player Setup for players 2-4. Modern 1 differs from Modern 2 in four buttons: C-left is use, C-down
the automap, C-up and C-right change weapon, and R toggles autorun.

## Compatibility

- **Real hardware:** tested on a Nintendo 64 with an Expansion Pak and an EverDrive flashcart.
- **Emulators:** tested in Project64 (Glide64). Any accurate emulator with the Expansion Pak and 4K EEPROM should work.
- The patched ROM is the USA version; settings live in the cartridge EEPROM.

## How it works

- **The engine** is DOOM64-RE's C source with the multiplayer added: one game simulation drives up to four players
  and renders one view per player into its part of the screen, with its own HUD, sky, weapon sprite and automap.
  Changed code is tagged `[MP]` in comments. `doom64/Makefile.gcc` builds it with a modern mips64 GCC instead of the
  original IRIX / Windows XP toolchain.
- **The patcher** carries the compiled engine (`tools/patcher/engine/engine.bin`), which holds no game data. It
  copies your ROM's boot code, music and sound banks, and its DOOM64.WAD; adds co-op and deathmatch starts and items
  to the original maps, a fourth player colour and the episode table (`MPINFO`); appends the LIMEWAR and, if you
  ask, the converted Brutal Doom 64 maps; and writes the ROM with a fresh checksum. The game data sits at fixed ROM
  addresses, so the engine binary never changes with the maps.
- **The map converter** (`tools/mapconv`) turns PC Doom, Doom II and Hexen-format maps into Doom 64 maps: textures
  matched to Doom 64's by name and look, things and specials translated, switches placed, skies raised, openings
  checked against Doom 64's bigger player, and deathmatch starts placed where every start can reach the rest of the
  map. A standalone version is published as [doom2doom64-converter](https://github.com/AgitationSkeleton/doom2doom64-converter).
- **Deathmatch on the original maps** (`doom64/p_dmfix.c`): every one-shot trigger that moves sectors is fired once
  when a deathmatch level starts (with its traps, cameras and delays left out), one-way closures are reverted a few
  seconds after they settle, and their triggers re-armed. `tools/dmfix/dmseal.py` analyses the maps
  (`docs/DM_TRIGGERS.md`).

## How it was made

Doom 64 Splitscreen is by **Vio**, who also made the LIMEWAR levels. It was developed with Anthropic's Claude
(Claude Code) as a coding assistant, on top of [GEC]'s DOOM64-RE. Each build was tested in a scripted, headless
emulator setup (controller input from scripts, screenshots, memory reads) and on real N64 hardware through a
flashcart.

## Building from source

You need a mips64-elf GCC (for example the prebuilt toolchain from
[libdragon](https://github.com/DragonMinded/libdragon)), the **N64 SDK** (libultra, headers and microcode, which
are Nintendo's and not provided here), Python 3, and your own Doom 64 (USA) ROM.

```
python tools/romtools/d64rom.py extract "Doom 64 (USA).z64" doom64/Data
cd doom64
make -f Makefile.gcc -j8 TOOLCHAIN=<mips64-elf bin dir> SDK=<N64 SDK ultra dir>
cd ..
python tools/patcher/build_release.py      # packages doom64/build into tools/patcher/engine/
python tools/patcher/patch.py --rom "Doom 64 (USA).z64"
```

`doom64/build/doom64.z64` is a ROM built from your own extracted data (without the multiplayer starts and LIMEWAR,
which the patcher adds). Releases are tagged `vX.Y.Z`; see [RELEASING.md](RELEASING.md) and
[CHANGELOG.md](CHANGELOG.md).

## Credits

- **DOOM64-RE** by [GEC] (Erick Vásquez García) and contributors: see [CONTRIBUTORS.md](CONTRIBUTORS.md).
- **Doom 64 Splitscreen** and the **LIMEWAR** levels by **Vio**.
- [PsyDoom](https://github.com/BodbDearg/PsyDoom) by Darragh Coy: the reference for the PSX Doom multiplayer rules.
- [doom64ultra](https://github.com/thekovic/doom64ultra): the data segment layout in `doom64/doom64.ld` follows its linker script.
- Brutal Doom 64 by Sergeant Mark IV (Doom 64 Absolution by Kaiser, GZDoom 64 by Nightshade); not distributed here.
- Doom 64 is © id Software, Midway and Nintendo. You need your own copy.

## License

GPL-3.0, as DOOM64-RE (see [LICENSE](LICENSE)); this covers the engine, the patcher and the tools. The LIMEWAR level
data is released by its author as CC0 1.0 ([tools/patcher/data/LICENSE-LIMEWAR.txt](tools/patcher/data/LICENSE-LIMEWAR.txt)).
No game data is included.

The engine links Nintendo's libultra and RSP microcode from the N64 SDK, as every DOOM64-RE build does. None of the
SDK is in this repository; `engine.bin` in the releases is the compiled engine.

<details>
<summary>Upstream DOOM64-RE README (original build instructions)</summary>

#### DOOM64-RE

Welcome to the complete reverse engineering of Doom 64 by [GEC], this effort took about 1 year and a half although it had not advanced almost nothing, I restarted the whole process from June of this year, theoretically 5 months to complete it from scratch.

#### Installation

You need to download and install the N64 SDK: https://mega.nz/#!AOYDkSxA!MuAqt8iRBk0GGbaqaXVYB9tfZxsquKg5QkbCRL3VOLM
You can also go to this link if it is of your own interest https://n64.dev/

To compile it is required to use Windows XP, you can also use virtual machine for such purposes

Once the N64SDK is installed, copy the "doom64" folder to the root "C:" of your hard drive.

For now it is compatible with the USA version of Doom 64.
Of course, before compiling you need the data of the original Doom64 (DOOM64.WAD | DOOM64.WMD | DOOM64.WSD | DOOM64.WDD).
To obtain them, go to the Tools folder and extract the content of the Doom64Extractor.zip file, "source code included".
Edit the file ExtraerDatos.bat and you change the text "Doom 64 (Usa) .z64" by the name of the rom you have, it is very important that it is in "z64" format later you execute the file ExtraerDatos.bat and copy the extracted data in the folder "Data".
If you can't get the rom in "z64" format there is a file in the Tools folder that is Tool64_v1.11.zip extract them and you can convert the "n64 and v64" formats to "z64".
Finally you run the MAKE_ROM.bat file to compile and obtain a file called doom64.n64

#### iQue Installation

You need to download and install the iQue SDK: https://ultra64.ca/resources/software/

To compile it is required to use Red Hat Linux 9, you can also use virtual machine for such purposes

Once the iQue SDK is installed, copy the "doom64" folder to your home folder.

For now it is compatible with the USA version of Doom 64.

Of course, before compiling you need the data of the original Doom64 (DOOM64.WAD | DOOM64.WMD | DOOM64.WSD | DOOM64.WDD).
To obtain them, go to the Tools folder and compile the Doom64 Extractor (instructions in dm64ex.cpp)
Then extract your rom ``./dm64ex -i baserom.us.z64`` 
The romname is an example, however it must be in .z64.

Then copy the extracted data to "Data" folder, then cd to the main doom64 folder and run make:

``make PLATFORM=BB``

Your ROM will be in doom64.n64, and can be ran on your iQue.

#### Notes
The project was created with CodeBlocks, although it does not serve to compile, but to have the code in order and verification.

You can also use the WESSLIB.o from the original Mortal Kombat Trilogy n64 and not use the code rebuilt by me.
For this go to the file "wessarc.h" and remove the slashes from the text "//#define NOUSEWESSCODE" it should look like this "#define NOUSEWESSCODE".
Then go to the Makefile and remove the "#" from the following line (WESSLIB = #wesslib.o) it should look like this (WESSLIB = wesslib.o) and I added the "#" in the following line (ASMFILES = wessint_s.s) it should look like this (ASMFILES = #wessint_s.s) and you proceed to compile the Rom.

Special thanks to my brothers for the help to the community in DoomWorld and Kaiser since he is the only one to see the progress of my work and helps me in several occasions.
GEC Team Discord:  https://discord.gg/aEZD4Y7

#### News
* Features: SECURITY KEYS "locked from the original game, give all the keys available in the level"
* Features: WALL BLOCKING "locked from the original game, I consider it as Noclip"
* Features: LOCK MONSTERS "locked from the original game, stops the movement of enemies like Doom 64 Ex"
* Features: MUSIC TEST "locked from the original game, you can play the music available from the game"
* Features: Colors "new feature for me, turn colors on and off making the game experience more interesting"
* Features: FULL BRIGHT "new feature for me, all colors will be completely clear"
* Features: FILTER "new feature for me, activates and deactivates the 3-point filter of the game"

</details>
