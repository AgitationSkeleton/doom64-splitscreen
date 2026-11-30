# Changelog

All notable changes to Doom 64 Splitscreen are listed here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow
[Semantic Versioning](https://semver.org/spec/v2.0.0.html). A version covers the patcher and the engine it
ships, so a new engine build always means a new version. Each section becomes the notes of its GitHub Release.

## [Unreleased]

## [1.1.0] - 2026-11-29

### Added

- Kill messages (obituaries) in the message line, in ZDoom's wording ("%k unmade %o" for the Unmaker), with the
  names in their player or team colour. They take priority over item pickup messages; Capture the Flag events take
  priority over them.
- Spawn Protection DM flag: off by default, up to 10 seconds of invulnerability after spawning; it ends when the
  player fires.
- Invulnerable players are drawn inverted in third person.
- Co-op: keys are shared with every player when picked up, and the demon keys stay for the rest of the play session.
- Capture the Flag on the LIMEWAR maps Dwayne Go and Too Far: the bases are swapped so each team starts at its own
  colour; on Dwayne Go the berserk becomes a second Unmaker and the exit room's items are removed, and on Too Far the
  exit room is emptied for symmetry.
- LIMEWAR has coloured lighting where its own textures show a coloured light source (lava, nukage, coloured light
  fixtures, fire and flesh walls). The map converter can add it to any Doom / Doom II map (`--auto-colors`, or
  `"auto_colors"` in a set file).
- Automap: in multiplayer your own arrow is in your player or team colour, and teammates' arrows show in their
  colours in Team Deathmatch and Capture the Flag too (single player keeps green).

### Changed

- The pause screen with one view (one player and bots): the scores and the pause menu start below the message
  line instead of over it.
- Player names are used in every score list and Capture the Flag message.

### Fixed

- The menu font's capital J was drawn over part of the I.

## [1.0.2] - 2026-11-28

### Fixed

- In 3- and 4-player splitscreen, messages in the small views ran past the view's edge and were cut off. They now
  wrap to the view's width.
- In the 2-player vertical split, the sky was cut off: flat sky pictures were drawn at half height, and cloud and
  fire skies stopped short of the top of the tall views. The sky now fills each view.
- Showcase screenshots retaken with these fixes.

### Included from 1.0.1

#### Changed

- Patching takes under a minute instead of over ten: the multiplayer starts and deathmatch items for the original
  maps ship precomputed (`tools/patcher/data/original_things.json`). The patched ROM is byte-identical.

### Included from 1.0.0

First public release: splitscreen multiplayer and bots for the Nintendo 64 version of Doom 64, built on
DOOM64-RE. Bring your own Doom 64 (USA) ROM; the patcher builds the game from it.

#### Added

- **Splitscreen for 2–4 players** on one console:
  - 2 players: horizontal or vertical split;
  - 3 players: one wide view plus two;
  - 4 players: quadrants.
  - Each view has its own HUD, sky, weapon and automap.
  - Player colours are green, red, aqua and blue.
- **Co-op and deathmatch**:
  - frag and time limits, mid-level respawn and a frag-table intermission;
  - co-op friendly fire option and team stats;
  - DM flags: item respawn and weapons stay (each off / deathmatch / co-op / both), item respawn time, powerups
    respawn, monsters, mutator, player collision, parallel scripts, allow exit, suicides subtract frags, spawn farthest,
    Unmaker upgrades, co-op keep keys, and Doom 64 map DM weapons, powerups and trigger fixes.
  - Deathmatch on the original maps: all six keys; switch-opened bars, doors and walls start open; one-way
    triggers are undone a few seconds after they settle.
  - PSX Doom rules: co-op respawn at a free start, kill credit for the player a monster was after, at most 32
    player corpses, multiplayer-only things only in multiplayer, telefrags and barrels ignore friendly fire;
    teammates' arrows on the co-op automap.
- **Capture the Flag** on any map: bases picked automatically, red and blue demon keys as flags, carried-flag
  markers, announcements in team colours, capture limit.
- **Mutators** (deathmatch and co-op): Item Randomizer, Full Randomizer, Instagib, Rocket Arena, Super Shotguns
  and Slappers Only.
- **Team Deathmatch**: teams per player slot (red, blue, green, aqua), team colours, team frag limit, and team
  totals with each player's frags on the pause scoreboard and the intermission.
- **Bots** (off by default) with four skill levels.
  - They fill empty player slots or play against one human (skirmish).
  - They navigate, pick up items, fight, open doors, ride lifts and press one-shot switches they see.
- **LIMEWAR deathmatch episode** (maps 40–50): eleven deathmatch levels by Vio, the romhack author, converted
  from Doom 2 to Doom 64. Optional in the patcher, on by default.
- **Brutal Doom 64 deathmatch episode** (maps 60–68), converted on your machine from your own Brutal Doom 64 v2.0
  install. Optional; BD64 is not included.
- Co-op and deathmatch starts added to the original Doom 64 maps.
- **Attract mode** plays live 4-bot LIMEWAR matches instead of the recorded demos. Without the Expansion Pak or
  LIMEWAR, the stock demos play.
- **Per-player pause menu**: autorun, control preset, stick sensitivity, brightness and sound volume.
- **Modern 1 / Modern 2 control presets** (Modern 2 is the default for every player). Settings are saved to the
  cartridge EEPROM.
- Fixed 30 Hz game simulation with catch-up.
- **Patcher** with a window (tkinter) and a console mode.
  - It verifies the ROM (any byte order, MD5) and explains a wrong or bad dump.
  - It writes only the output you choose.
  - A one-file Windows `.exe` is also available.

#### Fixed

- Music tempo under GCC builds (WESS `CalcPartsPerInt`).
- Attract demo desync (fine sine table) and freezes on lift and door sounds.
- Deathmatch dropping most sounds; one pain grunt per player at a time.
- Features > Warp to Level crashing on 16-character map names.

## [1.0.1] - 2026-11-28

### Changed

- Patching takes under a minute instead of over ten: the multiplayer starts and deathmatch items for the original
  maps ship precomputed (`tools/patcher/data/original_things.json`). The patched ROM is byte-identical.


## [1.0.0] - 2026-11-28

First public release: splitscreen multiplayer and bots for the Nintendo 64 version of Doom 64, built on
DOOM64-RE. Bring your own Doom 64 (USA) ROM; the patcher builds the game from it.

### Added

- **Splitscreen for 2–4 players** on one console:
  - 2 players: horizontal or vertical split;
  - 3 players: one wide view plus two;
  - 4 players: quadrants.
  - Each view has its own HUD, sky, weapon and automap.
  - Player colours are green, red, aqua and blue.
- **Co-op and deathmatch**:
  - frag and time limits, mid-level respawn and a frag-table intermission;
  - co-op friendly fire option and team stats;
  - DM flags: item respawn and weapons stay (each off / deathmatch / co-op / both), item respawn time, powerups
    respawn, monsters, mutator, player collision, parallel scripts, allow exit, suicides subtract frags, spawn farthest,
    Unmaker upgrades, co-op keep keys, and Doom 64 map DM weapons, powerups and trigger fixes.
  - Deathmatch on the original maps: all six keys; switch-opened bars, doors and walls start open; one-way
    triggers are undone a few seconds after they settle.
  - PSX Doom rules: co-op respawn at a free start, kill credit for the player a monster was after, at most 32
    player corpses, multiplayer-only things only in multiplayer, telefrags and barrels ignore friendly fire;
    teammates' arrows on the co-op automap.
- **Capture the Flag** on any map: bases picked automatically, red and blue demon keys as flags, carried-flag
  markers, announcements in team colours, capture limit.
- **Mutators** (deathmatch and co-op): Item Randomizer, Full Randomizer, Instagib, Rocket Arena, Super Shotguns
  and Slappers Only.
- **Team Deathmatch**: teams per player slot (red, blue, green, aqua), team colours, team frag limit, and team
  totals with each player's frags on the pause scoreboard and the intermission.
- **Bots** (off by default) with four skill levels.
  - They fill empty player slots or play against one human (skirmish).
  - They navigate, pick up items, fight, open doors, ride lifts and press one-shot switches they see.
- **LIMEWAR deathmatch episode** (maps 40–50): eleven deathmatch levels by Vio, the romhack author, converted
  from Doom 2 to Doom 64. Optional in the patcher, on by default.
- **Brutal Doom 64 deathmatch episode** (maps 60–68), converted on your machine from your own Brutal Doom 64 v2.0
  install. Optional; BD64 is not included.
- Co-op and deathmatch starts added to the original Doom 64 maps.
- **Attract mode** plays live 4-bot LIMEWAR matches instead of the recorded demos. Without the Expansion Pak or
  LIMEWAR, the stock demos play.
- **Per-player pause menu**: autorun, control preset, stick sensitivity, brightness and sound volume.
- **Modern 1 / Modern 2 control presets** (Modern 2 is the default for every player). Settings are saved to the
  cartridge EEPROM.
- Fixed 30 Hz game simulation with catch-up.
- **Patcher** with a window (tkinter) and a console mode.
  - It verifies the ROM (any byte order, MD5) and explains a wrong or bad dump.
  - It writes only the output you choose.
  - A one-file Windows `.exe` is also available.

### Fixed

- Music tempo under GCC builds (WESS `CalcPartsPerInt`).
- Attract demo desync (fine sine table) and freezes on lift and door sounds.
- Deathmatch dropping most sounds; one pain grunt per player at a time.
- Features > Warp to Level crashing on 16-character map names.

[Unreleased]: https://github.com/AgitationSkeleton/doom64-splitscreen/compare/v1.1.0...HEAD
[1.1.0]: https://github.com/AgitationSkeleton/doom64-splitscreen/compare/v1.0.2...v1.1.0
[1.0.2]: https://github.com/AgitationSkeleton/doom64-splitscreen/compare/v1.0.1...v1.0.2
[1.0.1]: https://github.com/AgitationSkeleton/doom64-splitscreen/compare/v1.0.0...v1.0.1
[1.0.0]: https://github.com/AgitationSkeleton/doom64-splitscreen/releases/tag/v1.0.0
