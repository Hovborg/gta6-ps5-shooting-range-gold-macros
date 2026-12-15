# Griffin Loop Beginner

**English** · [Dansk](loop.da.md) · [Macros](../README.md) · [Setup](setup.en.md) · [Agent](agent.en.md)

Select **Griffin → Loop → Beginner** in Story Mode. Play as Lucia in blue with the English HUD at 1280 × 720. Gold requires **30 seconds or less**. Read **TIME** for this attempt. **BEST TIME** can belong to an earlier run.

## Capture the 11 reference frames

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

## Check the start

Save another frame of **Restart Challenge** as `lokalt/loop-pause.png`. From the project folder run

```powershell
python spil.py Griffin-Loop-Beginner --filer
.\.venv\Scripts\python.exe spil.py Griffin-Loop-Beginner --billede .\lokalt\loop-pause.png
python ai.py data Griffin-Loop-Beginner
```

The first command should report zero missing files. The second should propose **Cross** without sending input. If it fails, check the selected menu item, the start view and the two compass images. A successful menu check only verifies the opening.

## Run one attempt

Use the [launcher](setup.en.md) or the [agent](agent.en.md) with `Griffin-Loop-Beginner`. Leave **Restart Challenge** highlighted. The macro checks two fresh menu frames, presses Cross once and verifies the starting position. It stops sending input after the final leg. If it stops early, inspect the screen before restarting. **F9** or a `STOP` file in the project folder interrupts playback.

The [route](../arkiv/Griffin-Loop-Beginner/Guldrunde-29-595/griffin_loop/runde.py) follows **01 → 02 → 04 → 05 → 07 → finish**. The macro checks two minimap frames before departure. The north icon gives the camera heading. A pink marker pinned to the edge gives no distance, so the macro needs another position reading. At 04 it selects one of [five paths](../arkiv/Griffin-Loop-Beginner/Guldrunde-29-595/griffin_loop/afgang4.py). The archived attempt took `kort`, the short path.

The [log](../arkiv/Griffin-Loop-Beginner/Guldrunde-29-595/log.json) starts at Cross. `inputs` records button and stick changes between timed legs. In [AI.json](../AI.json), each leg's `start_ms` is measured from Cross and its `offset_ms` values are relative to that leg. The [movement files](../arkiv/Griffin-Loop-Beginner/Guldrunde-29-595/legs) use seconds. Use these measurements to compare attempts. Replaying a full log would skip the screen checks.

`source_sha256` identifies the game controller code at the time of the run. [SHA256SUMS](../SHA256SUMS) covers the public files.

The original run earned gold. The public version starts from the highlighted menu and leaves the result visible for inspection. It has only been tested offline. [Additional visual checks](../arkiv/Griffin-Loop-Beginner/Guldrunde-29-595/griffin_loop/syn.py) cover unusual camera angles and obstructions. If an optional image is missing, its match is disabled and the macro may stop earlier.
