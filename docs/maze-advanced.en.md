# Griffin Maze Advanced

**English** · [Dansk](maze-advanced.da.md) · [Macros](../README.md) · [Setup](setup.en.md) · [Agent](agent.en.md) · [Ranges](ranges.en.md#griffin-maze-advanced) · [Maze Intermediate](maze.en.md)

Select **Griffin → Maze → Advanced** as Lucia in GTA VI Story Mode on PS5. Gold requires **35 seconds or less**. The [macro](../arkiv/Griffin-Maze-Advanced/Guldrunde-34-618/griffin_maze_advanced/advanced.py) reads the minimap and targets throughout the run. The [run log](../arkiv/Griffin-Maze-Advanced/Guldrunde-34-618/log.json) starts on **Map** and includes Right followed by Cross. For playback, start with **Restart Challenge** already highlighted. The macro uses the current image to steer and aim.

## Set up the capture

The original run used PsConnector for controller input and a RØDE Streamer X for 1080p60 HDMI capture. The public macro uses OpenCV to read an external Windows DirectShow capture device and scales the full frame to 1280 × 720. OpenCV and NumPy read the game image, and SciPy helps match target markers. Use the English HUD. Keep the image uncropped and in colour.

Save these files under `lokalt/work`. Take the completion frame from any finished attempt on Advanced.

| File | Capture |
|---|---|
| `griffin/maze-advanced/restart.png` | Full **MAZE - ADVANCED** pause menu with **Restart Challenge** highlighted. |
| `griffin/maze-advanced/complete.jpg` | Full **MAZE - ADVANCED COMPLETE** screen with the title and result visible. |
| `griffin/loop/hud.jpg` | Active round with **Bullseyes** and **Penalties** visible. |
| `griffin/loop/north.jpg`, `griffin/loop/finish.jpg` | Full [Loop reference frames](loop.en.md#capture-the-11-reference-frames) with the minimap N centred at (129, 547) and (163, 702) respectively. |
| `griffin/loop/advanced-arrow.png` | 29 × 21 colour crop centred on the red arrow above a target. |

Save a fresh image of the highlighted pause menu as `lokalt/maze-advanced-pause.png`. Check the files and the first input offline.

```powershell
.\.venv\Scripts\python.exe spil.py Griffin-Maze-Advanced --filer
.\.venv\Scripts\python.exe ai.py probe Griffin-Maze-Advanced lokalt/maze-advanced-pause.png
.\.venv\Scripts\python.exe ai.py data Griffin-Maze-Advanced
```

The probe should return **Cross**. For live playback, follow the [PS5 setup](setup.en.md#run-one-challenge-on-ps5) and use the command below. Enter the integer Windows DirectShow index of your 1080p60 HDMI capture device. Check that it shows the PS5 and close any other software using the capture. The launcher gets frames from that device and sends controller inputs through PsConnector.

```powershell
$env:GTA6_CAPTURE_INDEX = (Read-Host "DirectShow capture device index").Trim()
$clientPath = (Read-Host "psconnector.py").Trim().Trim('"')
.\.venv\Scripts\python.exe spil.py Griffin-Maze-Advanced --live "$clientPath"
```

## Route

The macro presses Cross once and waits behind the start line until Focus is full. Small camera movements keep the view active while it waits. The game clock starts when Lucia crosses the line.

| Station | Weapon and action |
|---|---|
| 01–02 | Go around the left end of the first wall and pick up **Gil's Kalinga .50 Pistol**, shown as **Fairview Kalinga .50** in the objective. Clear four targets, then round the next wall, reload on the move and clear five more. |
| 03 | Pick up the **Moreland 850 Shotgun**. Read the red minimap markers to locate the four targets. |
| 04 | Pick up the **Duke 556 Assault Rifle**. Hold L2 and press L3 + R3 together to activate Focus. The macro uses the rifle's standard aiming view, reads red arrows and checks the red scoring areas below them for all eight targets. |
| 05 | Turn right and move diagonally forward-left into the opening for about 0.68 seconds. Use the same rifle for the three head targets. The macro waits for a clear view when the time-bonus banner hides an arrow and checks for remaining red markers. |
| Finish | A marker pinned to the right edge gives direction only. The macro starts from the estimated position at 05, follows the marker to the gap by the END wall and steers into the pink zone at normal running speed. |

Read the medal and time on the new **MAZE - ADVANCED COMPLETE** screen. If the run stops early, inspect a fresh image before sending more input. Use F9, Ctrl+C or the STOP file to interrupt it. The public adaptation has only been tested offline.
