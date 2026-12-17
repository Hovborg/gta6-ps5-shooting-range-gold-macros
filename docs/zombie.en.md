# Zombie Advanced

**English** · [Dansk](zombie.da.md) · [Macros](../README.md) · [Setup](setup.en.md) · [Agent](agent.en.md) · [Ranges](ranges.en.md#zombie)

Play as Lucia in the bay marked **5** and **6** at Rodgers Ranch. Select **Zombie → Advanced**, verify **CLASS ASSAULT RIFLE** and use the English HUD with an uncropped 1280 × 720 PsConnector feed. Gold requires **8000 points**. The archived run earned gold in the game. The public macro has only been tested offline. [Python macro](../arkiv/Zombie-Advanced/Guldrunde-9300/zombie/spil.py) · [Run log](../arkiv/Zombie-Advanced/Guldrunde-9300/log.json)

## Local references

Use the same camera, stick and HUD settings for calibration and playback. Save your own references under `lokalt/work/zombie_advanced/`.

| File | What it contains |
|---|---|
| `complete.png` | A full 1280 × 720 frame of **ZOMBIE - ADVANCED COMPLETE** with **Restart** available on **Cross**. |
| `north.png` | A 15 × 15 pixel crop centred on the minimap **N**. |
| `score.npz` | Templates for the score digits. |
| `clock.npz` | Templates for the countdown clock. |
| `multiplier.npz` | Templates for the score multiplier. |
| `backdrop.npz` | Edge templates for aligning the camera to the backdrop. |
| `targets.npz` | Silhouette templates for targets A–G, including the civilian marked E. |

## Build the local templates

Keep `complete.png` and `north.png` in the reference folder above. Put the following samples in `lokalt/zombie-samples/`. [zombie_refs.py](../zombie_refs.py) uses Python, OpenCV and NumPy offline.

1. Crop each score digit tightly as `score-0.png` through `score-9.png`. Save each countdown digit as a 10 × 18 crop named `clock-0.png` through `clock-9.png`.
2. Crop each multiplier at (1232, 554), 26 pixels wide and 22 high. Save them as `x1.png` through `x5.png`.
3. Hold **L2** and capture full 1280 × 720 PNGs looking left, centre and right. In `views.csv`, enter the pixel position of a landmark measured from the top left. Use the centre of the O in NO ENTRY with reference (870, 395) or the top left corner of the ambulance box with (1203, 372). Replace filenames and screen coordinates with your measurements. Keep the two reference numbers for the landmark.

```csv
file,x,y,ref_x,ref_y
centre.png,819,342,870,395
right.png,651,334,1203,372
```

4. In `targets.csv`, mark the centre of each face on a clear aimed frame. A wears a red jacket, B a helmet, C has grey hair, D wears a red cap, E is the civilian, F is the officer and G crawls. Pick a scale from [NAER](../arkiv/Zombie-Advanced/Guldrunde-9300/zombie/zfigur.py). Scale 1 corresponds to the middle row for A, B and F and the near row for the others. Smaller numbers match more distant targets.

```csv
file,x,y,type,scale
far.png,725,347,A,0.75
centre.png,667,352,B,1
far.png,669,341,C,0.51
cap.png,638,333,D,1
civilian.png,514,322,E,1
officer.png,624,342,F,1
crawler.png,778,456,G,1
```

5. Build the five packs. The tool checks all seven labelled faces and refuses to overwrite existing packs. If alignment fails, add more views of the same area. Use a separate capture for the start check.

```powershell
.\.venv\Scripts\python.exe zombie_refs.py lokalt/zombie-samples
```

## Check the starting screen

Save a separate capture of the same results screen at `lokalt/zombie-complete.png`. Run these commands from the project folder.

```powershell
.\.venv\Scripts\python.exe spil.py Zombie-Advanced --filer
.\.venv\Scripts\python.exe ai.py probe Zombie-Advanced lokalt/zombie-complete.png
```

Check that all required files are present. The offline probe should report `first_stick` as `right` with `x` set to `0.5`. It sends no controller input.

## Play one attempt

1. Leave **ZOMBIE - ADVANCED COMPLETE** visible with **Restart** available. Close the pause menu if it is open.
2. Use `Zombie-Advanced` in the [PS5 launcher command](setup.en.md#run-one-challenge-on-ps5) or the [agent workflow](agent.en.md#play-one-turn-at-a-time). Leave the controller idle while the macro runs one attempt.
3. Read the medal and score for the attempt on the new **ZOMBIE - ADVANCED COMPLETE** screen. If the macro stops early, inspect a fresh frame before sending more input.

The macro nudges the right stick horizontally to wake the camera and presses **Cross** once. It uses the minimap compass to face the range, holds **L2** and matches backdrop edges to line up the aim.

During the round it tracks silhouettes A–G at multiple scales and tries to hold fire when the civilian E blocks a target. It reads the score, multiplier and game clock, fires short bursts followed by single shots, and reloads in gaps. It stops sending input on the new **COMPLETE** screen.
