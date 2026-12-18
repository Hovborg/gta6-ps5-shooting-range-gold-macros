# Griffin Compound Intermediate

**English** · [Dansk](compound.da.md) · [Macros](../README.md) · [Setup](setup.en.md) · [Agent](agent.en.md) · [Ranges](ranges.en.md#griffin-compound-intermediate) · [Compound Advanced](compound-advanced.en.md)

Select **Griffin → Compound → Intermediate** at the range table as Lucia in GTA VI Story Mode on PS5. Gold requires **60 seconds or less**. Stay behind the initial start line until Focus is full. Pause with **Map** highlighted in the English menu. The [macro](../arkiv/Griffin-Compound-Intermediate/Guldrunde-56-142/griffin_compound/compound.py) resumes with Options. [Run log](../arkiv/Griffin-Compound-Intermediate/Guldrunde-56-142/log.json)

## Set up the capture

Follow the [shared HDMI setup](setup.en.md#hdmi-capture-for-griffin-maze). Save full, uncropped 1280 × 720 frames under `lokalt/work` for the five Compound files below. The macro takes its target crops from those frames.

| File | Capture |
|---|---|
| `griffin/compound-intermediate/map.png` | Full **COMPOUND - INTERMEDIATE** pause menu with **Map** highlighted. |
| `griffin/compound-intermediate/complete.jpg` | Full **COMPOUND - INTERMEDIATE COMPLETE** screen with the title and result visible. |
| `griffin/compound-intermediate/finish.jpg` | Frame before the exit with **Reach the finish**, **Bullseyes**, **Penalties** and the pink finish marker on the minimap. Take it after the red target markers disappear. |
| `griffin/compound-intermediate/targets.png` | First pistol pair while aiming, with the left target's head centred near (553, 97) and the right target's head near (844, 182). |
| `griffin/compound-intermediate/stairs.png` | Pair in the upper doorway after the stairs, with the head of the left target near (342, 304). |

Reuse `griffin/loop/hud.jpg`, `griffin/loop/north.jpg`, `griffin/loop/finish.jpg` and `griffin/loop/advanced-arrow.png` from the [Maze Advanced reference list](maze-advanced.en.md#set-up-the-capture). Save a fresh image of the paused start as `lokalt/compound-pause.png`.

```powershell
.\.venv\Scripts\python.exe spil.py Griffin-Compound-Intermediate --filer
.\.venv\Scripts\python.exe ai.py probe Griffin-Compound-Intermediate lokalt/compound-pause.png
.\.venv\Scripts\python.exe ai.py data Griffin-Compound-Intermediate
```

The probe should return **Options**. For playback, follow the [PS5 setup](setup.en.md#run-one-challenge-on-ps5) and set `GTA6_CAPTURE_INDEX` in the same terminal as the launcher.

```powershell
$clientPath = (Read-Host "psconnector.py").Trim().Trim('"')
.\.venv\Scripts\python.exe spil.py Griffin-Compound-Intermediate --live "$clientPath"
```

## Route

The [route](../arkiv/Griffin-Compound-Intermediate/Guldrunde-56-142/griffin_compound/route.py) combines minimap waypoints and compass turns with timed steps through the corridors. The [aiming code](../arkiv/Griffin-Compound-Intermediate/Guldrunde-56-142/griffin_compound/aim.py) matches each red minimap marker to an arrow or target shape. It adjusts for distance and recoil, then checks fresh frames before the next shot.

The log covers one attempt with a pause after the last pair. The two input lists have separate clocks. The public macro checks the exit prompt directly and continues without that pause. Continuous playback has only been tested offline.

| Stations | Weapon and action |
|---|---|
| 01–02 | Pick up **Gil's Kalinga .50 Pistol**, called **Fairview Kalinga .50** in the objective. Shoot the first pair and turn right to the window group. The macro can use Focus at 02. |
| 03–07 | Pick up the **Duke 556 Assault Rifle**. Clear the group by the table, go upstairs and clear the doorway and railing groups. Continue through the corridor to the last rifle pair. The macro can use Focus at 06. |
| 08–10 | Pick up the **Moreland 850 Shotgun**. Clear the overlapping targets at the railing, the single target around the corner and the final pair. The macro can use Focus at 10. |
| Finish | Once the final targets are gone and **Reach the finish** is confirmed, follow the pink marker to the exit by the stairs. The macro stops if it cannot verify that the course is clear. |

Read the medal and time on the new **COMPOUND - INTERMEDIATE COMPLETE** screen. Use F9, Ctrl+C or the STOP file to interrupt the macro. If it stops early, inspect a fresh image before sending more input.
