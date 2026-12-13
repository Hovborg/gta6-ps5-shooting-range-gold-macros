# Windows setup

[Dansk](opsaetning.md) · **English** · [Macros](../README.en.md) · [Ranges](ranges.en.md)

Install Python 3.14. Live playback also requires a PS5 running GTA VI, PsConnector and your own reference images. The macros expect uncropped 1280 × 720 frames.

## Get the project

```powershell
git clone https://github.com/Hovborg/gta6-ps5-shooting-range-gold-macros.git
cd gta6-ps5-shooting-range-gold-macros
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

You can also select **Code → Download ZIP** on GitHub. Extract the archive and run the last two commands from the project directory.

## Try it without a PS5

```powershell
python baner.py tjek
python baner.py vis Cops-Master
python baner.py trin 6
python spil.py Zombie-Beginner --filer
```

The commands use Danish names. `tjek` checks the archive. `vis` locates the source and log. `trin` shows one Saloon step. `--filer` lists local references for a challenge. The word `mangler` means a file is missing.

To read a score from your own screenshot, capture the entire score panel during a points challenge. This command works without a reference library.

```powershell
.\.venv\Scripts\python.exe baner.py aflaes "D:\GTA\point.png"
```

A question mark indicates an uncertain reading. Medal menus and Market finish times use different layouts.

## Calibration

Store your PNG captures under `lokalt/work` or supply another directory with `--data`. Keep images, profiles and registration details out of Git. Do not create a folder named `work` directly in the repository root.

| Subdirectory | Contents |
|---|---|
| `timing_live/` | Menus, score panels, targets and range scenes. Follow the paths listed by `--filer`. |
| `ranch/` | Market sign, target and timer images. |
| `fruitclock/` | Locally generated Market timer and medal references. |

### Zombie Beginner

1. Run `python spil.py Zombie-Beginner --filer`. Find the menu regions in `start()` and `scoretitle()` in the [challenge script](../arkiv/Zombie-Beginner/Guldrunde-6175/zombie_Beginner.py).
2. Save your own pause, retry and result screens under the corresponding names. A path such as `191439_zombiePlay/a3.png` represents a particular frame from a run.
3. Compare each entry in `tiles` with your image. The numbers specify the centre, half-width and distances above and below the centre. The final value identifies the target group. Adjust coordinates in a working copy if the target appears elsewhere.
4. Test the pause screen. `--billede` stops before the first proposed button press and never connects to the PS5.

```powershell
.\.venv\Scripts\python.exe spil.py Zombie-Beginner --data D:\GTA\work --filer
.\.venv\Scripts\python.exe spil.py Zombie-Beginner --data D:\GTA\work --billede D:\GTA\pause.png
```

### Hunting and Cops & Robbers

Save three images under `timing_live`. Use `enkelt.png` for a single-digit Bullseyes count, `dobbelt.png` for a two-digit count and `resultat.png` for the results heading and retry prompt. If you already have `saloon315.npz`, the program uses it with `000905_round100/20c.png`. Cops also loads Hunting templates at startup.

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
3. Select the range and difficulty in GTA VI Story Mode. Open the challenge pause menu and highlight retry. Make sure no other program is sending input.
4. Test the menu with `--billede`. Check that the proposed button press makes sense for the screen you selected.
5. Pass the path to the Python client bundled with PsConnector using `--live`. This example runs Zombie Beginner.

```powershell
.\.venv\Scripts\python.exe spil.py Zombie-Beginner --data D:\GTA\work --live D:\PsConnector\python\psconnector.py
```

The launcher verifies the client's SHA-256 and uses `127.0.0.1` on port `8650`. Only `--live` enables controller input. Run the macro only inside the selected Story Mode challenge.

**To stop**, hold F9, press Ctrl+C or create a file named `STOP` in the project root. The macro responds at the next check. Check whether the challenge is still running. If the routine pauses as planned, resume and let the timer expire. Confirm the medal on the results screen.

New captures and `status.json` stay in `lokalt/runder`. Having every file does not guarantee image recognition. The start routines were tested offline with the original references up to the first proposed input. Full live playback after installation on another PC remains unverified.
