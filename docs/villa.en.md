# Griffin Villa Intermediate

**English** · [Dansk](villa.da.md) · [Macros](../README.md) · [Setup](setup.en.md#griffin-villa-intermediate) · [Agent](agent.en.md) · [Ranges](ranges.en.md#griffin-villa-intermediate)

Select **Griffin → Villa → Intermediate** at the range table as Lucia in GTA VI Story Mode on PS5. Use the rifle supplied by the challenge. Gold requires all 12 targets with **at least 50 seconds remaining**. Highlight **Restart Challenge** in the English pause menu. [Python macro](../arkiv/Griffin-Villa-Intermediate/Guldrunde-54-574/griffin_villa_intermediate/villa.py) · [Run log](../arkiv/Griffin-Villa-Intermediate/Guldrunde-54-574/log.json)

## Set up the capture

PsConnector sends DualSense input. OpenCV reads uncropped 1080p60 HDMI video from a Windows DirectShow capture device and scales it to 1280 × 720. Follow the [shared HDMI setup](setup.en.md#hdmi-capture-for-griffin-maze) and set `GTA6_CAPTURE_INDEX` in the same PowerShell terminal as the launcher.

Save your own full 1280 × 720 frames in `lokalt/work/griffin/villa/`.

| File | Capture |
|---|---|
| `restart.png` | **VILLA - INTERMEDIATE** pause menu with **Restart Challenge** highlighted. |
| `start.jpg` | Lucia behind the pink start line with **Cross the starting position** visible. |
| `complete.jpg` | **VILLA - INTERMEDIATE COMPLETE** from a finished attempt. |

Save the following PNG crops in the same folder. Dimensions are width × height in pixels, measured on the 1280 × 720 frame.

| Files | Crop |
|---|---|
| `arrow.png` | 29 × 21 centred on the red arrow over the first target. Use an aiming view with a dark background and the arrow centre 28 pixels above the head mark. |
| `t1.png`–`t4.png` | 41 × 43 for each of the first four targets. Centre the crop 30 pixels below the centre of its red arrow. |
| `t5.png`–`t9.png`, `t9-sun.png`, `t9-alt.png` | 37 × 37 centred on the head mark. Capture target 9 under three lighting conditions. |
| `t10.png` | 65 × 57 centred on the head of the target by the stairs. |
| `t11.png`, `t11-alt.png` | Window target. Centre the 47 × 65 crop 10 pixels right and 93 down from the arrow centre. For the 63 × 77 crop, use 14 pixels right and 113 down. |
| `t12.png` | 49 × 52 for the last target, centred 47 pixels straight below the arrow centre. |
| `north-alt.png` | 15 × 15 crop centred on an alternate **N** at the right edge of the minimap. |

Reuse `griffin/loop/hud.jpg`, `griffin/loop/north.jpg` and `griffin/loop/finish.jpg` from the [Maze Advanced reference list](maze-advanced.en.md#set-up-the-capture). Save a fresh image of the highlighted pause menu as `lokalt/villa-pause.png`. The offline probe should propose **Cross**.

```powershell
.\.venv\Scripts\python.exe spil.py Griffin-Villa-Intermediate --filer
.\.venv\Scripts\python.exe ai.py probe Griffin-Villa-Intermediate lokalt/villa-pause.png
```

For playback, use `Griffin-Villa-Intermediate` in the [PS5 launcher command](setup.en.md#run-one-challenge-on-ps5). The public macro has only been tested offline.

## Route and result

The macro presses Cross once and checks the start line before moving. It steers by the minimap and compass, holds L2 to aim and presses R2 after checking the target in the camera view. It runs one attempt without pausing or using Focus. Instant knockdowns add time to the clock.

| Targets | Route |
|---|---|
| 01–04 | Cross the pink line and clear the first group. |
| 05–09 | Run through the passage and clear the five targets in the next courtyard. |
| 10 | Go through the archway and shoot the target by the stairs. |
| 11–12 | Climb to the landing, shoot the window target, then turn left to the final target above the box. |

Read the medal and time remaining on **VILLA - INTERMEDIATE COMPLETE**. Stop with F9, Ctrl+C or the STOP file. If the macro stops early, inspect a fresh screen before any further input.
