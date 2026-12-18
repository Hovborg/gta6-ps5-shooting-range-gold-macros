# Griffin Maze Intermediate

**English** · [Dansk](maze.da.md) · [Macros](../README.md) · [Setup](setup.en.md) · [Agent](agent.en.md) · [Ranges](ranges.en.md#griffin-maze-intermediate) · [Maze Advanced](maze-advanced.en.md) · [Maze Master](maze-master.en.md)

Select **Griffin → Maze → Intermediate** as Lucia in GTA VI Story Mode on PS5. Gold requires **35 seconds or less**. The [macro](../arkiv/Griffin-Maze-Intermediate/Guldrunde-34-277/griffin_maze/spil.py) reads the screen throughout the run. The [log](../arkiv/Griffin-Maze-Intermediate/Guldrunde-34-277/log.json) records the inputs and observations for analysis. Replaying those inputs on a fixed timer would skip the corrections.

## Prepare the screen

Use the English HUD and an uncropped 1280 × 720 PsConnector feed. The Python launcher uses OpenCV and NumPy to read the image and SciPy to match markers to targets. Save your own reference images under `lokalt/work`. Take the result reference from any completed attempt on this difficulty.

| File | Capture |
|---|---|
| `griffin/maze/restart.png` | Full **MAZE - INTERMEDIATE** pause menu with **Restart Challenge** highlighted. |
| `griffin/maze/complete.jpg` | Full **MAZE - INTERMEDIATE COMPLETE** screen with the title and result visible. |
| `griffin/loop/hud.jpg` | Active round with **Bullseyes** and **Penalties** visible. |
| `griffin/loop/north.jpg`, `griffin/loop/finish.jpg` | Full [Loop reference frames](loop.en.md#capture-the-11-reference-frames) with the minimap N centred at (129, 547) and (163, 702) respectively. |
| `griffin/loop/advanced-arrow.png` | 29 × 21 colour crop centred on the red arrow above a target. |

Save a fresh pause screen as `lokalt/pause.png`. Check the files and the first input offline.

```powershell
python spil.py Griffin-Maze-Intermediate --filer
python ai.py probe Griffin-Maze-Intermediate lokalt/pause.png
python ai.py data Griffin-Maze-Intermediate
```

The probe should return **Cross**. If it does, follow the [single-run instructions](setup.en.md#run-one-challenge-on-ps5) with `Griffin-Maze-Intermediate`. The launcher presses Cross once and waits up to two minutes behind the line for Focus to recharge. Small camera movements keep the view active. The game clock starts when Lucia crosses the line.

## Route

| Station | Weapon and action |
|---|---|
| 01–02 | Pick up the **Fairview Kalinga .50** pistol, clear four targets, reload on the move and clear five more. |
| 03 | Pick up the **Kozlov KVGA-12** shotgun. The macro checks the four markers on the minimap before firing. |
| 04 | Pick up the **Hillinger M306** rifle. Hold L2 and press L3 + R3 together for Focus. The macro uses the scope to clear eight targets and checks for any still standing. |
| 05 | Stay at the rifle table. Reload, turn south and shoot the three targets through the scope. |
| Finish | Follow the minimap to the gap by the END wall. Keep the camera still and steer towards the pink zone at normal running speed. |

Read the medal and time on the new **MAZE - INTERMEDIATE COMPLETE** screen. The macro stops there. If it stops early, check the screen before trying again. Use F9 or the STOP file to interrupt it. The public version has been tested offline only.
