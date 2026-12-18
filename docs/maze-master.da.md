# Griffin Maze Master

[English](maze-master.en.md) · **Dansk** · [Makroer](../README.da.md) · [Opsætning](opsaetning.md) · [Agent](agent.da.md) · [Baner](baner.md#griffin-maze-master) · [Maze Intermediate](maze.da.md) · [Maze Advanced](maze-advanced.da.md)

Vælg **Griffin → Maze → Master** som Lucia i GTA VI Story Mode på PS5. Guld kræver **højst 40 sekunder**. Start [makroen](../arkiv/Griffin-Maze-Master/Guldrunde-35-788/griffin_maze_master/master.py) med **Restart Challenge** markeret i den engelske pausemenu.

## Klargør billedkilden

Følg den [fælles HDMI-opsætning](opsaetning.md#hdmi-optagelse-til-griffin-maze). Gem disse billeder på 1280 × 720 i `lokalt/work`. Slutbilledet kan tages fra et vilkårligt gennemført forsøg på Master.

| Fil | Billede |
|---|---|
| `griffin/maze-master/restart.png` | Hele pausemenuen på **MAZE - MASTER** med **Restart Challenge** markeret. |
| `griffin/maze-master/complete.jpg` | Hele **MAZE - MASTER COMPLETE** med synlig titel og resultat. |

Genbrug de fire Loop-filer fra [billedlisten til Maze Advanced](maze-advanced.da.md#klargør-billedkilden). Gem et nyt billede af den markerede Master-menu som `lokalt/maze-master-pause.png`, og kontrollér første input offline.

```powershell
.\.venv\Scripts\python.exe spil.py Griffin-Maze-Master --filer
.\.venv\Scripts\python.exe ai.py probe Griffin-Maze-Master lokalt/maze-master-pause.png
.\.venv\Scripts\python.exe ai.py data Griffin-Maze-Master
```

Prøven skal foreslå **Cross**. Følg [PS5-opsætningen](opsaetning.md#kør-én-runde-på-ps5), og sæt `GTA6_CAPTURE_INDEX` som vist i den fælles HDMI-opsætning. Kør følgende i samme terminal.

```powershell
$clientPath = (Read-Host "psconnector.py").Trim().Trim('"')
.\.venv\Scripts\python.exe spil.py Griffin-Maze-Master --live "$clientPath"
```

## Rute

Makroen trykker én gang på Cross og venter bag startstregen på fuld Focus. Spillets ur starter, når Lucia krydser stregen. Makroen styrer efter minikortet og sigter efter det ene træffelt på hver skive.

| Post | Våben og handling |
|---|---|
| 01–02 | Rund den første væg til venstre, og tag **Gil's Kalinga .50 Pistol**, som målteksten kalder **Fairview Kalinga .50**. Skyd de fire kropsfelter ved 01. Genlad på vej til 02, hvor de to yderste af de fem skiver har hovedfelter, og de tre midterste har kropsfelter. |
| 03 | Tag haglgeværet **Moreland 850 Shotgun**. Brug de røde prikker på minikortet til at finde de fire skiver med kropsfelter. |
| 04 | Tag riflen **Duke 556 Assault Rifle**. Hold L2, og tryk samtidig på L3 og R3 for at aktivere Focus. Følg de røde pile til træffelterne på de otte skiver. |
| 05 | Drej til højre, og gå skråt frem mod venstre ind i åbningen i ca. 0,68 sekunder. Brug samme riffel til de tre hovedskiver. Makroen kontrollerer for røde markører, når tidsbonussen dækker en pil. |
| Mål | Følg minikortet til åbningen ved END-væggen, og løb ind i det lyserøde målfelt. En markør i kanten af minikortet viser kun retningen. |

Den arkiverede runde kørte i måletilstand for at registrere rekyl. Makroen bevarer ventetiderne, inden den retter sigtet igen. De er 0,60 sekunder fra det første skud ved 01 og 02 og 0,88 sekunder fra det første skud ved 03. [Rundeloggen](../arkiv/Griffin-Maze-Master/Guldrunde-35-788/log.json) starter på **Map** med højre efterfulgt af Cross. Den oprindelige runde brugte PsConnector til input og en RØDE Streamer X til HDMI-optagelse i 1080p60, skaleret til 1280 × 720.

Aflæs medaljen og tiden på den nye **MAZE - MASTER COMPLETE**-skærm. Afbryd makroen med F9, Ctrl+C eller STOP-filen. Stopper den før tid, så se på et nyt billede før næste input. Den offentlige version er kun testet offline.
