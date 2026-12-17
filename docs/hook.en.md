# Griffin Hook Beginner

**English** · [Dansk](hook.da.md) · [Macros](../README.md) · [Setup](setup.en.md) · [Agent](agent.en.md) · [Ranges](ranges.en.md#griffin-hook-beginner)

Select **Griffin → Hook → Beginner** in GTA VI Story Mode on PS5. Play as Lucia with the English HUD and an uncropped 1280 × 720 PsConnector feed. Gold requires **25 seconds or less**. The archived run earned gold in-game. The public macro has only been tested offline. [Python macro](../arkiv/Griffin-Hook-Beginner/Guldrunde-20-201/griffin_hook/spil.py) · [Run log](../arkiv/Griffin-Hook-Beginner/Guldrunde-20-201/log.json)

## Reference images

Use the camera, stick and HUD settings you use for playback. Save the seven files below relative to the reference folder `lokalt/work`. Reuse the matching Loop images if you already have them.

| File | Capture |
|---|---|
| `griffin/hook/restart.png` | Full **HOOK - BEGINNER** pause frame with **Restart Challenge** highlighted. |
| `griffin/hook/complete.jpg` | Full **HOOK - BEGINNER COMPLETE** result frame. |
| `griffin/hook/l1.png` | 27 × 22 grayscale crop of the white **L1** pickup icon. Leave the weapon name outside the crop. |
| `griffin/loop/hud.jpg`, `griffin/loop/north.jpg`, `griffin/loop/finish.jpg` | Full frames of the active HUD and the two minimap **N** positions from the [Loop Beginner guide](loop.en.md#capture-the-11-reference-frames). |
| `griffin/loop/advanced-arrow.png` | 29 × 21 color crop centered on a red target arrow. |

From the project directory, use the Python environment created in [setup](setup.en.md#get-the-project).

```powershell
.\.venv\Scripts\python.exe spil.py Griffin-Hook-Beginner --filer
.\.venv\Scripts\python.exe spil.py Griffin-Hook-Beginner --billede lokalt/work/griffin/hook/restart.png
```

The image test should propose **Cross** without sending input.

## Play one attempt

1. Pause the challenge and highlight **Restart Challenge**.
2. Use `Griffin-Hook-Beginner` in the [PS5 launcher command](setup.en.md#run-one-challenge-on-ps5). The macro presses **Cross** once and checks the start position before moving.
3. Leave the controller alone during the attempt. The macro follows the route below without pausing or retrying.
4. Read the medal and time for this attempt on **HOOK - BEGINNER COMPLETE**. The macro leaves the screen visible. If it stops early, inspect a fresh frame. After a disconnect, check that the buttons and sticks are neutral before continuing.

| Station | Route |
|---|---|
| 01–02 | Pick up the **Fairview Kalinga .50** with **L1**. The pickup prompt says **Gil’s Kalinga .50 Pistol**. Pass through the opening and clear both sets of targets from the same position. |
| 03 | Run past the black wall to the **Hillinger M306**, labelled **M306 Rifle** at the table. Use its scope on the two cardboard targets and the wheel with five plates. |
| 04 | Follow the passage to the **Kozlov KVGA-12**, labelled **KVGA-12 Shotgun** at the table. Clear the four targets. |
| Finish | Go around the right end of the wall and cross the line by the red flag. |

The macro uses the compass and minimap to follow the route, the pickup icon to swap weapons and the target markers to aim. At 03 it aims ahead of the moving plate, recalculates the wheel's motion after each plate and checks whether any plate is still attached.

The archived input starts on **Map**. Use the launcher from **Restart Challenge** for playback.
