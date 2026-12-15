# Add a gold run

**English** · [Dansk](udgivelse.md) · [Macros](../README.md)

1. Verify the range, difficulty, gold medal and final result on the game's results screen or range menu. Compare them with the run log.
2. Save the source used and the relevant JSON logs under `arkiv/<range>-<difficulty>/Guldrunde-<result>`. Preserve earlier versions. Keep images, profiles, chat transcripts and personal details out of Git.
3. Update [baner.json](../baner.json) with the source, logs, result, gold target and SHA-256 of the result image. Use integer points and milliseconds. Identify any source copied after the run. For split runs with different revisions, pair each `koder` path with its `log` entry in order. Set `kode` to the launch version and `kildemappe` to the source folder name if it differs from the ID.
   For numbered Alien runs, put the relative difficulty folder in `kildemappe` and the run folder name in `kilderunde`. Check each scheduled input against the dispatch log, including the final button release.
   For Griffin Loop, scan `Griffin-Loop/Guld` with `python baner.py nye` and the source directory. Use the level and time folder as `kilderunde`. For Beginner, match the saved source hash, all six legs, five confirmed departures and the route chosen at 04 to the same attempt. Check **TIME** on the current scoreboard. Keep the previous attempt and local images out of the export.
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
