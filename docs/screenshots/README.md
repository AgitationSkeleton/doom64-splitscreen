# Screenshots

Real in-game captures (Project64, Glide64, native 640x480 capture). Nothing is mocked up or retouched.

Mapsets: **Doom 64** = the original game's maps. **LIMEWAR** = the pack-in deathmatch maps by Vio (MAP40-50).
**Brutal Doom 64** = the BD64 deathmatch maps (MAP60-68), which the patcher converts from the user's own BD64 install.

| File | Mapset / map | Mode | Players / bots | What's happening |
|---|---|---|---|---|
| `01-multiplayer-menu.png` | LIMEWAR MAP43 Barrels and Buckshot (selected) | Deathmatch setup | 2 players, 2 Hard bots | The Multiplayer setup menu |
| `02-2p-horizontal-limewar.png` | LIMEWAR MAP40 Hangway | Deathmatch | 2 players (horizontal split), 2 bots | Top: a rocket bursts beside a rival. Bottom: plasma fire with a rocket blast ahead |
| `03-2p-vertical-limewar.png` | LIMEWAR MAP43 Barrels and Buckshot | Deathmatch | 2 players (vertical split), 2 bots | The fire sky over the barrel yard, filling both tall views |
| `04-3p-limewar.png` | LIMEWAR MAP40 Hangway | Deathmatch | 3 players, 1 bot | Rocket hit in the wide top view, plasma and rockets in the two lower views |
| `05-4p-bfg-limewar.png` | LIMEWAR MAP40 Hangway | Deathmatch | 4 players | A BFG ball and plasma in flight; each quarter view wraps its pickup message to fit |
| `06-4p-coop-doom64.png` | Doom 64 MAP03 Main Engineering | Co-op | 4 players | Four marines clear the zombiemen in the opening hall together |
| `07-3p-coop-bot-doom64.png` | Doom 64 MAP03 Main Engineering | Co-op | 3 players, 1 bot | A teammate in the wide view, zombiemen in the two lower views |
| `08-coop-bots-doom64.png` | Doom 64 MAP01 Staging Area | Co-op | 1 player, 3 bots | Bot teammates (aqua, blue) fight beside the player at the start |
| `09-coop-bot-vs-demon-doom64.png` | Doom 64 MAP01 Staging Area | Co-op | 1 player, 3 bots | A bot teammate fires at a charging Demon |
| `10-rocket-hit-limewar.png` | LIMEWAR MAP40 Hangway | Deathmatch | 1 player, 3 bots | A rocket explodes on a bot while plasma flies across the field |
| `11-rocket-in-flight-limewar.png` | LIMEWAR MAP49 Sewers of Betrayal | Deathmatch | 1 player, 3 bots | Rockets in flight and an impact across the room |
| `12-plasma-limewar.png` | LIMEWAR MAP49 Sewers of Betrayal | Deathmatch | 1 player, 3 bots | Super shotgun blast as a plasma burst lands beside the player |
| `13-fragged-by-bot-limewar.png` | LIMEWAR MAP40 Hangway | Deathmatch | 1 player, 3 bots | A bot's rocket hits point-blank: health 0, fragged |
| `14-incoming-rocket-bd64.png` | Brutal Doom 64 MAP60 Simple Death | Deathmatch | 1 player, 3 bots | A bot on the altar fires a rocket straight at the player |
| `15-explosion-bd64.png` | Brutal Doom 64 MAP66 Showdown | Deathmatch | 1 player, 3 bots | Rocket impact next to a bot |
| `16-2p-vertical-bd64.png` | Brutal Doom 64 MAP66 Showdown | Deathmatch | 2 players (vertical split), 2 bots | The cloud sky over the courtyard; the pickup message wraps to the narrow view |
| `17-3p-bd64.png` | Brutal Doom 64 MAP66 Showdown | Deathmatch | 3 players, 1 bot | A rival across the courtyard in the wide view; chaingun fire below; per-view FRAG counters |
| `18-fragged-by-bot-bd64.png` | Brutal Doom 64 MAP66 Showdown | Deathmatch | 1 player, 3 bots | Fragged: the red view and health 0, with the rocket-launcher bot that did it standing over the body |
| `19-frag-table-limewar.png` | LIMEWAR MAP40 Hangway | Deathmatch, frag limit 5 | 1 player, 3 bots | End-of-match frag table, then on to MAP41 Candlelight Virgil |
| `20-attract-botmatch-limewar.png` | LIMEWAR MAP43 Barrels and Buckshot | Attract mode | 4 bots, one followed | The title-screen bot match: a barrel goes up next to the followed bot |
| `21-ctf-flag-taken-limewar.png` | LIMEWAR MAP40 Hangway | Capture the Flag | 2 players, 2 bots | "Player 1 has the Blue flag!" in team colours; the carried blue demon key above player 1's team score |
| `22-ctf-flag-dropped-limewar.png` | LIMEWAR MAP40 Hangway | Capture the Flag | 2 players, 2 bots | The carrier is fragged: "Player 1 dropped the Blue flag!" |
| `23-team-dm-pause-scoreboard-limewar.png` | LIMEWAR MAP40 Hangway | Team Deathmatch | 2 players, 2 bots | Player 1's pause menu in their own view, team scores with each player under their team; the other view says who paused |
| `24-team-dm-hud-limewar.png` | LIMEWAR MAP40 Hangway | Team Deathmatch | 2 players, 2 bots | Each view's team name and team frags on the HUD |
| `25-instagib-gib-limewar.png` | LIMEWAR MAP40 Hangway | Deathmatch, Instagib mutator | 2 players, 2 bots | One hit gibs: the Unmaker with infinite ammo (INF) |
| `26-dm-flags-menu.png` | - | Deathmatch setup | - | The DM Flags page with the Instagib mutator chosen |

## How they were made

Screenshot builds of the same engine started at Options > Brightness 100 and, for the action shots, let the bot AI
drive the local splitscreen players too, so every view has action without anyone playing. Each scene is set up through
the real Multiplayer menu by a scripted controller; frames were picked by eye. The CTF shots use a test-only hook that
hands player 1 the blue flag.
