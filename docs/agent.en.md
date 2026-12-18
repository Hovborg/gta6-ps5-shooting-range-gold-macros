# Play the ranges with an AI agent

**English** · [Dansk](agent.da.md) · [Macros](../README.md) · [Setup](setup.en.md)

Use an agent that can run local commands and inspect images. Download the [project ZIP](https://github.com/Hovborg/gta6-ps5-shooting-range-gold-macros/archive/refs/heads/main.zip), extract it and complete [setup](setup.en.md). Open the folder containing `ai.py` in your agent. Give it [AI.json](../AI.json) and the message below.

> Work through every supported GTA VI Story Mode challenge in AI.json. Follow docs/agent.en.md. Start with the offline checks. Once I authorise PS5 control, use the visible menus and run one matching macro at a time. Check the current medal and result before moving on. Try each ready challenge once, then retry missed targets once where the guide allows it. Stop on an unfamiliar screen. Report missing files and unresolved challenges.

The agent reads the menus and chooses the next challenge. Python handles the timed input. A chat that can only read the JSON can analyse the observations. Playing requires local Python, PsConnector, the game and your own reference images.

## Check the files offline

Run these commands from the project folder. Replace `Zombie-Beginner` with any ID from `plan`.

```powershell
.\.venv\Scripts\python.exe ai.py plan
.\.venv\Scripts\python.exe ai.py data Zombie-Beginner
.\.venv\Scripts\python.exe ai.py probe Zombie-Beginner .\lokalt\pause.png
```

- `plan` lists missing file counts, attempts and reported gold medals. `next` favours untried challenges with all files present. Only `complete: true` means every challenge has a reported gold.
- `data` lists exact filenames and archived observations. The paths in `missing` start in `lokalt/work`. Follow [calibration](setup.en.md#calibration) for missing images.
- `probe` checks your own 1280 × 720 screenshot of the starting screen. It stops before the first controller input. Check the proposed input against the picture.

For Griffin Loop Beginner, use `python spil.py Griffin-Loop-Beginner --filer` to list the required images and `python spil.py Griffin-Loop-Beginner --billede lokalt/loop-pause.png` to test the pause image offline. Confirm that the proposed first button is **Cross**.

`python ai.py data Griffin-Loop-Beginner` includes `runs` for observations, `inputs` for controller actions and `legs` for the six timed legs. Use the log only for analysis. During a round, let the macro check the current screen and choose the route from 04 to 05 from the minimap.

For `Griffin-Loop-Intermediate`, list the references with `python spil.py Griffin-Loop-Intermediate --filer` and test the highlighted pause menu with `python spil.py Griffin-Loop-Intermediate --billede lokalt/loop-intermediate-pause.png`. Expect **Cross**. `python ai.py data Griffin-Loop-Intermediate` shows `runs`, `inputs` and the seven timed `legs`, with the same units as Beginner. Use the archive to compare attempts and let the macro respond to the live screen during playback.

For `Griffin-Loop-Advanced`, follow the [Advanced setup and offline test](setup.en.md#griffin-loop-advanced). Run `python ai.py data Griffin-Loop-Advanced` to inspect the recorded result and input log.

In `AI.json` and `python ai.py data Griffin-3-Point-Advanced`, the `runs` list includes two extra events. Each `step` gives the time at the station, pixel offsets, marker count and whether the offsets are within tolerance. Each `grid` gives marker positions at station 03. The `inputs` list groups button and stick changes by log, in milliseconds from the first movement. Use it for analysis. Let the macro respond to the current screen during play.

For `Griffin-Hook-Beginner`, follow the [Hook guide](hook.en.md#reference-images) and check that `probe` proposes **Cross** from the highlighted **Restart Challenge** entry. Use `python ai.py data Griffin-Hook-Beginner` to inspect the recorded run. The archived input starts on **Map**.

For `Griffin-Maze-Intermediate`, follow the [Maze guide](maze.en.md) and check that `probe` proposes **Cross** with **Restart Challenge** highlighted.

For `Griffin-Maze-Advanced`, follow the [Advanced guide](maze-advanced.en.md) and expect **Cross** from the highlighted **Restart Challenge** menu. Use `python ai.py data Griffin-Maze-Advanced` to inspect the log, which includes the original move from **Map** to **Restart Challenge**.

For `Griffin-Maze-Master`, follow the [Master guide](maze-master.en.md) and verify that `probe` returns **Cross** from the highlighted **Restart Challenge** menu. Use `python ai.py data Griffin-Maze-Master` to inspect the archived inputs.

For `Griffin-Compound-Intermediate`, follow the [Compound guide](compound.en.md) and check that `probe` proposes **Options** with **Map** highlighted. Use `python ai.py data Griffin-Compound-Intermediate` to inspect the run log.

Follow the [Compound Advanced guide](compound-advanced.en.md) and check that `probe` proposes **Cross** with **Restart Challenge** highlighted. Use `python ai.py data Griffin-Compound-Advanced` to inspect the run log.

Follow the [Compound Master guide](compound-master.en.md) and check that `probe` proposes **Options** with **Map** highlighted. Use `python ai.py data Griffin-Compound-Master` to inspect the run log.

For `Griffin-Villa-Intermediate`, follow the [Villa guide](villa.en.md). Check that `probe` proposes **Cross** with **Restart Challenge** highlighted.

For Hunting Master, `python ai.py data Hunting-Master` includes menu presses, stick movements and `release_all`. Subtract `start_ms[i]` from each timestamp in `inputs[i]` to get milliseconds since restart. Negative values belong to the menu. The recorded attempt started at the results screen. Start the macro from the pause menu and let it read the screen instead of replaying the recorded buttons.

For `Zombie-Advanced`, follow the [offline start check](zombie.en.md#check-the-starting-screen). Probe a **ZOMBIE - ADVANCED COMPLETE** frame with **Restart** available and look for `first_stick` set to `right` with `x` at `0.5`.

For `Zombie-Master`, use the [Master references and offline check](zombie-master.en.md). Probe a **ZOMBIE - MASTER COMPLETE** frame with **Restart** available. Expect `first_stick` to be `right` with `x` at `0` and `y` at `1`, a downward movement of the right stick. The public macro has only been tested offline.

For Saloon Intermediate, use `tracking_columns` for `h` rows and `columns` for `pt` rows in `AI.json` or `python ai.py data Saloon-Intermediate`. The timestamps in `inputs[i]` are milliseconds from the start of the log, including the first menu input. The first input is `right` in the regular pause menu. `start_ms[i]` marks when game clock readings begin, about 2.95 seconds after restart. For playback, start the macro with **Restart Challenge** already highlighted.

For `Saloon-Advanced`, follow the [Saloon guide](saloon.en.md#local-references) and probe a **SALOON - ADVANCED COMPLETE** frame with **Restart** available. Look for `first_stick` set to `right` with `x` at 0.5. This turns the camera. Use `python ai.py data Saloon-Advanced` to inspect the run.

For Saloon Master, `AI.json` and `python ai.py data Saloon-Master` use `tracking_columns` for `h` rows and `columns` for `pt` rows. The last field in both is `penalties`. The timestamps in `inputs[i]` are milliseconds from the start of the log, including menu input. The first input is `options` from the pause overlay on the results screen. `start_ms[i]` marks the reading of 0 points and 60 seconds remaining just before `L2`.

For all Alien levels, `inputs[i]` lists scheduled inputs in milliseconds from the first menu action through the final L2 release. Each matching `timing_ms[i]` row gives the PC dispatch time and call duration in milliseconds. Use `columns` to read the score samples in `runs[i]`.

In `python ai.py data Alien-Advanced` and `python ai.py data Alien-Master`, `segment_offsets_ms[0]` lists each segment’s start time within one round. Advanced has three segments and Master has two. The starts after pauses are estimates flagged in `estimated_offsets[0]`. Subtract the current segment’s offset from `scheduled_ms`, `sent_ms` or `frame_ms` for time within that segment. Keep `remaining_ms` on the game clock.

Use one project copy per player. If your references are elsewhere, append `--data` and the same quoted folder path to every `plan`, `data`, `probe`, `screen`, `menu` and `run` command.

## Play one turn at a time

Connect PsConnector and open the shooting range in Story Mode. Supply the actual path to its `python/psconnector.py` client. The following PowerShell commands read the current screen.

```powershell
$clientPath = (Read-Host "psconnector.py").Trim().Trim('"')
.\.venv\Scripts\python.exe ai.py screen --live "$clientPath"
```

Each observation replaces `lokalt/ai/screen.png`. Inspect the returned image before using its `token`. The token expires after two minutes. Replace the capitalised arguments below with the values you observed. Run one command, then read its response.

| Task | Arguments after `.\.venv\Scripts\python.exe ai.py` |
|---|---|
| Read a fresh screen | `screen --live "$clientPath"` |
| Choose one menu item | `menu KEY --seen TOKEN --live "$clientPath"` |
| Start one attempt | `run ID --seen TOKEN --live "$clientPath"` |
| Record a result | `record ID MEDAL VALUE --seen TOKEN` |
| Get the next challenge | `plan` |

**[Griffin 3-Point](ranges.en.md#griffin-3-point)** ends at the pink finish marker. If the run pauses mid-course, inspect the screen before continuing. Record the time from the game's results screen. The PC timer resets in the Beginner logs. Focus slows the game clock on Intermediate and Advanced. On Advanced, wait for full Focus at the start marker.

**[Griffin Loop Beginner](loop.en.md)** · Check that you're playing as Lucia in blue in **Beginner** with **Restart Challenge** highlighted. Start one attempt with `run Griffin-Loop-Beginner`. Get a fresh image after the finish, read the medal and **TIME** from the results screen and record the time in milliseconds. Gold requires 30 seconds or less. The macro leaves result reading and any restart to the player or agent. If it stops early, inspect a fresh screen before any further input.

**[Griffin Loop Intermediate](loop.en.md#griffin-loop-intermediate)** · Verify Lucia in blue, the **Intermediate** difficulty and **Restart Challenge** highlighted before `run Griffin-Loop-Intermediate`. After the macro stops, inspect a fresh results image and record the medal and **TIME** in milliseconds. **BEST TIME** can belong to a different attempt. Gold requires 40 seconds or less. If the macro stops early, inspect the screen before any further input.

**[Griffin Loop Advanced](loop.en.md#griffin-loop-advanced)** · Verify Lucia in blue, **LOOP - ADVANCED** and **Restart Challenge** highlighted before `run Griffin-Loop-Advanced`. Read the medal and time on a fresh **COMPLETE** image and record the time in milliseconds. Gold requires 45 seconds or less. If the macro stops early, inspect the screen before any further input. Use the macro with fresh video frames. The original log starts on Map and includes inputs after the finish. Replaying those inputs from Restart Challenge would move the menu selection.

**[Griffin Hook Beginner](hook.en.md)** · Verify Lucia, **HOOK - BEGINNER** and **Restart Challenge** highlighted before `run Griffin-Hook-Beginner`. Run one attempt without pausing or retrying. Read the medal and time on a fresh **HOOK - BEGINNER COMPLETE** image and record the time in milliseconds. Gold requires 25 seconds or less. If the macro stops early, inspect a fresh screen before any further input. The public macro has only been tested offline.

**[Griffin Maze Intermediate](maze.en.md)** · Verify that you're playing as Lucia in **MAZE - INTERMEDIATE** with **Restart Challenge** highlighted before `run Griffin-Maze-Intermediate`. Let the macro wait behind the line until Focus is full. Read the medal and time on a fresh **MAZE - INTERMEDIATE COMPLETE** image and record the time in milliseconds. Gold requires 35 seconds or less. If the macro stops early, inspect a fresh screen before any further input.

For Maze Advanced, Maze Master, Compound Intermediate, Compound Advanced, Compound Master and Villa Intermediate, follow the [shared HDMI setup](setup.en.md#hdmi-capture-for-griffin-maze) and set `GTA6_CAPTURE_INDEX` in the terminal before `run`. The agent uses the PsConnector preview before and after the run. During the run, the macro reads the HDMI capture and uses PsConnector for input.

**[Griffin Maze Advanced](maze-advanced.en.md)** · Verify Lucia, **MAZE - ADVANCED** and **Restart Challenge** highlighted before `run Griffin-Maze-Advanced`. Read the medal and time on a fresh **MAZE - ADVANCED COMPLETE** image and record the time in milliseconds. Gold requires 35 seconds or less.

**[Griffin Maze Master](maze-master.en.md)** · Verify Lucia, **MAZE - MASTER** and **Restart Challenge** highlighted before `run Griffin-Maze-Master`. Read the medal and time on a fresh **MAZE - MASTER COMPLETE** image and record the time in milliseconds. Gold requires 40 seconds or less.

**[Griffin Compound Intermediate](compound.en.md)** · Enter from the range table as Lucia, wait for full Focus behind the initial line and pause with **Map** highlighted. Use `run Griffin-Compound-Intermediate` for one attempt. Read the medal and time on a fresh **COMPOUND - INTERMEDIATE COMPLETE** image. Gold requires 60 seconds or less. If the macro stops early, inspect a fresh screen before any further input.

**[Griffin Compound Advanced](compound-advanced.en.md)** · Verify Lucia, **COMPOUND - ADVANCED** and **Restart Challenge** highlighted before `run Griffin-Compound-Advanced`. Read the medal and time on a fresh **COMPOUND - ADVANCED COMPLETE** image and record the time in milliseconds. Gold requires 45 seconds or less.

**[Griffin Compound Master](compound-master.en.md)** · Check that Lucia is behind the start line facing the pink barrier in **COMPOUND - MASTER** with **Map** highlighted. Use `run Griffin-Compound-Master` for one attempt. Read the medal and time on a fresh **COMPOUND - MASTER COMPLETE** image. Gold requires 55 seconds or less.

**[Griffin Villa Intermediate](villa.en.md)** · Verify Lucia, **VILLA - INTERMEDIATE** and **Restart Challenge** highlighted before `run Griffin-Villa-Intermediate`. Run one attempt without pausing. Read the medal and time remaining from a fresh **VILLA - INTERMEDIATE COMPLETE** image. Record the remaining time in milliseconds. Gold requires at least `50000`. If the macro stops early, inspect a fresh screen before any further input.

**Hunting Master** requires [booth 6 at Rodgers Ranch](setup.en.md#hunting-master) with **Restart Challenge** highlighted in the challenge pause menu. If the pause menu covers the results, close it and read the current medal before recording it.

**[Zombie Advanced](zombie.en.md)** · Check Lucia, the bay marked 5 and 6, **CLASS ASSAULT RIFLE** and **ZOMBIE - ADVANCED COMPLETE** with **Restart** available. Use `run Zombie-Advanced` for one attempt. On a fresh **COMPLETE** image, record the medal and points for that attempt. If the macro stops early, inspect a fresh screen before any further input.

**[Zombie Master](zombie-master.en.md)** · Check Lucia, the bay marked 5 and 6, **CLASS SHOTGUN** and **ZOMBIE - MASTER COMPLETE** with **Restart** available. Use `run Zombie-Master` for one attempt. Read the medal and score on the new **COMPLETE** screen. Gold requires 10000 points. If the macro stops early, inspect a fresh screen before any further input.

**Saloon Beginner** requires [booth 4](setup.en.md#saloon-beginner). If the pause menu covers the results, close it and inspect the new screen before recording the medal.

**Saloon Intermediate** uses [booth 4 at Rodgers Ranch](setup.en.md#saloon-intermediate). Verify **Restart Challenge** is highlighted before starting. If the pause menu covers the results, close it and read the visible medal before recording it.

**[Saloon Advanced](saloon.en.md)** · Check Lucia, the bay marked 3 and 4, **CLASS REVOLVER** and **SALOON - ADVANCED COMPLETE** with **Restart** available. Use `run Saloon-Advanced` for one attempt. On a fresh **COMPLETE** image, record the medal and points for that attempt. If the macro stops early, inspect a fresh screen before any further input.

**Saloon Master** uses [booth 4 at Rodgers Ranch](setup.en.md#saloon-master). Start with **Restart Challenge** highlighted in the challenge pause menu. Close the pause overlay if it covers the results screen, then read the medal.

**[Alien](setup.en.md#alien)** · Pause an active round as Lucia. With **Map** highlighted, `probe` should return `right`. Advanced pauses twice. Master pauses for about 129 seconds. Both resume automatically. Do not send menu input during pauses. Both combined sequences have only been tested offline. On Intermediate and Advanced, the clock keeps running after the last input. Wait for the result, then request a fresh screen before recording the medal.

1. Navigate using `up`, `down`, `left`, `right`, `cross`, `circle`, `l1`, `r1` or `options`. Inspect the new image after each step. If the screen has changed or is unclear, stop and get a new observation.
2. Confirm the range and difficulty. Start Zombie Advanced, Zombie Master and Saloon Advanced from their **COMPLETE** screens with **Restart** available. In the pause menu, highlight **Map** for Alien, Griffin Compound Intermediate and Griffin Compound Master, **Restart Challenge** for Griffin Loop, Hook, Maze, Compound Advanced and Villa Intermediate, or retry for the remaining challenges. `run` checks the start screen before letting the macro play. Keep other controllers idle.
3. If the round pauses, inspect the screen before resuming. Finish the challenge and read the results screen. Check the range and difficulty again. The last clock sample can differ from the final time.
4. For `MEDAL` use `gold`, `silver`, `bronze`, `none` or `unknown`. For `VALUE` use integer points or milliseconds, e.g. 7.5 seconds is `7500`. If the attempt failed to start, use `unknown 0`. The agent reads the medal. The tool checks the reported gold against the target and requires a detected start.
5. Check `plan` again. Resolve `pending` before starting another run. If a command failed, get a fresh screen before deciding whether to continue. Progress stays in `lokalt/ai/progress.json`.

**Stop** with F9, Ctrl+C or a file named `STOP` in the project folder. The agent should stop issuing commands. Resume only after inspecting the game. Live navigation through all challenges on a second PS5 has not been verified.
