# Griffin Loop

[English](loop.en.md) · **Dansk** · [Makroer](../README.da.md) · [Opsætning](opsaetning.md) · [Agent](agent.da.md)

[Beginner](#griffin-loop-beginner) · [Intermediate](#griffin-loop-intermediate) · [Advanced](#griffin-loop-advanced)

## Griffin Loop Beginner

Vælg **Griffin → Loop → Beginner** i Story Mode. Spil som Lucia i blåt med engelsk skærmtekst i 1280 × 720. Guld kræver **højst 30 sekunder**. Aflæs **TIME** for det aktuelle forsøg. **BEST TIME** kan stamme fra en tidligere runde.

### Gem de 11 referencebilleder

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

### Kontrollér starten

Gem et andet billede af **Restart Challenge** som `lokalt/loop-pause.png`. Kør fra projektmappen

```powershell
python spil.py Griffin-Loop-Beginner --filer
.\.venv\Scripts\python.exe spil.py Griffin-Loop-Beginner --billede .\lokalt\loop-pause.png
python ai.py data Griffin-Loop-Beginner
```

Den første kommando skal vise nul manglende filer. Den anden skal foreslå **Cross** uden at sende input. Ved fejl skal du kontrollere det valgte menupunkt, startbilledet og de to kompasbilleder. En godkendt menuprøve bekræfter kun starten.

### Kør ét forsøg

Brug [startprogrammet](opsaetning.md) eller [agenten](agent.da.md) med `Griffin-Loop-Beginner`. Lad **Restart Challenge** være markeret. Makroen tjekker to nye menubilleder, trykker én gang på Cross og kontrollerer startpositionen. Efter sidste stræk stopper den med at sende input. Hvis den stopper undervejs, skal du se på skærmen før genstart. **F9** eller en `STOP`-fil i projektmappen afbryder afspilningen.

[Ruten](../arkiv/Griffin-Loop-Beginner/Guldrunde-29-595/griffin_loop/runde.py) følger **01 → 02 → 04 → 05 → 07 → mål**. Makroen tjekker to billeder af minikortet før afgang. Nordikonet viser kameraretningen. En lyserød markør på kortets kant viser ingen afstand, så makroen skal bruge en anden positionsmåling. Ved 04 vælger den mellem [fem veje](../arkiv/Griffin-Loop-Beginner/Guldrunde-29-595/griffin_loop/afgang4.py). Den gemte runde brugte `kort`, den korte vej.

[Loggen](../arkiv/Griffin-Loop-Beginner/Guldrunde-29-595/log.json) starter ved Cross. `inputs` viser knaptryk og bevægelser med styrepindene mellem de tidsstyrede stræk. I [AI.json](../AI.json) måles hvert stræks `start_ms` fra Cross og `offset_ms` fra starten af det enkelte stræk. [Bevægelsesfilerne](../arkiv/Griffin-Loop-Beginner/Guldrunde-29-595/legs) bruger sekunder. Brug målingerne til at sammenligne forsøg. En afspilning af hele loggen ville springe billedkontrollen over.

`source_sha256` identificerer styringskoden fra selve runden. [SHA256SUMS](../SHA256SUMS) dækker de offentlige filer.

Den oprindelige runde gav guld. Den offentlige version starter fra det markerede menupunkt og lader resultatet stå på skærmen. Den er kun testet offline. [Ekstra billedkontroller](../arkiv/Griffin-Loop-Beginner/Guldrunde-29-595/griffin_loop/syn.py) dækker usædvanlige kameravinkler og blokeret udsyn. Mangler et valgfrit billede, springer makroen den sammenligning over og kan stoppe tidligere.

## Griffin Loop Intermediate

Vælg **Griffin → Loop → Intermediate** i Story Mode. Spil som Lucia i blåt med engelsk skærmtekst i 1280 × 720. Guld kræver **højst 40 sekunder**.

### Tag referencebilleder til Intermediate

Gem ubeskårne billeder i `lokalt/work/griffin/loop/`, og behold samme kameraafstand, stickindstillinger og størrelse på skærmteksten. Genbrug de ni fælles Beginner-billeder, og behold `restart.png` og `start.jpg` til Beginner. Tilføj de fjorten nødvendige billeder nedenfor, så du har 23 i alt. Koordinaterne måles fra øverste venstre hjørne af hele billedet.

| Fil | Hvad billedet skal vise |
|---|---|
| `intermediate-restart.png` | Pause i **LOOP – INTERMEDIATE** med **Restart Challenge** markeret. |
| `intermediate-start.jpg` | Start i dagslys med Lucia i blåt, den lyserøde prik ved (159, 640) og minikortets **N** ved (61, 547). |
| `intermediate-retry.jpg` | Startbilledet efter en genstart med **N** ved (35, 547). |
| `intermediate-field.jpg` | Feltet ved post 01 i området x 576–638 og y 184–262. |
| `intermediate-board.jpg` | Feltet ved post 02 i området x 700–756 og y 271–349. |
| `intermediate-side.jpg` | Den synlige venstre del af det delvist skjulte felt ved post 07 i området x 594–632 og y 318–393. |
| `intermediate-0.jpg` til `intermediate-7.jpg` | Ved post 01 bruges ét billede for hvert **Bullseyes**-tal fra 0 til 7. Tallet står ved x 1238–1247 og y 568–584. |
| `intermediate-night.jpg` | Valgfrit startbillede om natten. |

### Kontrollér og kør Intermediate

Gem et billede af pausemenuen med **Restart Challenge** markeret som `lokalt/loop-intermediate-pause.png`. Kør kommandoerne fra projektmappen.

```powershell
python spil.py Griffin-Loop-Intermediate --filer
.\.venv\Scripts\python.exe spil.py Griffin-Loop-Intermediate --billede .\lokalt\loop-intermediate-pause.png
python ai.py data Griffin-Loop-Intermediate
```

Billedtesten skal foreslå **Cross** uden at sende input. Lad **Restart Challenge** være markeret, og brug [startprogrammet](opsaetning.md#kør-én-runde-på-ps5) eller [agenten](agent.da.md#spil-ét-trin-ad-gangen) med `Griffin-Loop-Intermediate` til ét forsøg på PS5. Makroen tjekker to nye menubilleder før Cross og kontrollerer startpositionen. Den kan vente ved start, mens Focus lader op.

Makroen stopper med at sende input efter mål. Pause og genstart sker manuelt. Afbryd med **F9** eller en `STOP`-fil i projektmappen. Hvis makroen stopper før mål, skal du se på skærmen igen før næste input.

Ved 01 aflæser [styringen af hjulet](../arkiv/Griffin-Loop-Intermediate/Guldrunde-37-527/griffin_loop/hjul.py) Bullseyes-tælleren, før den aktiverer Focus. [Rutestyringen](../arkiv/Griffin-Loop-Intermediate/Guldrunde-37-527/griffin_loop/poster.py) kontrollerer minikortet før afgang fra hver post. Den gemte runde brugte `dyb4` fra 03 og `midt-bue` fra 04. De ekstra skridt ved 05 og 07 står i `inputs`. De to `frame_pose`-målinger ved hver af posterne 03 og 05 er aflæst offline på gemte billeder.

De syv stræk fulgte **01 → 02 → 03 → 04 → 05 → 07 → mål**. [Bevægelsesfilerne](../arkiv/Griffin-Loop-Intermediate/Guldrunde-37-527/legs) bruger sekunder. [AI.json](../AI.json) viser aflæsninger fra [loggen](../arkiv/Griffin-Loop-Intermediate/Guldrunde-37-527/log.json) i `runs` og knaptryk og bevægelser med styrepindene i `inputs`. Tiderne for hændelser og input samt hvert stræks `start_ms` måles i millisekunder fra første stræk. Hvert `offset_ms` måles fra starten af det enkelte stræk. Brug loggen til at sammenligne forsøg, og lad makroen styre efter spilbilledet under afspilning.

Aflæs medaljen og **TIME** efter mål. **BEST TIME** kan stamme fra et tidligere forsøg. Afspilning af den offentlige version på PS5 fra den markerede menu er endnu ikke verificeret.

## Griffin Loop Advanced

Vælg **Griffin → Loop → Advanced** i Story Mode på PS5 som Lucia i blåt. Sæt spilsproget til engelsk, og brug ubeskårne billeder på 1280 × 720. Sæt spillet på pause med **Restart Challenge** markeret. Følg [opsætningen til Advanced](opsaetning.md#griffin-loop-advanced), før du spiller.

### Rute og våben

Banen har 32 skiver fordelt på syv poster. Spillet trækker 0,5 sekunder fra for hver bullseye og lægger 5 sekunder til for hver straf.

| Post | Våben i spillet | Skiver |
|---|---|---:|
| 01 | Tactical Rifle med kikkert | 9 |
| 02 | Pistol fra bordet | 5 |
| 03 | Pistol | 1 |
| 04 | Pistol | 5 |
| 05 | Haglgevær fra bordet | 5 |
| 06 | Haglgevær | 1 |
| 07 | Haglgevær | 6 |

Ved 01 følger makroen det roterende hjul gennem kikkerten. Den retter kameraet ind efter kompasset og følger så en [fast sekvens på 2,798 sekunder](../arkiv/Griffin-Loop-Advanced/Guldrunde-36-161/griffin_loop/til-2.json) til pistolbordet.

Fra 03 til mål aflæser [rutekoden](../arkiv/Griffin-Loop-Advanced/Guldrunde-36-161/griffin_loop/vej.py) kompasset og de lyserøde og røde prikker på minikortet. Den beregner Lucias position mellem billederne og justerer begge styrepinde under løbet. Kameraet bevæges i trin på 1/29,97 sekund.

Ved 03–07 kobler makroen hver pil til en skive på minikortet. Den venter på, at sigtet falder til ro, og kontrollerer den røde midte. Ved 05 bremser den med L2 og venter på teksten om haglgeværet, før den trykker L1.

Hold øje med, hvordan Lucia løber hen til pistolbordet ved post 02. Bliver pistolen taget lidt længere fra bordet, kan det give fem straffe på i alt 25 sekunder. Hvis makroen kommer skævt ind ved bordet, så stop og se på skærmen, før du starter et nyt forsøg.

Guld kræver **højst 45 sekunder**. Aflæs medaljen og tiden for det aktuelle forsøg direkte på **COMPLETE**-skærmen. [Rundelog](../arkiv/Griffin-Loop-Advanced/Guldrunde-36-161/log.json)
