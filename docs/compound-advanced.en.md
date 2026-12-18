# Griffin Compound Advanced

**English** · [Dansk](compound-advanced.da.md) · [Macros](../README.md) · [Setup](setup.en.md) · [Agent](agent.en.md) · [Ranges](ranges.en.md#griffin-compound-advanced) · [Compound Intermediate](compound.en.md) · [Compound Master](compound-master.en.md)

Select **Griffin → Compound → Advanced** at the range table as Lucia in GTA VI Story Mode on PS5. Gold requires **45 seconds or less**. Leave **Restart Challenge** highlighted in the English pause menu. The macro presses Cross once and waits behind the start line for full Focus. [Python macro](../arkiv/Griffin-Compound-Advanced/Guldrunde-41-320/griffin_compound_advanced/compound.py) · [Run log](../arkiv/Griffin-Compound-Advanced/Guldrunde-41-320/log.json)

## Set up the capture

PsConnector sends DualSense input. Python 3.14 and OpenCV read uncropped 1080p60 HDMI video from a Windows DirectShow capture device and scale it to 1280 × 720. Follow the [shared HDMI setup](setup.en.md#hdmi-capture-for-griffin-maze) and set `GTA6_CAPTURE_INDEX` in the same PowerShell terminal as the launcher.

Save your own full 1280 × 720 frames under `lokalt/work`. The macro crops the targets from the reference frame.

| File | Capture |
|---|---|
| `griffin/compound-advanced/restart.png` | **COMPOUND - ADVANCED** pause menu with **Restart Challenge** highlighted. |
| `griffin/compound-advanced/complete.jpg` | **COMPOUND - ADVANCED COMPLETE** screen from any completed attempt. |
| `griffin/compound-advanced/targets.png` | The first two pistol targets while aiming. Centre the left forehead at (608, 65) and the right at (912, 108). The macro takes an 85 × 91 pixel crop around each face. |

Reuse `griffin/loop/hud.jpg`, `griffin/loop/north.jpg`, `griffin/loop/finish.jpg` and `griffin/loop/advanced-arrow.png` from the [Maze Advanced reference list](maze-advanced.en.md#set-up-the-capture). Save a fresh image of the highlighted pause menu as `lokalt/compound-advanced-pause.png`. The offline probe should propose **Cross**.

```powershell
.\.venv\Scripts\python.exe spil.py Griffin-Compound-Advanced --filer
.\.venv\Scripts\python.exe ai.py probe Griffin-Compound-Advanced lokalt/compound-advanced-pause.png
```

For playback, use `Griffin-Compound-Advanced` in the [PS5 launcher command](setup.en.md#run-one-challenge-on-ps5). The public macro has only been tested offline.

## Route and controls

The macro steers by the minimap and compass, picks up weapons with L1 and holds L2 to aim. It uses the arrow to locate a target and the forehead image to line up the shot. If the reticle covers the ring, it can reuse a recent measurement from that same target. It presses R2 and corrects for recoil before the next shot.

| Stations | Weapon and action |
|---|---|
| 01–04 | **Duke 1922** pistol. Clear the first pair and the three targets by the window, then take the two single targets at separate stations. |
| 05–06 | **Duke 556 Assault Rifle**. Clear three targets at 05 and five at 06. |
| 07–09 | **Kozlov KVGA-12** shotgun. Clear the pair at 07 and the single target at 08. At 09, the macro goes up the stairs and presses L3 + R3 while aiming to use Focus on the final three targets. |
| Finish | Follow the pink finish marker once the minimap shows no red targets. The macro then checks for **COMPOUND - ADVANCED COMPLETE**. |

Read the medal and time on the new results screen. Use F9, Ctrl+C or the STOP file to stop the macro. If it stops early, inspect a fresh screen before any further input.
