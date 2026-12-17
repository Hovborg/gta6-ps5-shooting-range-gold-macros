# Saloon Advanced

**English** · [Dansk](saloon.da.md) · [Macros](../README.md) · [Setup](setup.en.md) · [Agent](agent.en.md) · [Ranges](ranges.en.md#saloon)

Play as Lucia in the Saloon bay marked **3** and **4** at Rodgers Ranch. Select **Advanced**, verify **CLASS REVOLVER** and use the English HUD with an uncropped 1280 × 720 PsConnector feed. Gold requires **6500 points**. The public macro has only been tested offline. [Python macro](../arkiv/Saloon-Advanced/Guldrunde-6650/saloon/spil.py) · [Run log](../arkiv/Saloon-Advanced/Guldrunde-6650/log.json)

## Local references

Use the same camera, stick and HUD settings for calibration and playback. Save your own references under `lokalt/work/saloon_advanced/`.

| File | What it contains |
|---|---|
| `complete.png` | A full 1280 × 720 frame of **SALOON - ADVANCED COMPLETE** with **Restart** available on **Cross**. |
| `north.png` | A 15 × 15 crop centred on the minimap **N**, in colour or greyscale. |
| `salo_facade.npz` | Edge templates for matching the Saloon storefront and aligning the camera. |
| `salo_kant.npz` | Edge templates for stationary and moving targets and for empty slots. |
| `patroner.npz` | Templates for the Revolver ammo display. |
| `salo_tal.npz` | Templates for the ten score digits. |
| `spilur.npz` | Templates for the in-game countdown clock. |

## Build the local templates

Use [saloon_refs.py](../saloon_refs.py) if you have no template packs. It runs offline with Python, OpenCV and NumPy. Keep `complete.png` and `north.png` in the reference folder above. Crop **N** where no other map icon covers it.

1. Save your samples in `lokalt/saloon-samples/`. For each digit 0–9, crop a single white score digit tightly as `score-0.png` through `score-9.png`. Save a 10 × 18 crop of each white clock digit as `clock-0.png` through `clock-9.png`.
2. From frames showing 0–6 rounds, crop the 22 × 22 ammo number at pixel (1218, 18). Save each crop as `ammo-0.png` through `ammo-6.png`.
3. Capture each target before firing and each empty fixed slot during the countdown. Save full 1280 × 720 PNGs from the aimed view. Keep the face clear of the crosshair. You can use several attempts.
4. Create `slots.csv` in the samples folder. Enter the filename and the centre of the face in pixels from the top left. For an empty slot, mark where the face would be. Use your own coordinates in place of the examples below.

```csv
slot,file,x,y
T0,first.png,651,334
empty-T0,empty.png,643,342
b3,moving.png,685,342
```

Include one row per fixed slot and another with the `empty-` prefix for each. The numbers follow the target order in [SPOR](../arkiv/Saloon-Advanced/Guldrunde-6650/saloon/runde.py), starting at zero. Some slots appear twice.

| Type | Labels |
|---|---|
| Fixed | `T0 T1 T2 T4 T5 T6 T8 T11 T13 T15` |
| Moving | `b3 b7 b10 b12 b14 b16` |

```powershell
.\.venv\Scripts\python.exe saloon_refs.py lokalt/saloon-samples
```

The builder uses the fixed slots to align the moving targets. If alignment fails, add more empty views under distinct filenames and repeat the corresponding `empty-` rows. The builder leaves existing packs untouched. Use a fresh `--data` folder for a second calibration. Copy your two PNG references into its `saloon_advanced` subfolder first.

## Check the starting screen

From the project directory, list the requirements and test a screenshot offline. Use a separate capture of the same results screen at `lokalt/saloon-complete.png`.

```powershell
.\.venv\Scripts\python.exe spil.py Saloon-Advanced --filer
.\.venv\Scripts\python.exe spil.py Saloon-Advanced --billede lokalt/saloon-complete.png
```

The image test should propose a horizontal right-stick movement at 0.5. During playback the macro turns the camera before pressing **Cross**.

## Play one attempt

1. Leave **SALOON - ADVANCED COMPLETE** visible with **Restart** available. Close the pause menu if it covers the result.
2. Use `Saloon-Advanced` in the [PS5 launcher command](setup.en.md#run-one-challenge-on-ps5). Leave the controller idle while the macro restarts once and plays the round.
3. Read the medal and score for this attempt on the new **SALOON - ADVANCED COMPLETE** screen. If the macro stops early, inspect a fresh frame before sending more input.

The macro holds **L2** to aim and measures empty target slots during the countdown. It matches storefront edges to align the camera, aims ahead of moving targets and reads the in-game clock. After each shot it reads the score and ammo count to identify hits and track the multiplier. From the third target onward it uses **L3 + R3** during a reload when a target is visible and there is enough Focus. It stops on the new **COMPLETE** screen. Read the medal there.
