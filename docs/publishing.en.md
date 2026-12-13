# Add a gold run

[Dansk](udgivelse.md) · **English** · [Macros](../README.en.md)

1. Verify the range, difficulty, gold medal and final result on the game's results screen or range menu. Compare them with the run log.
2. Save the source used and the relevant JSON logs under `arkiv/<range>-<difficulty>/Guldrunde-<result>`. Preserve earlier versions. Keep images, profiles, chat transcripts and personal details out of Git.
3. Update [baner.json](../baner.json) with the source, logs, result, gold target and SHA-256 of the result image. Use integer points and milliseconds. Identify any source copied after the run.
4. Update [referencer.json](../referencer.json) and test the start menu offline. Add the same source links, targets and logs in [Danish](../README.md) and [English](../README.en.md).
5. Review the files, update the checksums and run the tests. Make one commit per new gold challenge.

```powershell
python -c "import baner; (baner.ROOT/'SHA256SUMS').write_text(baner.checksums(),encoding='utf-8',newline=chr(10))"
python baner.py tjek
python -m unittest discover -s tests
gitleaks dir --redact --no-banner .
```

`tjek` checks SHA-256 hashes, Python syntax, JSON and log references. Each recorded score must appear in its run log. For timed challenges it compares the entered finish time with the gold target. Verify the medal in the game.
