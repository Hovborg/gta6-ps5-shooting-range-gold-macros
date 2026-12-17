# Zombie Master

**English** · [Dansk](zombie-master.da.md) · [Macros](../README.md) · [Setup](setup.en.md) · [Agent](agent.en.md) · [Ranges](ranges.en.md#zombie)

At Rodgers Ranch, play as Lucia between the **5** and **6** markers. Select **Zombie → Master** and check **CLASS SHOTGUN**. Gold requires **10000 points**. Use the English HUD and an uncropped 1280 × 720 PsConnector feed. The public macro has only been tested offline. [Python macro](../arkiv/Zombie-Master/Guldrunde-14825/zombie_master/master.py) · [Run log](../arkiv/Zombie-Master/Guldrunde-14825/log.json)

## Build the local templates

The shotgun has a wider view than the Advanced rifle. Keep the two calibrations separate. Python, OpenCV and NumPy build `score.npz`, `clock.npz`, `multiplier.npz`, `backdrop.npz` and `targets.npz` from your own images.

1. Save a full **ZOMBIE - MASTER COMPLETE** screenshot with **Restart** available as `complete.png`. Save a 15 × 15 crop centred on the minimap **N** as `north.png`. Put both files in `lokalt/work/zombie_master/`.
2. Save your samples in `lokalt/zombie-master-samples/`. Use the [same score, clock and multiplier crops as Advanced](zombie.en.md#build-the-local-templates). Capture full 1280 × 720 PNGs of the range while holding **L2** with the shotgun. Cover the left, centre and right.
3. Create `views.csv` in the samples folder. In each frame mark the centre of the O in NO ENTRY with reference (870, 395) or the top left corner of the ambulance box with (1203, 372). Replace filenames and screen coordinates with your measurements from the top left. Keep the two reference numbers for each landmark.

```csv
file,x,y,ref_x,ref_y
centre.png,801,363,870,395
right.png,865,336,1203,372
```

4. In `targets.csv` mark the centre of each face. Use one clear sample per type. A wears a red jacket, B a helmet, C has grey hair, D wears a red cap and F is the officer. H crawls behind the car and I appears by the crates. Choose a scale from [NAER](../arkiv/Zombie-Master/Guldrunde-14825/zombie_master/zfigur.py) for each type. Smaller values match more distant targets.

```csv
file,x,y,type,scale
jacket.png,655,357,A,1.06
helmet.png,825,359,B,1.06
grey.png,752,360,C,0.74
cap.png,733,364,D,0.97
officer.png,659,362,F,1.36
car.png,587,416,H,1.02
crates.png,729,440,I,1.01
```

5. Build the five local packs with [zombie_refs.py](../zombie_refs.py). It checks all seven samples and refuses to overwrite existing files. If a target is missing, choose a clearer frame or add a view with the same camera angle.

```powershell
.\.venv\Scripts\python.exe zombie_refs.py lokalt/zombie-master-samples --level Master
```

## Check the starting screen

Save a second screenshot of **ZOMBIE - MASTER COMPLETE** with **Restart** visible as `lokalt/zombie-master-complete.png`. Run these commands in the project folder.

```powershell
.\.venv\Scripts\python.exe spil.py Zombie-Master --filer
.\.venv\Scripts\python.exe ai.py probe Zombie-Master lokalt/zombie-master-complete.png
```

Check that all seven files are present. The offline probe should report `first_stick` as `right`, `x` as `0` and `y` as `1`. No input is sent.

## Play one attempt

Leave **ZOMBIE - MASTER COMPLETE** visible with **Restart** on **Cross**. Use `Zombie-Master` in the [PS5 launcher](setup.en.md#run-one-challenge-on-ps5) or [agent workflow](agent.en.md#play-one-turn-at-a-time). Leave the controller idle.

The right stick moves down for 1.6 seconds and up for 0.6 seconds to set the camera height. The macro checks the compass, presses **Cross** once and holds **L2**. It follows groups of targets, checks hidden positions such as the van roof and can aim between two close targets. It allows about 2.6 seconds for a reload.

Read the medal and score on the new **COMPLETE** screen. If the macro loses the view or stops early, check the screen before sending more input.
