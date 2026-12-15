# Griffin Loop Beginner

[English](loop.en.md) · **Dansk** · [Makroer](../README.da.md) · [Opsætning](opsaetning.md) · [Agent](agent.da.md)

Vælg **Griffin → Loop → Beginner** i Story Mode. Spil som Lucia i blåt med engelsk skærmtekst i 1280 × 720. Guld kræver **højst 30 sekunder**. Aflæs **TIME** for det aktuelle forsøg. **BEST TIME** kan stamme fra en tidligere runde.

## Gem de 11 referencebilleder

Gem hele billeder fra dit eget spil i `lokalt/work/griffin/loop/`. Bevar kameraafstand, indstillinger for styrepindene og størrelsen på skærmteksten. Koordinaterne er i pixels fra øverste venstre hjørne. Brug dem til at finde de rigtige billeder i din optagelse. Gem hele billedet uden at beskære eller skalere det.

| Fil | Hvad skal være synligt |
|---|---|
| `restart.png` | Pausemenuen med **LOOP – BEGINNER** synlig og **Restart Challenge** markeret. |
| `start.jpg` | Det første stabile billede efter genstart. Lucia står mellem skillevæggene, og den lyserøde startprik er ved (155, 640). |
| `hud.jpg` | En aktiv post med **Bullseyes** og **Penalties** nederst til højre og postens besked nederst. |
| `north.jpg` | Minikortets **N** centreret ved (129, 547). |
| `finish.jpg` | Beskeden efter post 07 med **N** ved (163, 702). |
| `01.jpg` og `01b.jpg` | Ved 01 skal det øverste røde felt være centreret ved (629, 267) på første billede. På det andet fylder højre skive feltet fra (908, 178) til (986, 300). |
| `02.jpg` | Øverste røde felt ved (663, 295). |
| `04.jpg` | Øverste røde felt ved (525, 286) og pilen ved (525, 218). |
| `05.jpg` | Øverste røde felt ved (886, 300). |
| `07.jpg` | Øverste røde felt ved (789, 291). |

## Kontrollér starten

Gem et andet billede af **Restart Challenge** som `lokalt/loop-pause.png`. Kør fra projektmappen

```powershell
python spil.py Griffin-Loop-Beginner --filer
.\.venv\Scripts\python.exe spil.py Griffin-Loop-Beginner --billede .\lokalt\loop-pause.png
python ai.py data Griffin-Loop-Beginner
```

Den første kommando skal vise nul manglende filer. Den anden skal foreslå **Cross** uden at sende input. Ved fejl skal du kontrollere det valgte menupunkt, startbilledet og de to kompasbilleder. En godkendt menuprøve bekræfter kun starten.

## Kør ét forsøg

Brug [startprogrammet](opsaetning.md) eller [agenten](agent.da.md) med `Griffin-Loop-Beginner`. Lad **Restart Challenge** være markeret. Makroen tjekker to nye menubilleder, trykker én gang på Cross og kontrollerer startpositionen. Efter sidste stræk stopper den med at sende input. Hvis den stopper undervejs, skal du se på skærmen før genstart. **F9** eller en `STOP`-fil i projektmappen afbryder afspilningen.

[Ruten](../arkiv/Griffin-Loop-Beginner/Guldrunde-29-595/griffin_loop/runde.py) følger **01 → 02 → 04 → 05 → 07 → mål**. Makroen tjekker to billeder af minikortet før afgang. Nordikonet viser kameraretningen. En lyserød markør på kortets kant viser ingen afstand, så makroen skal bruge en anden positionsmåling. Ved 04 vælger den mellem [fem veje](../arkiv/Griffin-Loop-Beginner/Guldrunde-29-595/griffin_loop/afgang4.py). Den gemte runde brugte `kort`, den korte vej.

[Loggen](../arkiv/Griffin-Loop-Beginner/Guldrunde-29-595/log.json) starter ved Cross. `inputs` viser knaptryk og bevægelser med styrepindene mellem de tidsstyrede stræk. I [AI.json](../AI.json) måles hvert stræks `start_ms` fra Cross og `offset_ms` fra starten af det enkelte stræk. [Bevægelsesfilerne](../arkiv/Griffin-Loop-Beginner/Guldrunde-29-595/legs) bruger sekunder. Brug målingerne til at sammenligne forsøg. En afspilning af hele loggen ville springe billedkontrollen over.

`source_sha256` identificerer styringskoden fra selve runden. [SHA256SUMS](../SHA256SUMS) dækker de offentlige filer.

Den oprindelige runde gav guld. Den offentlige version starter fra det markerede menupunkt og lader resultatet stå på skærmen. Den er kun testet offline. [Ekstra billedkontroller](../arkiv/Griffin-Loop-Beginner/Guldrunde-29-595/griffin_loop/syn.py) dækker usædvanlige kameravinkler og blokeret udsyn. Mangler et valgfrit billede, springer makroen den sammenligning over og kan stoppe tidligere.
