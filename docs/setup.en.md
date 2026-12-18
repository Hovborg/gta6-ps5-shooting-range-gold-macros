# Windows setup

**English** · [Dansk](opsaetning.md) · [Macros](../README.md) · [Ranges](ranges.en.md)

Install Python 3.14. Live playback also requires a PS5 running GTA VI, PsConnector and your own reference images. The macros expect uncropped 1280 × 720 frames.

## Get the project

```powershell
git clone https://github.com/Hovborg/gta6-ps5-shooting-range-gold-macros.git
cd gta6-ps5-shooting-range-gold-macros
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

You can also select **Code → Download ZIP** on GitHub. Extract the archive and run the last two commands from the project directory.

Run the remaining commands in PowerShell from the folder containing `spil.py`. Create the local data folder once.

```powershell
New-Item -ItemType Directory -Force .\lokalt\work | Out-Null
```

## Try it without a PS5

```powershell
python baner.py tjek
python baner.py vis Cops-Master
python baner.py trin 6
python spil.py Zombie-Beginner --filer
```

The commands use Danish names. `tjek` checks the archive. `vis` locates the source and log. `trin` shows one Saloon step. `--filer` lists local references for a challenge. The word `mangler` means a file is missing.

Save a 1280 × 720 screenshot of a points challenge as `lokalt/point.png`. Keep the entire score panel visible. You can read the score before building the reference library.

```powershell
.\.venv\Scripts\python.exe baner.py aflaes .\lokalt\point.png
```

A question mark indicates an uncertain reading. Medal menus and Market finish times use different layouts.

## Calibration

The paths printed by `--filer` are relative to `lokalt/work`. If you already keep your references elsewhere, pass that folder to `spil.py` with `--data`. Keep images, profiles and registration details out of Git. Do not create a folder named `work` directly in the repository root.

| Subdirectory | Contents |
|---|---|
| `timing_live/` | Menus, score panels, targets and range scenes. Follow the paths listed by `--filer`. |
| `ranch/` | Market scenes and timers, Saloon menus and counter digits. |
| `fruitclock/` | Locally generated Market timer and medal references. |
| `griffin/loop/` | Local reference images for Griffin Loop Beginner, Intermediate and Advanced. |
| `griffin/hook/` | Pause, completion and pickup references for Griffin Hook Beginner. |
| `griffin/maze/` | Pause and completion references for Griffin Maze Intermediate. Also uses four shared Loop references. |
| `griffin/maze-advanced/` | Pause and completion references for Griffin Maze Advanced. Uses the same four shared Loop references as Intermediate. |
| `griffin/maze-master/` | Pause and completion references for Griffin Maze Master. Uses the same four shared Loop references as Advanced. |
| `griffin/compound-intermediate/` | Pause, completion, finish objective and target references for Griffin Compound Intermediate. Also uses four shared Loop references. |
| `griffin/compound-advanced/` | Restart, completion and first pistol pair references for Griffin Compound Advanced. Also uses four shared Loop references. |
| `griffin/compound-master/` | Pause, completion and 16 scoring-area crops. Also uses four shared Loop references. |
| `griffin/villa/` | Start, restart and completion frames, target and arrow crops, and an alternate compass N. Also uses three shared Loop references. |
| `zombie_advanced/` | Results screen, compass, HUD and target references for Zombie Advanced. |
| `zombie_master/` | Results screen, compass, HUD and target references for Zombie Master. |

### Griffin Loop Beginner

Select **Griffin Loop Beginner** as Lucia in blue. Set the game language to English and use an uncropped 720p feed. Verify the difficulty, then pause in the challenge with **Restart Challenge** highlighted.

Use the [Loop guide](loop.en.md) to capture your own reference images in `lokalt/work/griffin/loop/`. From the project folder, list the expected files and test an image of the highlighted menu saved as `lokalt/loop-pause.png`.

```powershell
python spil.py Griffin-Loop-Beginner --filer
.\.venv\Scripts\python.exe spil.py Griffin-Loop-Beginner --billede .\lokalt\loop-pause.png
```

The expected first button is **Cross**. The image test sends no input. For live playback, keep **Restart Challenge** highlighted and play one round. Read the medal and **TIME** from the results screen after the finish. The macro leaves the next restart to you.

### Griffin Loop Intermediate

Select **Griffin → Loop → Intermediate** in Story Mode as Lucia in blue. Set the game language to English and use an uncropped 1280 × 720 feed. Pause in the challenge and highlight **Restart Challenge**. Follow the [Intermediate guide](loop.en.md#griffin-loop-intermediate) to capture the reference images. Save a frame of the highlighted menu as `lokalt/loop-intermediate-pause.png` and check it offline.

```powershell
python spil.py Griffin-Loop-Intermediate --filer
.\.venv\Scripts\python.exe spil.py Griffin-Loop-Intermediate --billede .\lokalt\loop-intermediate-pause.png
```

The expected first button is **Cross**. Keep **Restart Challenge** highlighted when launching one live attempt. Read the medal and **TIME** after the macro stops at the finish.

### Griffin Loop Advanced

Select **Griffin → Loop → Advanced** in PS5 Story Mode as Lucia in blue. Use the English HUD at 1280 × 720 with the same camera, stick and HUD settings as when you capture your references. Save the following in `lokalt/work/griffin/loop/`.

| File | What to capture |
|---|---|
| `advanced-restart.png` | Full pause screen with **LOOP - ADVANCED** visible and **Restart Challenge** highlighted. |
| `advanced-start.jpg` | Full frame of Lucia standing at the start after a restart. |
| `advanced-complete.jpg` | Full frame of the **LOOP - ADVANCED COMPLETE** screen. |
| `hud.jpg`, `north.jpg`, `finish.jpg` | Full frames of the active HUD and the two minimap **N** positions from the [Beginner reference guide](loop.en.md#capture-the-11-reference-frames). Reuse them if already captured. |
| `advanced-arrow.png` | 29 × 21 color crop centered on a red target arrow. |
| `advanced-shotgun.png` | 91 × 24 color crop tightly framing the white shotgun pickup prompt at 05. |

Keep the full frames uncropped and save the two PNG crops at their original pixel scale. Installing the project requirements also installs SciPy for Advanced. Playback requires no FFmpeg.

```powershell
python spil.py Griffin-Loop-Advanced --filer
.\.venv\Scripts\python.exe spil.py Griffin-Loop-Advanced --billede .\lokalt\work\griffin\loop\advanced-restart.png
```

The image test should propose **Cross** without sending input. For live playback, keep **Restart Challenge** highlighted and use `Griffin-Loop-Advanced` in the [launcher command](#run-one-challenge-on-ps5). The macro checks two fresh menu frames before pressing Cross and checks the start position twice. It runs one attempt and leaves **COMPLETE** visible. The portable adaptation has only been tested offline.

### Griffin 3-Point

Run `python spil.py Griffin-3-Point-Beginner --filer`, `python spil.py Griffin-3-Point-Intermediate --filer` or `python spil.py Griffin-3-Point-Advanced --filer`. Save your screenshots under `timing_live/`. Add `.png` to each filename below.

| Folder or file | What to capture |
|---|---|
| `naarHunting/065518_GStart` | Active timer. |
| `065607_gPointPlay/wait14`, `065907_gPointPlay/end` | Pink start marker and entry prompt. |
| `065646_gPointPlay/go`, `065707_gPointPlay/table6` | Station 01 prompt and active group. |
| `070300_gPointPlay/end`, `070527_gPointPlay/end`, `070824_gPointPlay/end` | Prompts for station 02, station 03 and the finish marker, in order. |
| `070855_gPointPlay/result`, `zaPauseEnd1` | Results with retry visible, then the pause overlay. |

For **Beginner**, capture the challenge menu, pause and highlighted restart as `naarHunting/065454_GBegMenu`, `naarHunting/065523_GPause` and `naarHunting/065534_GRestart`.

For **Intermediate**, use `naarHunting/065452_GIntMenu`, `072158_gPointPlay/pause` and `naarHunting/072231_GISelect` for the menu, pause and highlighted restart. Save the Intermediate results screen as `072323_gPointPlay/end`.

For **Beginner and Intermediate**, save a plate as `071511_gPointPlay/a1` in the image region used by `sprites()` (columns 617–662, rows 294–367).

For **Advanced**, add these references to the shared images in the table above.

| File | What to capture |
|---|---|
| `073220_gPointPlay/pause`, `naarHunting/073309_GARestart` | Advanced pause and **Restart Challenge** highlighted. |
| `073220_gPointPlay/t1_a1` | Station 01 with target regions centred at (511, 309) and (640, 361). |
| `074419_gPointPlay/there3_0`, `075159_gPointPlay/there3_0` | Station 03 prompt. |
| `073922_gPointPlay/end` | Advanced results screen. |

Select Advanced with **Restart Challenge** highlighted. The macro waits for full Focus at the start marker. At station 03, it switches to the R3 view if needed and activates Focus. You may need to adjust stick sensitivity. The recording used custom settings without saving their values.

Test the highlighted restart menu with `--billede` before playback. Check the [run logs](ranges.en.md#griffin-3-point) for station changes.

### Griffin Hook Beginner

Select **Griffin → Hook → Beginner** in PS5 Story Mode as Lucia. Use the English HUD and an uncropped 1280 × 720 Remote Play feed. Pause in the challenge and highlight **Restart Challenge**. Follow the [Hook guide](hook.en.md#reference-images) to capture the reference images and test the menu offline. For playback, use `Griffin-Hook-Beginner` in the [launcher command](#run-one-challenge-on-ps5).

### Griffin Maze Intermediate

Select **Griffin → Maze → Intermediate** in PS5 Story Mode as Lucia. Use the English HUD and an uncropped 1280 × 720 Remote Play feed. Pause in the challenge and highlight **Restart Challenge**. Follow the [Maze guide](maze.en.md) to capture your own reference images and test the menu offline. For playback, use `Griffin-Maze-Intermediate` in the [launcher command](#run-one-challenge-on-ps5).

### HDMI capture for Griffin Maze

Maze Advanced, Maze Master, Compound Intermediate, Compound Advanced, Compound Master and Villa Intermediate use an external 1080p60 HDMI capture device for the game image and PsConnector for controller input. Use the English HUD and keep the colour image uncropped. OpenCV reads the DirectShow device and scales the full frame to 1280 × 720.

Check that the capture device shows the PS5, then close any other software using the device. Enter its integer Windows DirectShow index in the same PowerShell terminal that will run the macro.

```powershell
$env:GTA6_CAPTURE_INDEX = (Read-Host "DirectShow capture device index").Trim()
```

### Griffin Maze Advanced

Select **Griffin → Maze → Advanced** as Lucia with the English HUD. Leave **Restart Challenge** highlighted in the pause menu. Follow the [Advanced guide](maze-advanced.en.md) to prepare the references and test the menu offline. Set up [HDMI capture](#hdmi-capture-for-griffin-maze) and use `Griffin-Maze-Advanced` in the [launcher command](#run-one-challenge-on-ps5).

### Griffin Maze Master

Select **Griffin → Maze → Master** as Lucia with the English HUD. Leave **Restart Challenge** highlighted in the pause menu. Follow the [Master guide](maze-master.en.md) to prepare the references and test the menu offline. Set up [HDMI capture](#hdmi-capture-for-griffin-maze) and use `Griffin-Maze-Master` in the [launcher command](#run-one-challenge-on-ps5).

### Griffin Compound Intermediate

Select **Griffin → Compound → Intermediate** at the range table as Lucia with the English HUD. Wait for full Focus behind the initial start line, then pause with **Map** highlighted. Prepare the [HDMI capture](#hdmi-capture-for-griffin-maze) and follow the [Compound guide](compound.en.md) to save your references and check for **Options** offline. Use `Griffin-Compound-Intermediate` in the [launcher command](#run-one-challenge-on-ps5).

### Griffin Compound Advanced

Select **Griffin → Compound → Advanced** at the range table as Lucia with the English HUD. Leave **Restart Challenge** highlighted in the pause menu. Prepare the [HDMI capture](#hdmi-capture-for-griffin-maze) and follow the [Compound Advanced guide](compound-advanced.en.md) to save your references and check for **Cross** offline. Use `Griffin-Compound-Advanced` in the [launcher command](#run-one-challenge-on-ps5).

### Griffin Compound Master

Select **Griffin → Compound → Master** at the range table as Lucia with the English HUD. Stand behind the start line facing the pink barrier, then pause with **Map** highlighted. Follow the [HDMI setup](#hdmi-capture-for-griffin-maze) and the [Compound Master guide](compound-master.en.md). Expect **Options** in the offline check. Use `Griffin-Compound-Master` in the [launcher command](#run-one-challenge-on-ps5).

### Griffin Villa Intermediate

Select **Griffin → Villa → Intermediate** as Lucia with the English HUD. Leave **Restart Challenge** highlighted in the pause menu. Follow the [HDMI setup](#hdmi-capture-for-griffin-maze) and the [Villa guide](villa.en.md) to prepare your references and check for **Cross** offline. Use `Griffin-Villa-Intermediate` in the [launcher command](#run-one-challenge-on-ps5).

### Saloon Beginner

Use booth 4 at Rodgers Ranch. Run `python spil.py Saloon-Beginner --filer` for the image list. Save full 1280 × 720 frames. The filenames below end in `.png`.

| Folder | What to capture |
|---|---|
| `ranch/` | Save the normal pause menu as `taopt` and the same menu with retry selected as `taoptR`. |
| `ranch/` | Capture Bullseyes counts 0–7 in order as `sz0p`, `sz0c`, `sz2c`, `snend`, `tr6c`, `tv8c`, `ty10c`, `ub16c`. |
| `timing_live/` | For counts 8, 9 and 10 use `232213_round100/16c`, `232213_round100/18c` and `000905_round100/20c`. |
| `timing_live/` | Use `restartbase` for timeout, `231503_round100/result` for completion and `zaPauseEnd1` for the pause overlay on the results screen. |
| `timing_live/` | Save the empty and filled top-right icons as `023820_gold13/6bonusPts` and `023820_gold13/6c`. |

For the remaining images, match the storefronts in `saloon()` and the target positions in `figures()` in the [macro](../arkiv/Saloon-Beginner/Guldrunde-4125/051900_saloonLive/saloon_play.py). Adjust the crop coordinates in your own copy if the framing differs. The offline test checks the retry menu. The player or agent must confirm the range, level and booth.

### Saloon Intermediate

Use booth 4 at Rodgers Ranch. Open the challenge pause menu and highlight **Restart Challenge**. Run `python spil.py Saloon-Intermediate --filer` and save your own full 1280 × 720 frames using the listed paths.

| File under `timing_live/` | What to capture |
|---|---|
| `182059_salStick/before.png` | Regular challenge pause menu. |
| `182059_salStick/selected.png` | Pause menu with **Restart Challenge** highlighted. |
| `182059_salStick/final.png` | Completed challenge. |
| `naarHunting/052526_sIntRestart.png` | **FAILED** screen after the timer expires. |

Reuse the counter images, the two `023820_gold13/` icons and `zaPauseEnd1.png` from Saloon Beginner. Use the JPG filenames from `CARDS` and the lighting variants in [saloon_board.py](../arkiv/Saloon-Intermediate/Guldrunde-7675/182059_salStick/saloon_board.py). If the pause menu covers the results, close it and read the medal on the results screen.

Test the menu with `python spil.py Saloon-Intermediate --billede lokalt/pause.png`. Saloon Intermediate shares the controller code with Hunting Master. The file `timing_live/STOP-HUNTING` stops both macros.

### Saloon Advanced

Use the bay marked 3 and 4 at Rodgers Ranch. Play as Lucia with the Revolver and start from **SALOON - ADVANCED COMPLETE** with **Restart** available. Follow the [Saloon Advanced guide](saloon.en.md) to prepare your own references and test the results screen offline.

### Saloon Master

Use booth 4 at Rodgers Ranch. Open the challenge pause menu and highlight **Restart Challenge** before launching the macro. Run `python spil.py Saloon-Master --filer` and save your own full 1280 × 720 frames using the listed paths.

| File under `timing_live/` | What to capture |
|---|---|
| `siCar288139879.png` | Regular challenge pause menu. |
| `siCar288149581.png` | Pause menu with **Restart Challenge** highlighted. |
| `185902_salStick/start.png` | Starting HUD with both Bullseyes and Penalties visible. |
| `185902_salStick/final.png` | **COMPLETE** screen. |
| `184606_salStick/final.png` | **TIMEOUT** screen. |
| `naarHunting/052526_sIntRestart.png` | **FAILED** screen. |

Reuse the counter images for 0–10 and `zaPauseEnd1.png` from Saloon Beginner. For the JPG files, match the three views in `CAMS` in [saloon_master.py](../arkiv/Saloon-Master/Guldrunde-8350/185902_salStick/saloon_master.py). The target positions are in `CARDS`, `CLOSE` and `gallery` in [saloon_final.py](../arkiv/Saloon-Master/Guldrunde-8350/185902_salStick/saloon_final.py).

Saloon Master shares the `timing_live/STOP-HUNTING` stop file with Saloon Intermediate and Hunting Master. If the pause menu covers the results, close it to read the medal.

### Alien

Use Lucia at Rodgers Ranch. For each level, save two full 1280 × 720 frames from the English game interface in `lokalt/work/timing_live/alien/`.

| Level | Active challenge paused with **Map** highlighted | Early round with **Bullseyes** showing a single digit |
|---|---|---|
| Beginner | `beginner-map.png` | `beginner-hud.jpg` |
| Intermediate | `intermediate-map.png` | `intermediate-hud.jpg` |
| Advanced | `advanced-map.png` | `advanced-hud.jpg` |
| Master | `master-map.png` | `master-hud.jpg` |

Start from the same **Map** selection during a round. A pause over the results screen can change the camera angle. The offline check should propose `right`. During play, the macro checks **Restart Challenge** before pressing Cross. It then checks for zero points, a full clock (70 seconds on Beginner, 75 on Intermediate, 120 on Advanced, 90 on Master) and the Bullseyes label. If the frames stop changing during these checks, the macro stops. Stick settings and timing affect the result. There is no automatic retry.

On **Advanced** and **Master**, leave **Map** selected during automatic pauses. The macro checks the score and clock before pausing and after resuming. If the score is visible but the clock is unclear, it checks one more frame. It stops if the clock is still unreadable or the wrong menu is open.

### Zombie Beginner

1. Run `python spil.py Zombie-Beginner --filer`. Find the menu regions in `start()` and `scoretitle()` in the [challenge script](../arkiv/Zombie-Beginner/Guldrunde-6175/zombie_Beginner.py).
2. Save your own pause, retry and result screens under the corresponding names. A path such as `191439_zombiePlay/a3.png` represents a particular frame from a run.
3. Compare each entry in `tiles` with your image. The numbers specify the centre, half-width and distances above and below the centre. The final value identifies the target group. Adjust coordinates in a working copy if the target appears elsewhere.
4. Save the pause screen you want to test as `lokalt/pause.png`. `--billede` stops before the first proposed button press and never connects to the PS5.

```powershell
.\.venv\Scripts\python.exe spil.py Zombie-Beginner --filer
.\.venv\Scripts\python.exe spil.py Zombie-Beginner --billede .\lokalt\pause.png
```

### Zombie Advanced

Play as Lucia in the bay marked 5 and 6 at Rodgers Ranch. Verify **CLASS ASSAULT RIFLE** and start from **ZOMBIE - ADVANCED COMPLETE** with **Restart** available. Follow the [Zombie Advanced guide](zombie.en.md) to prepare your own references and test the results screen offline.

### Zombie Master

Play as Lucia in the bay marked 5 and 6 at Rodgers Ranch. Verify **CLASS SHOTGUN** and use the English HUD with an uncropped 1280 × 720 feed. Leave **ZOMBIE - MASTER COMPLETE** visible with **Restart** available. Follow the [Zombie Master guide](zombie-master.en.md) to build your shotgun calibration in `lokalt/work/zombie_master/` and test the start screen offline.

### Hunting and Cops & Robbers

Save three images under `timing_live`. Use `enkelt.png` for a single-digit Bullseyes count, `dobbelt.png` for a two-digit count and `resultat.png` for the results heading and retry prompt. If you already have `saloon315.npz`, the program uses it with `000905_round100/20c.png`. Cops also loads Hunting templates at startup.

### Hunting Master

Use booth 6 at Rodgers Ranch. Open the challenge pause menu and highlight **Restart Challenge**. Run `python spil.py Hunting-Master --filer` for the names of the required reference images.

Save your own uncropped 1280 × 720 images in `timing_live/` using the listed paths. Save the highlighted restart menu as `huntMasterRetry.png`. Capture scene transitions and changes in lighting using the listed `.png` and `.jpg` filenames.

The macro was calibrated with adjusted stick settings and may need tuning for yours. Test the highlighted restart menu with `--billede` before playback. If the pause menu covers the results, close it and read the medal on the results screen.

### Market

Follow the image names in `CHAR_SAMPLES` and `SCENE_SAMPLES` in the [builder](../motor/build_references.py). Put the images in `lokalt/work/ranch` and record their displayed times in `ground_truth.txt`. Write the filename without its extension, a space and five digits for milliseconds. [See the example format](../motor/ground_truth.example.txt).

Advanced and Master also use `timing_live/033816_advanced/g5.png` and `timing_live/advancedStage1.png`. The following commands build the references from the default directory and refuse to overwrite existing files.

```powershell
.\.venv\Scripts\python.exe motor\build_references.py
.\.venv\Scripts\python.exe motor\build_advanced_refs.py
```

## Run one challenge on PS5

1. Enable [Remote Play](https://www.playstation.com/en-us/remote-play/) on your PS5.
2. Download and extract [PsConnector v0.0.1-dev.2 for Windows](https://github.com/loykin/psconnector/releases/tag/v0.0.1-dev.2). Connect your console in `psconnector-view` using the [client instructions](https://github.com/loykin/psconnector).
3. Select the range and difficulty in GTA VI Story Mode. For Zombie Advanced, Zombie Master and Saloon Advanced, leave the challenge's **COMPLETE** screen visible with **Restart** available. Highlight **Map** in the pause menu for Alien, [Compound Intermediate](#griffin-compound-intermediate) and [Compound Master](#griffin-compound-master). For the remaining challenges, highlight the restart option in the pause menu. Make sure no other program is sending input.
4. Test the menu with `--billede`. Check that the proposed control input makes sense for the screen you selected.
5. Run the following commands for Zombie Beginner. At the prompt, paste the full path to `python/psconnector.py` from your extracted PsConnector folder.

```powershell
$clientPath = (Read-Host "psconnector.py").Trim().Trim('"')
.\.venv\Scripts\python.exe spil.py Zombie-Beginner --live "$clientPath"
```

The launcher verifies the client's SHA-256 and uses `127.0.0.1` on port `8650`. Only `--live` enables controller input. Run the macro only inside the selected Story Mode challenge.

**To stop**, hold F9, press Ctrl+C or create a file named `STOP` in the project root. The macro responds at the next check. Check whether the challenge is still running. If the routine pauses as planned, resume and let the timer expire. Confirm the medal on the results screen.

New captures and `status.json` stay in `lokalt/runder`. Having every file does not guarantee image recognition. A still image can test the first proposed button. Saloon and 3-Point also check for a changing video feed during playback. Full live playback after installation on another PC remains unverified.
