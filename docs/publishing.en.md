# Add a gold run

**English** · [Dansk](udgivelse.md) · [Macros](../README.md)

1. Verify the range, difficulty, gold medal and final result on the game's results screen or range menu. Compare them with the run log.
2. Save the source used and the relevant JSON logs under `arkiv/<range>-<difficulty>/Guldrunde-<result>`. Preserve earlier versions. Keep images, profiles, chat transcripts and personal details out of Git.
3. Update [baner.json](../baner.json) with the source, logs, result, gold target and SHA-256 of the result image. Use integer points and milliseconds. Identify any source copied after the run. For split runs with different revisions, pair each `koder` path with its `log` entry in order. Set `kode` to the launch version and `kildemappe` to the source folder name if it differs from the ID.
   For numbered Alien runs, put the relative difficulty folder in `kildemappe` and the run folder name in `kilderunde`. Check each scheduled input against the dispatch log, including the final button release.
   For Griffin Loop Beginner and Intermediate, run `python baner.py nye` with the source directory. It checks `Griffin-Loop/Guld` for Beginner and `Griffin-Loop/Intermediate/Guld` for Intermediate. Use the run's parent folder as `kildemappe` and the run folder name as `kilderunde`. For Beginner, match the saved source hash, all six legs, five confirmed departures and the route chosen at 04 to the same attempt. Check **TIME** on the current scoreboard. Keep the previous attempt and local images out of the export.
   For Loop Intermediate, check that the source hash, the seven completed legs and the result all come from the same uninterrupted attempt. Check the route through station 03 and read **TIME** for that attempt. Keep the archived timing origin at the first leg.
   For Loop Intermediate, `billede_sha256` identifies the completion screen, `board_sha256` the scoreboard and `source_sha256` the eight original modules in the order used by the entry script.
   For Loop Advanced, use the gold medal and time shown on **LOOP - ADVANCED COMPLETE**. Match the input log to that same attempt. Set `billede_sha256` to the hash of the **COMPLETE** image and document the portable build's verification status separately from the original gold result. Here `source_sha256` is the hash of the original input log. Match `original_code_sha256` against the four saved modules. Compare the ten inputs in `til-2.json` with the dispatch log and verify all subsequent stations against the waypoint measurements.
   For [Griffin Hook Beginner](hook.en.md), verify the gold medal and the current time on **HOOK - BEGINNER COMPLETE**. Match the completion image and input log to that same uninterrupted attempt. Archive the original input from **Map** and test the public macro's **Restart Challenge** opening separately. Record the public macro's offline verification independently of the in-game medal.
   For [Griffin Maze Intermediate](maze.en.md), read the medal and time on the new **MAZE - INTERMEDIATE COMPLETE** screen and match it to the input log from the same attempt. Check the 35-second gold target on the HUD and the **Pistol, Shotgun, Rifle** class in the menu. Use your own reference images to test the public macro from **Restart Challenge** offline.
   For [Griffin Maze Advanced](maze-advanced.en.md), match the new **MAZE - ADVANCED COMPLETE** screen, the 35-second gold target and the input log from the same attempt. Check that the log starts on **Map** and ends with controller release. Use local references to test the public opening from **Restart Challenge** and recorded frames to test the HDMI capture adaptation offline.
   For [Griffin Maze Master](maze-master.en.md), match the new **MAZE - MASTER COMPLETE** screen and the 40-second gold target to the input log from the same attempt. Keep the recoil measurement waits from the archived run. Test the public opening from **Restart Challenge** and the HDMI capture adaptation offline as for Advanced.
   For [Griffin Compound Intermediate](compound.en.md), match **COMPOUND - INTERMEDIATE COMPLETE** and the 60-second gold target to the input log. If a pause splits the recording, check that the HUD and inputs show a continuation of the same attempt. Test the opening from **Map** and the finish checks offline with recorded HDMI frames.
   For [Griffin Compound Advanced](compound-advanced.en.md), match the **COMPOUND - ADVANCED COMPLETE** screen in `efter09.jpg` and the 45-second gold target to the input log. Check the original file hashes in the order listed in `GULD.sha256`. Verify that the log starts on **Map** with D-pad Right followed by Cross. Test the public **Restart Challenge** opening and HDMI adaptation offline.
   For [Saloon Advanced](saloon.en.md), distinguish the results shown before Cross from the new **COMPLETE** screen. Check final points and the gold target against the shot log, medal and weapon class. Verify the source hashes and paired inputs. Keep measurements and relative times only. Test the start screen with local templates.
   For [Zombie Advanced](zombie.en.md), verify the new **COMPLETE** screen, weapon class in the menu and final score on the HUD. Match trigger holds and reloads to the inputs. Keep any camera search after the last tracked frame separate from gameplay.
   For [Zombie Master](zombie-master.en.md), match the new **ZOMBIE - MASTER COMPLETE** screen and final score to the same attempt, and verify **CLASS SHOTGUN** and the 10000-point gold target. Check the archived input for the downward right-stick movement and single Cross press. Document how the public macro was tested.
4. Update [referencer.json](../referencer.json) and test the start menu offline. Add the same source links, targets and logs in [English](../README.md) and [Danish](../README.da.md).
5. Regenerate [AI.json](../AI.json), check the new entry and test the [agent](agent.en.md) offline. Review the files, update the checksums and run the tests. Make one commit per new gold challenge.

```powershell
python ai.py export | Set-Content -Encoding ascii AI.json
python -c "import baner; (baner.ROOT/'SHA256SUMS').write_text(baner.checksums(),encoding='utf-8',newline=chr(10))"
python baner.py tjek
python -m unittest discover -s tests
gitleaks dir --redact --no-banner .
```

`tjek` checks SHA-256 hashes, Python syntax, JSON and log references. Each recorded score must appear in its run log. For timed challenges it compares the entered finish time with the gold target. Verify the medal in the game.
