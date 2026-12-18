# Griffin Maze Master

**English** · [Dansk](maze-master.da.md) · [Macros](../README.md) · [Setup](setup.en.md) · [Agent](agent.en.md) · [Ranges](ranges.en.md#griffin-maze-master) · [Maze Intermediate](maze.en.md) · [Maze Advanced](maze-advanced.en.md)

Select **Griffin → Maze → Master** as Lucia in GTA VI Story Mode on PS5. Gold requires **40 seconds or less**. Start the [macro](../arkiv/Griffin-Maze-Master/Guldrunde-35-788/griffin_maze_master/master.py) with **Restart Challenge** highlighted in the English pause menu.

## Set up the capture

Follow the [shared HDMI setup](setup.en.md#hdmi-capture-for-griffin-maze). Save these 1280 × 720 images in `lokalt/work`. The completion frame can come from any finished Master attempt.

| File | Capture |
|---|---|
| `griffin/maze-master/restart.png` | Full **MAZE - MASTER** pause menu with **Restart Challenge** highlighted. |
| `griffin/maze-master/complete.jpg` | Full **MAZE - MASTER COMPLETE** screen with the title and result visible. |

Reuse the four Loop files from the [Maze Advanced reference list](maze-advanced.en.md#set-up-the-capture). Save a fresh image of the highlighted Master menu as `lokalt/maze-master-pause.png` and check the first input offline.

```powershell
.\.venv\Scripts\python.exe spil.py Griffin-Maze-Master --filer
.\.venv\Scripts\python.exe ai.py probe Griffin-Maze-Master lokalt/maze-master-pause.png
.\.venv\Scripts\python.exe ai.py data Griffin-Maze-Master
```

The probe should return **Cross**. For playback, follow the [PS5 setup](setup.en.md#run-one-challenge-on-ps5) and set `GTA6_CAPTURE_INDEX` as shown in the shared HDMI setup. Run the following in the same terminal.

```powershell
$clientPath = (Read-Host "psconnector.py").Trim().Trim('"')
.\.venv\Scripts\python.exe spil.py Griffin-Maze-Master --live "$clientPath"
```

## Route

The macro presses Cross once and waits behind the start line for full Focus. The game clock starts when Lucia crosses the line. The macro uses the minimap to steer and aims at the single scoring area on each target.

| Station | Weapon and action |
|---|---|
| 01–02 | Go around the left end of the first wall and pick up **Gil's Kalinga .50 Pistol**, called **Fairview Kalinga .50** in the objective. Shoot four body targets at 01. Reload on the way to 02, where the outer two of the five targets score at the head and the middle three at the body. |
| 03 | Pick up the **Moreland 850 Shotgun**. Use the red minimap markers to find the four body targets. |
| 04 | Pick up the **Duke 556 Assault Rifle**. Hold L2 and press L3 + R3 together to activate Focus. Follow the red arrows to the scoring areas on eight targets. |
| 05 | Turn right and move diagonally forward-left into the opening for about 0.68 seconds. Use the same rifle for the three head targets. The macro checks for red markers when the time-bonus banner covers an arrow. |
| Finish | Follow the minimap towards the gap by the END wall and run into the pink finish zone. A marker at the edge gives direction only. |

The archived run used measurement mode to capture recoil. The macro preserves the waits before adjusting aim again. They are 0.60 seconds from the first shot at 01 and 02, and 0.88 seconds from the first shot at 03. The [run log](../arkiv/Griffin-Maze-Master/Guldrunde-35-788/log.json) starts on **Map** with Right followed by Cross. The original run used PsConnector for input and a RØDE Streamer X for 1080p60 HDMI capture scaled to 1280 × 720.

Read the medal and time on the new **MAZE - MASTER COMPLETE** screen. Use F9, Ctrl+C or the STOP file to interrupt the macro. If it stops early, inspect a fresh image before sending more input. The public version has only been tested offline.
