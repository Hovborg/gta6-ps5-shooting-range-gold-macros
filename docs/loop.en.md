# Griffin Loop

**English** · [Dansk](loop.da.md) · [Macros](../README.md) · [Setup](setup.en.md) · [Agent](agent.en.md)

[Beginner](#griffin-loop-beginner) · [Intermediate](#griffin-loop-intermediate) · [Advanced](#griffin-loop-advanced)

## Griffin Loop Beginner

Select **Griffin → Loop → Beginner** in Story Mode. Play as Lucia in blue with the English HUD at 1280 × 720. Gold requires **30 seconds or less**. Read **TIME** for this attempt. **BEST TIME** can belong to an earlier run.

### Capture the 11 reference frames

Save full frames from your own game in `lokalt/work/griffin/loop/`. Keep the same camera distance, stick settings and HUD scale throughout. Coordinates below are pixels from the top left. Use the coordinates to find matching frames in your recording. Save the full image without cropping or resizing it.

| File | What to capture |
|---|---|
| `restart.png` | Pause with **LOOP – BEGINNER** visible and **Restart Challenge** highlighted. |
| `start.jpg` | The first settled view after a restart. Lucia is between the partitions and the pink starting dot is at (155, 640). |
| `hud.jpg` | An active station with **Bullseyes** and **Penalties** at the lower right and the station prompt at the bottom. |
| `north.jpg` | The minimap **N** centred at (129, 547). |
| `finish.jpg` | The exit prompt after station 07 with **N** at (163, 702). |
| `01.jpg` and `01b.jpg` | At 01, centre the upper red field at (629, 267) for the first image. In the second, the right card fills the rectangle from (908, 178) to (986, 300). |
| `02.jpg` | Upper red field at (663, 295). |
| `04.jpg` | Upper red field at (525, 286) and chevron near (525, 218). |
| `05.jpg` | Upper red field at (886, 300). |
| `07.jpg` | Upper red field at (789, 291). |

### Check the start

Save another frame of **Restart Challenge** as `lokalt/loop-pause.png`. From the project folder run

```powershell
python spil.py Griffin-Loop-Beginner --filer
.\.venv\Scripts\python.exe spil.py Griffin-Loop-Beginner --billede .\lokalt\loop-pause.png
python ai.py data Griffin-Loop-Beginner
```

The first command should report zero missing files. The second should propose **Cross** without sending input. If it fails, check the selected menu item, the start view and the two compass images. A successful menu check only verifies the opening.

### Run one attempt

Use the [launcher](setup.en.md) or the [agent](agent.en.md) with `Griffin-Loop-Beginner`. Leave **Restart Challenge** highlighted. The macro checks two fresh menu frames, presses Cross once and verifies the starting position. It stops sending input after the final leg. If it stops early, inspect the screen before restarting. **F9** or a `STOP` file in the project folder interrupts playback.

The [route](../arkiv/Griffin-Loop-Beginner/Guldrunde-29-595/griffin_loop/runde.py) follows **01 → 02 → 04 → 05 → 07 → finish**. The macro checks two minimap frames before departure. The north icon gives the camera heading. A pink marker pinned to the edge gives no distance, so the macro needs another position reading. At 04 it selects one of [five paths](../arkiv/Griffin-Loop-Beginner/Guldrunde-29-595/griffin_loop/afgang4.py). The archived attempt took `kort`, the short path.

The [log](../arkiv/Griffin-Loop-Beginner/Guldrunde-29-595/log.json) starts at Cross. `inputs` records button and stick changes between timed legs. In [AI.json](../AI.json), each leg's `start_ms` is measured from Cross and its `offset_ms` values are relative to that leg. The [movement files](../arkiv/Griffin-Loop-Beginner/Guldrunde-29-595/legs) use seconds. Use these measurements to compare attempts. Replaying a full log would skip the screen checks.

`source_sha256` identifies the game controller code at the time of the run. [SHA256SUMS](../SHA256SUMS) covers the public files.

The original run earned gold. The public version starts from the highlighted menu and leaves the result visible for inspection. It has only been tested offline. [Additional visual checks](../arkiv/Griffin-Loop-Beginner/Guldrunde-29-595/griffin_loop/syn.py) cover unusual camera angles and obstructions. If an optional image is missing, its match is disabled and the macro may stop earlier.

## Griffin Loop Intermediate

Select **Griffin → Loop → Intermediate** in Story Mode. Play as Lucia in blue with the English HUD at 1280 × 720. Gold requires **40 seconds or less**.

### Capture the Intermediate references

Save uncropped frames in `lokalt/work/griffin/loop/` and keep the same camera distance, stick settings and HUD scale. Reuse the nine shared Beginner frames, leaving `restart.png` and `start.jpg` for Beginner. Add the fourteen required frames below for a total of 23. The coordinates refer to the full frame, measured from the top left.

| File | What to capture |
|---|---|
| `intermediate-restart.png` | Pause in **LOOP – INTERMEDIATE** with **Restart Challenge** highlighted. |
| `intermediate-start.jpg` | The daylight starting view with Lucia in blue, the pink dot at (159, 640) and the minimap **N** at (61, 547). |
| `intermediate-retry.jpg` | The starting view after a restart with **N** at (35, 547). |
| `intermediate-field.jpg` | The field at station 01 covering x 576–638 and y 184–262. |
| `intermediate-board.jpg` | The field at station 02 covering x 700–756 and y 271–349. |
| `intermediate-side.jpg` | The visible left part of the obscured field at station 07 covering x 594–632 and y 318–393. |
| `intermediate-0.jpg` through `intermediate-7.jpg` | At station 01, one frame per **Bullseyes** count from 0 to 7, with the digit at x 1238–1247 and y 568–584. |
| `intermediate-night.jpg` | Optional starting view at night. |

### Check and run Intermediate

Save a frame of the highlighted **Restart Challenge** menu as `lokalt/loop-intermediate-pause.png`. Run these commands from the project folder.

```powershell
python spil.py Griffin-Loop-Intermediate --filer
.\.venv\Scripts\python.exe spil.py Griffin-Loop-Intermediate --billede .\lokalt\loop-intermediate-pause.png
python ai.py data Griffin-Loop-Intermediate
```

The image test should propose **Cross** without sending input. For one live attempt, leave **Restart Challenge** highlighted and use the [launcher](setup.en.md#run-one-challenge-on-ps5) or [agent](agent.en.md#play-one-turn-at-a-time) with `Griffin-Loop-Intermediate`. The macro checks two fresh menu frames before pressing Cross and verifies the starting view. It can wait at the start for Focus to recharge.

The macro stops sending input after the finish. Any pause or retry is manual. Use **F9** or a `STOP` file in the project folder to interrupt playback. If the macro stops early, inspect a fresh screen before sending input again.

At 01 the [wheel routine](../arkiv/Griffin-Loop-Intermediate/Guldrunde-37-527/griffin_loop/hjul.py) checks the Bullseyes counter before activating Focus. The [route](../arkiv/Griffin-Loop-Intermediate/Guldrunde-37-527/griffin_loop/poster.py) checks the minimap before leaving each station. The recorded run took `dyb4` from 03 and `midt-bue` from 04. Extra steps at 05 and 07 are in `inputs`. The two `frame_pose` readings at each of 03 and 05 were measured offline from saved frames.

The seven timed legs followed **01 → 02 → 03 → 04 → 05 → 07 → finish**. The [movement files](../arkiv/Griffin-Loop-Intermediate/Guldrunde-37-527/legs) use seconds. [AI.json](../AI.json) exposes observations from the [log](../arkiv/Griffin-Loop-Intermediate/Guldrunde-37-527/log.json) in `runs` and button and stick changes in `inputs`. Event and input timestamps and each leg's `start_ms` are measured in milliseconds relative to the first leg. Each `offset_ms` is relative to the start of its own leg. Use the records to compare attempts and let the macro check the live screen during playback.

Read the medal and **TIME** from the results screen after the finish. **BEST TIME** can belong to a prior attempt. Live playback of the public version from the highlighted menu remains unverified.

## Griffin Loop Advanced

Select **Griffin → Loop → Advanced** in PS5 Story Mode as Lucia in blue. Set the game language to English and use an uncropped 1280 × 720 feed. Pause with **Restart Challenge** highlighted. Follow the [Advanced setup](setup.en.md#griffin-loop-advanced) before playing.

### Route and weapons

The route has 32 targets across seven stations. The game deducts 0.5 seconds for each bullseye and adds 5 seconds for each penalty.

| Station | In-game weapon | Targets |
|---|---|---:|
| 01 | Tactical Rifle with scope | 9 |
| 02 | Pistol pickup | 5 |
| 03 | Pistol | 1 |
| 04 | Pistol | 5 |
| 05 | Shotgun pickup | 5 |
| 06 | Shotgun | 1 |
| 07 | Shotgun | 6 |

At 01 the macro tracks the rotating wheel through the scope. It lines up the camera with the compass, then plays a [2.798-second sequence](../arkiv/Griffin-Loop-Advanced/Guldrunde-36-161/griffin_loop/til-2.json) to reach the pistol table.

From 03 to the finish, [the route code](../arkiv/Griffin-Loop-Advanced/Guldrunde-36-161/griffin_loop/vej.py) reads the compass and the pink and red dots on the minimap. It estimates Lucia’s position between frames and adjusts both sticks as she runs. Camera movements use steps of 1/29.97 second.

At 03–07 the macro matches each arrow to a target on the minimap. It waits for the aim to settle and checks the red center. At 05 it uses L2 to slow down and waits for the shotgun prompt before pressing L1.

Watch the approach to the pistol table at 02. Picking up the pistol from slightly farther away can incur five penalties, adding 25 seconds. If the route goes off course here, stop and check the screen before starting another attempt.

Gold requires **45 seconds or less**. Read the medal and time directly on the **COMPLETE** screen for the current attempt. [Run log](../arkiv/Griffin-Loop-Advanced/Guldrunde-36-161/log.json)
