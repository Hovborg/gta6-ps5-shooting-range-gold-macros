# Griffin Maze Advanced

[English](maze-advanced.en.md) · **Dansk** · [Makroer](../README.da.md) · [Opsætning](opsaetning.md) · [Agent](agent.da.md) · [Baner](baner.md#griffin-maze-advanced) · [Maze Intermediate](maze.da.md)

Vælg **Griffin → Maze → Advanced** som Lucia i GTA VI Story Mode på PS5. Guld kræver **højst 35 sekunder**. [Makroen](../arkiv/Griffin-Maze-Advanced/Guldrunde-34-618/griffin_maze_advanced/advanced.py) aflæser minikort og skiver under hele løbet. [Rundeloggen](../arkiv/Griffin-Maze-Advanced/Guldrunde-34-618/log.json) starter på **Map** og indeholder højre efterfulgt af Cross. Start afspilning med **Restart Challenge** markeret. Makroen styrer og sigter efter det aktuelle billede.

## Klargør billedkilden

Den oprindelige runde brugte PsConnector til controllerinput og en RØDE Streamer X til HDMI-optagelse i 1080p60. Den offentlige makro bruger OpenCV til at hente hele billedet fra en ekstern Windows DirectShow-enhed og skalere det til 1280 × 720. OpenCV og NumPy aflæser spilbilledet, og SciPy hjælper med at koble markører til skiver. Brug engelsk HUD og et ubeskåret farvebillede.

Gem filerne under `lokalt/work`. Tag slutbilledet fra et gennemført forsøg på Advanced.

| Fil | Billede |
|---|---|
| `griffin/maze-advanced/restart.png` | Hele pausemenuen på **MAZE - ADVANCED** med **Restart Challenge** markeret. |
| `griffin/maze-advanced/complete.jpg` | Hele **MAZE - ADVANCED COMPLETE** med synlig titel og resultat. |
| `griffin/loop/hud.jpg` | En igangværende runde med **Bullseyes** og **Penalties** synlige. |
| `griffin/loop/north.jpg`, `griffin/loop/finish.jpg` | Hele [referencebilleder fra Loop](loop.da.md#gem-de-11-referencebilleder) med minikortets N centreret ved henholdsvis (129, 547) og (163, 702). |
| `griffin/loop/advanced-arrow.png` | Udsnit i farver på 29 × 21 med den røde pil over en skive i midten. |

Gem et nyt billede af pausemenuen som `lokalt/maze-advanced-pause.png`. Kontrollér filerne og første input offline.

```powershell
.\.venv\Scripts\python.exe spil.py Griffin-Maze-Advanced --filer
.\.venv\Scripts\python.exe ai.py probe Griffin-Maze-Advanced lokalt/maze-advanced-pause.png
.\.venv\Scripts\python.exe ai.py data Griffin-Maze-Advanced
```

Prøven skal foreslå **Cross**. Følg [PS5-opsætningen](opsaetning.md#kør-én-runde-på-ps5), og brug kommandoen herunder til afspilning. Angiv heltalsindekset i Windows DirectShow for din HDMI-optageenhed i 1080p60. Kontrollér, at enheden viser PS5, og luk andre programmer, der bruger den. Makroen får billeder fra enheden og sender controllerinput gennem PsConnector.

```powershell
$env:GTA6_CAPTURE_INDEX = (Read-Host "DirectShow-indeks for optageenheden").Trim()
$clientPath = (Read-Host "psconnector.py").Trim().Trim('"')
.\.venv\Scripts\python.exe spil.py Griffin-Maze-Advanced --live "$clientPath"
```

## Rute

Makroen trykker én gang på Cross og venter bag startstregen på fuld Focus. Små kamerabevægelser holder visningen aktiv imens. Spillets ur starter, når Lucia krydser stregen.

| Post | Våben og handling |
|---|---|
| 01–02 | Rund den første væg til venstre, og tag **Gil's Kalinga .50 Pistol**, som målteksten kalder **Fairview Kalinga .50**. Ryd fire skiver. Rund næste væg, genlad undervejs, og ryd fem skiver mere. |
| 03 | Tag haglgeværet **Moreland 850 Shotgun**. Brug de røde prikker på minikortet til at finde de fire skiver. |
| 04 | Tag riflen **Duke 556 Assault Rifle**. Hold L2, og tryk samtidig på L3 og R3 for at aktivere Focus. Makroen bruger riflens almindelige sigte og aflæser de røde pile og træffelterne under dem til alle otte skiver. |
| 05 | Drej til højre, og gå skråt frem mod venstre ind i åbningen i ca. 0,68 sekunder. Brug samme riffel til de tre hovedskiver. Makroen venter på frit udsyn, når tidsbonussen dækker en pil, og kontrollerer for resterende røde markører. |
| Mål | En markør i højre kant af minikortet viser kun retningen. Makroen starter fra den anslåede position ved 05, følger markøren til åbningen ved END-væggen og styrer ind i det lyserøde målfelt i almindeligt løb. |

Aflæs medaljen og tiden på den nye **MAZE - ADVANCED COMPLETE**-skærm. Stopper makroen før tid, så se på et nyt billede før næste input. Afbryd med F9, Ctrl+C eller STOP-filen. Den offentlige version er kun testet offline.
