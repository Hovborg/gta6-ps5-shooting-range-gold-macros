# Griffin Compound Master

**English** · [Dansk](compound-master.da.md) · [Macros](../README.md) · [Setup](setup.en.md) · [Agent](agent.en.md) · [Ranges](ranges.en.md#griffin-compound-master) · [Compound Advanced](compound-advanced.en.md)

Select **Griffin → Compound → Master** at the range table as Lucia in GTA VI Story Mode on PS5. Gold requires **55 seconds or less**. Stay where the challenge places Lucia behind the start line. Centre the pink doorway with the stairs to its right, then pause with **Map** highlighted in the English menu. The macro presses Options once, checks the start marker and compass heading, and waits for full Focus before entering. [Python macro](../arkiv/Griffin-Compound-Master/Guldrunde-54-953/griffin_compound_master/compound.py) · [Run log](../arkiv/Griffin-Compound-Master/Guldrunde-54-953/log.json)

## Set up the capture

PsConnector sends DualSense input. Python 3.14 and OpenCV read uncropped 1080p60 HDMI video from a Windows DirectShow capture device and scale it to 1280 × 720. Follow the [shared HDMI setup](setup.en.md#hdmi-capture-for-griffin-maze) and set `GTA6_CAPTURE_INDEX` in the same PowerShell terminal as the launcher.

Save your own full 1280 × 720 frames under `lokalt/work`. Reuse `griffin/loop/hud.jpg`, `griffin/loop/north.jpg`, `griffin/loop/finish.jpg` and `griffin/loop/advanced-arrow.png` from the [Maze Advanced reference list](maze-advanced.en.md#set-up-the-capture).

| File | Capture |
|---|---|
| `griffin/compound-master/map.png` | English **COMPOUND - MASTER** pause menu with **Map** highlighted. |
| `griffin/compound-master/complete.jpg` | **COMPOUND - MASTER COMPLETE** with the title, medal and time visible. |

Save the following individual PNG crops under `lokalt/work/griffin/compound-master`. Use the 1280 × 720 aiming view and keep the forehead scoring mark centred horizontally, 1–3 pixels above the centre of each crop. Move the reticle off the scoring mark before capturing and use an unobstructed view. Colour and greyscale crops both work.

| Crop size (width × height) | Files and source |
|---|---|
| 85 × 91 | `baand.png` and `ring.png`. Crop the left and right targets from your [Compound Advanced](compound-advanced.en.md#set-up-the-capture) `targets.png`, centred at (608, 68) and (912, 111). |
| 45 × 45 | `r1.png`, `r3.png`, `r5.png` and `r6.png` from rifle silhouettes at station 01. Use different visible targets or angles. `b3.png` is the knife silhouette in shadow at the same station. |
| 67 × 67 | `r2.png` and `b4.png`, a larger rifle silhouette and a larger knife silhouette at station 01. |
| 47 × 47 and 69 × 69 | `b1.png` and `b2.png`, respectively. Use a smaller and a larger knife silhouette at station 01. |
| 63 × 63 | `r4.png` and `b5.png`, rifle and knife silhouettes in shadow at station 01. |
| 53 × 53 and 39 × 39 | `r7.png` and `r8.png`, respectively. Use different views of the rifle silhouettes at station 01 and keep bright background out of the crop. |
| 37 × 37 | `sol.png`, the sunlit forehead of the rifle silhouette at roof station 07 while Focus is active. |

Save a fresh image of the highlighted pause menu as `lokalt/compound-master-pause.png`. The offline probe should propose **Options**.

```powershell
.\.venv\Scripts\python.exe spil.py Griffin-Compound-Master --filer
.\.venv\Scripts\python.exe ai.py probe Griffin-Compound-Master lokalt/compound-master-pause.png
```

For playback, use `Griffin-Compound-Master` in the [PS5 launcher command](setup.en.md#run-one-challenge-on-ps5). The public version, including DirectShow capture handling, has only been checked offline.

## Route and controls

The macro follows minimap markers and corrects the camera by the compass. It picks up weapons with L1, checks the red target markers at each group and holds L2 to aim. The macro checks the forehead mark before pressing R2 and compensates for recoil between shots. If the reticle covers the mark, it can reuse the same target’s arrow offset for up to 0.72 seconds.

| Station | Weapon and action |
|---|---|
| 01 | **Duke 1922** pistol. Clear five targets by the window. |
| 02 | Keep the pistol for the pair by the sandbags. |
| 03 | **Kozlov KVGA-12** shotgun. Clear the first pair near the weapon table. |
| 04 | Climb the first staircase and clear three low targets by the window with the shotgun. |
| 05 | Climb the second staircase and pick up the **Duke 556** rifle. Clear two targets below the railing. |
| 06 | Clear the second pair with the rifle. |
| 07 | Continue to the roof. The macro presses L3 + R3 while aiming and clears four targets in Focus. |
| Finish | Once the red target markers clear, go around the barrel and down to the pink finish zone. The macro checks for **COMPOUND - MASTER COMPLETE**. |

Read the medal and time on the new results screen. Stop with F9, Ctrl+C or the STOP file. If the macro stops early, inspect a fresh screen before any further input.
