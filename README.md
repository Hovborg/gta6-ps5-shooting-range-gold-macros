# GTA 6 · PS5 Shooting Range Gold Macros

**English** · [Dansk](README.da.md) · [Installation](docs/setup.en.md) · [AI agent](docs/agent.en.md) · [Ranges and run logs](docs/ranges.en.md)

[Griffin Loop](#griffin-loop) · [Griffin 3-Point](#griffin-3-point) · [Griffin Hook](#griffin-hook) · [Griffin Maze](#griffin-maze) · [Griffin Compound](#griffin-compound) · [Griffin Villa](#griffin-villa) · [Rodgers Ranch](#rodgers-ranch-macros)

These Windows macros control GTA VI Story Mode over PS5 Remote Play. They use a 1280 × 720 video feed to check the start menu. Most also track the game clock, score or targets during play.

**Playback requires your own reference images.** Follow the [setup and calibration guide](docs/setup.en.md) before running a macro.

## Griffin macros

### Griffin Loop

| Python macro | Challenge ID | Gold target | Run log |
|---|---|---:|---|
| [Griffin Loop Beginner](arkiv/Griffin-Loop-Beginner/Guldrunde-29-595/griffin_loop/spil.py) | `Griffin-Loop-Beginner` | 30 s | [Log](arkiv/Griffin-Loop-Beginner/Guldrunde-29-595/log.json) |
| [Griffin Loop Intermediate](arkiv/Griffin-Loop-Intermediate/Guldrunde-37-527/griffin_loop/spil.py) | `Griffin-Loop-Intermediate` | 40 s | [Log](arkiv/Griffin-Loop-Intermediate/Guldrunde-37-527/log.json) |
| [Griffin Loop Advanced](arkiv/Griffin-Loop-Advanced/Guldrunde-36-161/griffin_loop/spil.py) | `Griffin-Loop-Advanced` | 45 s | [Log](arkiv/Griffin-Loop-Advanced/Guldrunde-36-161/log.json) |

Play as Lucia in blue. Highlight **Restart Challenge** and leave the menu open. Read the medal and time for this attempt on the results screen. The public Loop macros have only been tested offline.

[Beginner setup and route](docs/loop.en.md#griffin-loop-beginner) · The macro checks the minimap before leaving each station. At 04 it uses two readings to choose the path to 05.

[Intermediate setup and route](docs/loop.en.md#griffin-loop-intermediate) · The macro tracks the wheel at 01, adds a stop at 03 and checks the minimap before each leg.

[Advanced setup and route](docs/loop.en.md#griffin-loop-advanced) · Scoped Tactical Rifle at 01, pistol at 02–04 and shotgun at 05–07. The macro follows the minimap from 03 to the finish.

### Griffin 3-Point

| Python macro | Challenge ID | Gold target | Run log |
|---|---|---:|---|
| [Griffin 3-Point Beginner](arkiv/Griffin-3-Point-Beginner/Guldrunde-29-715/071959_gPointPlay/griffin_points.py) | `Griffin-3-Point-Beginner` | 30 s | [Part 1](arkiv/Griffin-3-Point-Beginner/Guldrunde-29-715/071918_gPointPlay/status.json) · [Part 2](arkiv/Griffin-3-Point-Beginner/Guldrunde-29-715/071959_gPointPlay/status.json) |
| [Griffin 3-Point Intermediate](arkiv/Griffin-3-Point-Intermediate/Guldrunde-27-708/073029_gPointPlay/griffin_points.py) | `Griffin-3-Point-Intermediate` | 30 s | [Log](arkiv/Griffin-3-Point-Intermediate/Guldrunde-27-708/073029_gPointPlay/status.json) |
| [Griffin 3-Point Advanced](arkiv/Griffin-3-Point-Advanced/Guldrunde-30-488/advanced.py) | `Griffin-3-Point-Advanced` | 40 s | [Log](arkiv/Griffin-3-Point-Advanced/Guldrunde-30-488/run.json) |

**3-Point Beginner** · The [two logs](docs/ranges.en.md#griffin-3-point) cover one attempt paused at station 02. Playback uses the revised code from the start. A continuous gold run is unverified.

**3-Point Intermediate** · Save Focus for station 03. Use the finish time on the results screen.

**3-Point Advanced** · Start with full Focus. The macro uses the R3 view at station 03. [Check your stick settings](docs/setup.en.md#griffin-3-point) if movement is off.

### Griffin Hook

| Python macro | Challenge ID | Gold target | Run log |
|---|---|---:|---|
| [Griffin Hook Beginner](arkiv/Griffin-Hook-Beginner/Guldrunde-20-201/griffin_hook/spil.py) | `Griffin-Hook-Beginner` | 25 s | [Log](arkiv/Griffin-Hook-Beginner/Guldrunde-20-201/log.json) |

Play as Lucia with the English HUD. Highlight **Restart Challenge**. The macro makes one attempt without pausing or retrying. Read the medal and time on **HOOK - BEGINNER COMPLETE**. The public macro has only been tested offline. [Hook setup and route](docs/hook.en.md)

### Griffin Maze

| Python macro | Challenge ID | Gold target | Run log |
|---|---|---:|---|
| [Griffin Maze Intermediate](arkiv/Griffin-Maze-Intermediate/Guldrunde-34-277/griffin_maze/spil.py) | `Griffin-Maze-Intermediate` | 35 s | [Log](arkiv/Griffin-Maze-Intermediate/Guldrunde-34-277/log.json) |
| [Griffin Maze Advanced](arkiv/Griffin-Maze-Advanced/Guldrunde-34-618/griffin_maze_advanced/advanced.py) | `Griffin-Maze-Advanced` | 35 s | [Log](arkiv/Griffin-Maze-Advanced/Guldrunde-34-618/log.json) |
| [Griffin Maze Master](arkiv/Griffin-Maze-Master/Guldrunde-35-788/griffin_maze_master/master.py) | `Griffin-Maze-Master` | 40 s | [Log](arkiv/Griffin-Maze-Master/Guldrunde-35-788/log.json) |

Play as Lucia in **Maze → Intermediate** with **Restart Challenge** highlighted in the pause menu. Use the **Fairview Kalinga .50** pistol at 01–02, the **Kozlov KVGA-12** shotgun at 03 and the **Hillinger M306** rifle at 04–05. The macro waits for full Focus behind the line, activates it at 04 and shoots 05 from the same table. It follows the pink zone to the finish. Read the medal and time yourself on the new **MAZE - INTERMEDIATE COMPLETE** screen. The public macro has only been tested offline. [Maze setup and route](docs/maze.en.md)

For **Maze → Advanced**, start as Lucia with **Restart Challenge** highlighted and a 1080p60 HDMI capture device connected. Use the **Fairview Kalinga .50** at 01–02, the **Moreland 850 Shotgun** at 03 and the **Duke 556 Assault Rifle** at 04–05. The macro uses Focus at 04 and steps into the opening for 05. Read the medal and time on **MAZE - ADVANCED COMPLETE**. The public version has only been tested offline. [Advanced setup and route](docs/maze-advanced.en.md)

For **Maze → Master**, start as Lucia with **Restart Challenge** highlighted and the same HDMI setup. Use the **Fairview Kalinga .50** pistol at 01–02, the **Moreland 850 Shotgun** at 03 and the **Duke 556 Assault Rifle** at 04–05. Each target has one scoring area. The macro uses Focus at 04. Read the medal and time on **MAZE - MASTER COMPLETE**. The public version has only been tested offline. [Master setup and route](docs/maze-master.en.md)

### Griffin Compound

| Python macro | Challenge ID | Gold target | Run log |
|---|---|---:|---|
| [Griffin Compound Intermediate](arkiv/Griffin-Compound-Intermediate/Guldrunde-56-142/griffin_compound/compound.py) | `Griffin-Compound-Intermediate` | 60 s | [Log](arkiv/Griffin-Compound-Intermediate/Guldrunde-56-142/log.json) |
| [Griffin Compound Advanced](arkiv/Griffin-Compound-Advanced/Guldrunde-41-320/griffin_compound_advanced/compound.py) | `Griffin-Compound-Advanced` | 45 s | [Log](arkiv/Griffin-Compound-Advanced/Guldrunde-41-320/log.json) |
| [Griffin Compound Master](arkiv/Griffin-Compound-Master/Guldrunde-54-953/griffin_compound_master/compound.py) | `Griffin-Compound-Master` | 55 s | [Log](arkiv/Griffin-Compound-Master/Guldrunde-54-953/log.json) |

Enter **Compound → Intermediate** from the range table as Lucia. With full Focus, pause behind the start line and leave **Map** highlighted. The macro resumes with Options and uses 1080p60 HDMI capture to follow the minimap and check targets.

Use **Gil's Kalinga .50 Pistol** at 01–02, the **Duke 556 Assault Rifle** at 03–07 and the **Moreland 850 Shotgun** at 08–10. Read the medal and time on **COMPOUND - INTERMEDIATE COMPLETE**. The public macro has only been tested offline. [Compound setup and route](docs/compound.en.md)

For **Compound → Advanced**, start as Lucia with **Restart Challenge** highlighted and a 1080p60 HDMI capture device connected. Use the **Duke 1922** at 01–04, the **Duke 556 Assault Rifle** at 05–06 and the **Kozlov KVGA-12** at 07–09. The macro uses Focus at 09. The public version has only been tested offline. [Advanced setup and route](docs/compound-advanced.en.md)

For **Compound → Master**, position Lucia behind the start line facing the pink barrier and highlight **Map** in the pause menu. Use 1080p60 HDMI capture. Use the **Duke 1922** at 01–02, the **Kozlov KVGA-12** at 03–04 and the **Duke 556** at 05–07. The macro uses Focus on the roof at 07. Read the medal and time on **COMPOUND - MASTER COMPLETE**. The public version has only been tested offline. [Compound Master setup and route](docs/compound-master.en.md)

### Griffin Villa

| Python macro | Challenge ID | Gold target | Run log |
|---|---|---:|---|
| [Griffin Villa Intermediate](arkiv/Griffin-Villa-Intermediate/Guldrunde-54-574/griffin_villa_intermediate/villa.py) | `Griffin-Villa-Intermediate` | ≥ 50 s remaining | [Log](arkiv/Griffin-Villa-Intermediate/Guldrunde-54-574/log.json) |

Play as Lucia in **Villa → Intermediate** with **Restart Challenge** highlighted and a 1080p60 HDMI capture device connected. Use the supplied rifle for all 12 targets. The macro runs continuously without Focus. Read the medal and time remaining on **VILLA - INTERMEDIATE COMPLETE**. The public macro has only been tested offline. [Villa setup and route](docs/villa.en.md)

## Play with an AI agent

Give [AI.json](AI.json) to an agent that can run Python on your PC and read game screenshots. It contains the gold targets, source paths and recorded observations for every supported challenge. The [agent guide](docs/agent.en.md) includes a prompt you can copy and a check for missing files.

## Rodgers Ranch macros

![The Saloon shooting range at Rodgers Ranch in GTA VI](https://gta6wiki.eu/media/loc-rodgers-ranch-shooting-range-960.webp)

*Rodgers Ranch, Saloon Range · © Rockstar Games · [FP Good Game via GTA6Wiki](https://gta6wiki.eu/map/shooting-range/rodgers-ranch-shooting-range/)*

Click a difficulty to open its source code. Use the ID in the third column in the commands below.

| Range | Code | Challenge ID | Gold target |
|---|---|---|---:|
| Cops & Robbers | [Beginner](arkiv/Cops-Beginner/Guldrunde-1300/cops_beginner_gold.py) | `Cops-Beginner` | 1200 |
| Cops & Robbers | [Intermediate](arkiv/Cops-Intermediate/Guldrunde-1800/copsInt_gold.py) | `Cops-Intermediate` | 1750 |
| Cops & Robbers | [Advanced](arkiv/Cops-Advanced/Guldrunde-3000/copsAdv_gold.py) | `Cops-Advanced` | 3000 |
| Cops & Robbers | [Master](arkiv/Cops-Master/Guldrunde-5000/copsMaster_gold.py) | `Cops-Master` | 5000 |
| Market | [Intermediate](arkiv/Market-Intermediate/Kildekopi/fruitplay.py) | `Market-Intermediate` | 8 s |
| Market | [Advanced](arkiv/Market-Advanced/Guldrunde-10-916/advanced.py) | `Market-Advanced` | 12 s |
| Market | [Master](arkiv/Market-Master/Guldrunde-13-660/master.py) | `Market-Master` | 15 s |
| Hunting | [Beginner](arkiv/Hunting-Beginner/Guldrunde-2550/hunt.py) | `Hunting-Beginner` | 2500 |
| Hunting | [Intermediate](arkiv/Hunting-Intermediate/Guldrunde-5000/hunt_int.py) | `Hunting-Intermediate` | 5000 |
| Hunting | [Advanced](arkiv/Hunting-Advanced/Guldrunde-8150/hunt_int.py) | `Hunting-Advanced` | 8000 |
| Hunting | [Master](arkiv/Hunting-Master/Guldrunde-10200/170943_HMStick/round_options.py) | `Hunting-Master` | 10000 |
| Zombie | [Beginner](arkiv/Zombie-Beginner/Guldrunde-6175/zombie_Beginner.py) | `Zombie-Beginner` | 6000 |
| Zombie | [Intermediate](arkiv/Zombie-Intermediate/Guldrunde-6200/zombie_Intermediate.py) | `Zombie-Intermediate` | 6000 |
| Zombie | [Advanced](arkiv/Zombie-Advanced/Guldrunde-9300/zombie/spil.py) | `Zombie-Advanced` | 8000 |
| Zombie | [Master](arkiv/Zombie-Master/Guldrunde-14825/zombie_master/master.py) | `Zombie-Master` | 10000 |
| Saloon | [Beginner](arkiv/Saloon-Beginner/Guldrunde-4125/051900_saloonLive/saloon_play.py) | `Saloon-Beginner` | 4000 |
| Saloon | [Intermediate](arkiv/Saloon-Intermediate/Guldrunde-7675/182059_salStick/saloon_board.py) | `Saloon-Intermediate` | 7500 |
| Saloon | [Advanced](arkiv/Saloon-Advanced/Guldrunde-6650/saloon/spil.py) | `Saloon-Advanced` | 6500 |
| Saloon | [Master](arkiv/Saloon-Master/Guldrunde-8350/185902_salStick/saloon_final.py) | `Saloon-Master` | 8000 |
| Alien | [Beginner](arkiv/Alien-Beginner/Guldrunde-8025/alien_beginner.py) | `Alien-Beginner` | 8000 |
| Alien | [Intermediate](arkiv/Alien-Intermediate/Guldrunde-4650/alien_intermediate.py) | `Alien-Intermediate` | 4500 |
| Alien | [Advanced](arkiv/Alien-Advanced/Guldrunde-6025/alien_advanced.py) | `Alien-Advanced` | 6000 |
| Alien | [Master](arkiv/Alien-Master/Guldrunde-14025/alien_master.py) | `Alien-Master` | 14000 |

Market uses seconds. The other ranges use points. The Market Intermediate source is a later copy. The exact version used for the gold run is unknown.

### Zombie Advanced

Play as Lucia in the bay marked 5 and 6 with **CLASS ASSAULT RIFLE**. Start on **ZOMBIE - ADVANCED COMPLETE** with **Restart** available. The macro restarts once, tracks targets as they move and leaves the new result on screen. The public macro has only been tested offline. [Zombie Advanced setup](docs/zombie.en.md) · [Run log](arkiv/Zombie-Advanced/Guldrunde-9300/log.json)

### Zombie Master

Play as Lucia in the bay marked 5 and 6 with **CLASS SHOTGUN**. Start on **ZOMBIE - MASTER COMPLETE** with **Restart** available. The macro restarts once, aims between nearby targets and leaves the new result on screen. The public macro has only been tested offline. [Zombie Master setup](docs/zombie-master.en.md) · [Run log](arkiv/Zombie-Master/Guldrunde-14825/log.json)

### Saloon Advanced

Play as Lucia in the bay marked 3 and 4 with the Revolver. Start on **SALOON - ADVANCED COMPLETE** with **Restart** available. The macro restarts once, tracks targets as they move and checks the score after each shot. The public macro has only been tested offline. [Saloon Advanced setup](docs/saloon.en.md) · [Run log](arkiv/Saloon-Advanced/Guldrunde-6650/log.json)

### How the Alien macros work

Play as Lucia and [pause the challenge with **Map** highlighted](docs/setup.en.md#alien). Python sends each button press and stick movement at a fixed time in milliseconds from the first menu input. It checks the screen at startup and around pauses. If a target disappears early, the macro stays on schedule.

**Advanced** pauses twice. **Master** pauses once for about 129 seconds. Leave **Map** selected. Both resume automatically. The combined sequences have only been tested offline.

To tune a macro, keep the same camera and stick settings.

1. Restart from **Map** and test two or three targets at a time.
2. After each attempt, compare screenshots of the score and **Bullseyes** counter with the input log.
3. Keep the inputs that worked. At the first miss, change one thing, such as how long you hold the stick.
4. Replay from the start before adding the next group. Once the full sequence is ready, check whether it earns gold three times in a row.

Run `python ai.py data Alien-Master` to inspect the gold run. Compare the planned inputs (`inputs`) with the PC send times (`timing_ms`) and the recorded scores (`runs`).

## Try a macro without a PS5

Run these commands from the project folder with Python 3.14. The first prints the run log. The second lists the images the macro uses.

```powershell
python baner.py vis Cops-Master --alle
python spil.py Cops-Master --filer
```

Follow the [setup guide](docs/setup.en.md) to prepare your references in `lokalt/work`. Save a 1280 × 720 screenshot of the Cops Master pause menu as `lokalt/pause.png`. This test stops before the first button press.

```powershell
.\.venv\Scripts\python.exe spil.py Cops-Master --billede .\lokalt\pause.png
```

## Software

| Program | Role |
|---|---|
| [PsConnector](https://github.com/loykin/psconnector/releases/tag/v0.0.1-dev.2) | Sends controller input and supplies PS5 preview frames. Maze Advanced, Maze Master, Compound Intermediate, Compound Advanced, Compound Master and Villa Intermediate read video from an external HDMI capture device during the run. |
| Python 3.14 | Runs the macros and schedules controller input. |
| OpenCV and NumPy | Check menus and read the game clock, score and other on-screen indicators. |
| SciPy | Matches detected markers to targets in Griffin Loop Advanced, Hook Beginner, Maze and Compound Intermediate. |
| OpenAI Codex | Helped tune the macros by comparing screenshots with input logs between attempts. Playback requires no AI account. |
| Claude Code and FFmpeg | Used to develop Loop Advanced and Hook Beginner and compare gameplay footage with controller timings. Neither is needed for playback. |

[All code variants](arkiv) · [Verifying new gold runs](docs/publishing.en.md)
