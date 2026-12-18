# Installation på Windows

[English](setup.en.md) · **Dansk** · [Makroer](../README.da.md) · [Baner](baner.md)

Du skal bruge Python 3.14. Til liveafspilning skal du også bruge en PS5 med GTA VI, PsConnector og egne referencebilleder. Makroerne forventer et fuldt billede på 1280 × 720 uden beskæring.

## Hent projektet

```powershell
git clone https://github.com/Hovborg/gta6-ps5-shooting-range-gold-macros.git
cd gta6-ps5-shooting-range-gold-macros
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Du kan også vælge **Code → Download ZIP** på GitHub. Pak filen ud og kør de sidste to kommandoer fra projektmappen.

Kør resten af kommandoerne i PowerShell fra mappen med `spil.py`. Opret først mappen til dine lokale filer.

```powershell
New-Item -ItemType Directory -Force .\lokalt\work | Out-Null
```

## Prøv uden PS5

```powershell
python baner.py tjek
python baner.py vis Cops-Master
python baner.py trin 6
python spil.py Zombie-Beginner --filer
```

`tjek` kontrollerer arkivet. `vis` finder kode og log. `trin` viser et Saloon-trin. `--filer` viser de lokale billeder, der skal bruges til den valgte bane.

Gem et skærmbillede på 1280 × 720 fra en pointrunde som `lokalt/point.png`. Sørg for, at hele pointpanelet er synligt. Du kan aflæse point, før du har samlet referencebillederne.

```powershell
.\.venv\Scripts\python.exe baner.py aflaes .\lokalt\point.png
```

Et spørgsmålstegn betyder, at feltet ikke kunne aflæses sikkert. Medaljemenuer og Markets sluttider har en anden opbygning.

## Kalibrering

Stierne fra `--filer` starter i `lokalt/work`. Har du allerede dine referencebilleder et andet sted, kan du angive mappen med `--data` i `spil.py`. Hold billeder, profiler og registreringsoplysninger uden for Git. Opret ikke `work` direkte i projektroden.

| Undermappe | Indhold |
|---|---|
| `timing_live/` | Menuer, pointpaneler, figurer og banebilleder. Brug stierne fra `--filer`. |
| `ranch/` | Market-scener og ure samt Saloon-menuer og cifre til tælleren. |
| `fruitclock/` | Lokalt byggede Market-filer til ur og medaljefelter. |
| `griffin/loop/` | Lokale referencebilleder til Griffin Loop Beginner, Intermediate og Advanced. |
| `griffin/hook/` | Referencer til pausemenu, resultatskærm og våbenopsamling i Griffin Hook Beginner. |
| `griffin/maze/` | Referencer til pausemenu og resultatskærm i Griffin Maze Intermediate. Bruger også fire fælles Loop-referencer. |
| `griffin/maze-advanced/` | Referencer til pausemenu og resultatskærm i Griffin Maze Advanced. Bruger de samme fire Loop-referencer som Intermediate. |
| `griffin/maze-master/` | Referencer til pausemenu og resultatskærm i Griffin Maze Master. Bruger de samme fire Loop-referencer som Advanced. |
| `griffin/compound-intermediate/` | Referencer til pausemenu, resultatskærm, måltekst og skiver i Griffin Compound Intermediate. Bruger også fire fælles Loop-referencer. |
| `griffin/compound-advanced/` | Referencer til genstart, resultatskærm og det første pistolpar i Griffin Compound Advanced. Bruger også fire fælles Loop-referencer. |
| `griffin/compound-master/` | Referencer til pausemenu, resultatskærm og 16 udsnit af skivernes træffelter. Bruger også fire fælles Loop-referencer. |
| `griffin/villa/` | Start-, genstarts- og resultatbilleder, udsnit af skiver og pil samt et alternativt kompas-N. Bruger også tre fælles Loop-referencer. |
| `zombie_advanced/` | Referencer til resultatskærm, kompas, HUD og figurer i Zombie Advanced. |
| `zombie_master/` | Referencer til resultatskærm, kompas, HUD og figurer i Zombie Master. |

### Griffin Loop Beginner

Vælg **Griffin Loop Beginner** som Lucia i blåt. Sæt spilsproget til engelsk, og brug et ubeskåret billede i 720p. Kontrollér sværhedsgraden, og sæt banen på pause med **Restart Challenge** markeret.

Brug [Loop-vejledningen](loop.da.md) til at gemme dine egne referencebilleder i `lokalt/work/griffin/loop/`. Vis de forventede filer fra projektmappen, og test et billede af menuen med genstart markeret, gemt som `lokalt/loop-pause.png`.

```powershell
python spil.py Griffin-Loop-Beginner --filer
.\.venv\Scripts\python.exe spil.py Griffin-Loop-Beginner --billede .\lokalt\loop-pause.png
```

Det forventede første tryk er **Cross**. Billedtesten sender ingen input. Ved liveafspilning skal **Restart Challenge** stadig være markeret. Kør én runde, og aflæs medaljen og **TIME** på resultatskærmen efter mål. Du vælger selv en eventuel genstart.

### Griffin Loop Intermediate

Vælg **Griffin → Loop → Intermediate** i Story Mode som Lucia i blåt. Sæt spilsproget til engelsk, og brug ubeskårne billeder på 1280 × 720. Sæt banen på pause, og markér **Restart Challenge**. Følg [Intermediate-vejledningen](loop.da.md#griffin-loop-intermediate) for at tage referencebillederne. Gem et billede af menuen med genstart markeret som `lokalt/loop-intermediate-pause.png`, og afprøv det offline.

```powershell
python spil.py Griffin-Loop-Intermediate --filer
.\.venv\Scripts\python.exe spil.py Griffin-Loop-Intermediate --billede .\lokalt\loop-intermediate-pause.png
```

Det forventede første tryk er **Cross**. Lad **Restart Challenge** være markeret, når du starter ét forsøg på PS5. Aflæs medaljen og **TIME**, når makroen stopper efter mål.

### Griffin Loop Advanced

Vælg **Griffin → Loop → Advanced** i Story Mode på PS5 som Lucia i blåt. Brug engelsk HUD ved 1280 × 720 og de samme kamera-, stick- og HUD-indstillinger som ved optagelse af referencebillederne. Gem følgende i `lokalt/work/griffin/loop/`.

| Fil | Hvad du skal gemme |
|---|---|
| `advanced-restart.png` | Hele pausemenuen med **LOOP - ADVANCED** synlig og **Restart Challenge** markeret. |
| `advanced-start.jpg` | Hele billedet af Lucia ved start efter genstart. |
| `advanced-complete.jpg` | Hele billedet af skærmen med **LOOP - ADVANCED COMPLETE**. |
| `hud.jpg`, `north.jpg`, `finish.jpg` | Hele billeder med spillets aktive HUD og minikortets to **N**-placeringer fra [Beginner-vejledningen](loop.da.md#gem-de-11-referencebilleder). Genbrug dem, hvis du allerede har dem. |
| `advanced-arrow.png` | Farveudsnit på 29 × 21 centreret på en rød pil over en skive. |
| `advanced-shotgun.png` | Farveudsnit på 91 × 24 tæt om den hvide tekst for at tage haglgeværet ved 05. |

Gem de fulde billeder uden beskæring og de to PNG-udsnit uden skalering. Projektets afhængigheder omfatter SciPy til Advanced. Afspilning kræver ingen FFmpeg.

```powershell
python spil.py Griffin-Loop-Advanced --filer
.\.venv\Scripts\python.exe spil.py Griffin-Loop-Advanced --billede .\lokalt\work\griffin\loop\advanced-restart.png
```

Billedtesten skal foreslå **Cross** uden at sende input. Ved afspilning skal **Restart Challenge** stadig være markeret. Brug `Griffin-Loop-Advanced` i [startkommandoen](#kør-én-runde-på-ps5). Makroen tjekker to nye menubilleder før Cross og kontrollerer startpositionen to gange. Den kører ét forsøg og lader **COMPLETE** stå på skærmen. Den offentlige version er kun testet offline.

### Griffin 3-Point

Kør `python spil.py Griffin-3-Point-Beginner --filer`, `python spil.py Griffin-3-Point-Intermediate --filer` eller `python spil.py Griffin-3-Point-Advanced --filer`. Gem dine skærmbilleder under `timing_live/`. Tilføj `.png` til hvert filnavn nedenfor.

| Mappe eller fil | Hvad du skal gemme |
|---|---|
| `naarHunting/065518_GStart` | Aktivt ur. |
| `065607_gPointPlay/wait14`, `065907_gPointPlay/end` | Lyserød startmarkering og beskeden ved indgangen. |
| `065646_gPointPlay/go`, `065707_gPointPlay/table6` | Beskeden ved station 01 og den aktive gruppe. |
| `070300_gPointPlay/end`, `070527_gPointPlay/end`, `070824_gPointPlay/end` | Beskederne ved station 02, station 03 og målmarkeringen i den rækkefølge. |
| `070855_gPointPlay/result`, `zaPauseEnd1` | Resultatet med genstart synlig og derefter pausemenuen over resultatet. |

Til **Beginner** skal du gemme banemenu, pause og markeret genstart som `naarHunting/065454_GBegMenu`, `naarHunting/065523_GPause` og `naarHunting/065534_GRestart`.

Til **Intermediate** skal du bruge `naarHunting/065452_GIntMenu`, `072158_gPointPlay/pause` og `naarHunting/072231_GISelect` til banemenu, pause og markeret genstart. Gem resultatskærmen for Intermediate som `072323_gPointPlay/end`.

Til **Beginner og Intermediate** skal du gemme en skive som `071511_gPointPlay/a1` i det billedudsnit, som `sprites()` bruger (kolonne 617–662, række 294–367).

Til **Advanced** skal du også gemme følgende billeder.

| Fil | Hvad du skal gemme |
|---|---|
| `073220_gPointPlay/pause`, `naarHunting/073309_GARestart` | Pause i Advanced og **Restart Challenge** markeret. |
| `073220_gPointPlay/t1_a1` | Station 01 med skivefelter centreret ved (511, 309) og (640, 361). |
| `074419_gPointPlay/there3_0`, `075159_gPointPlay/there3_0` | Beskeden ved station 03. |
| `073922_gPointPlay/end` | Resultatskærmen for Advanced. |

Vælg Advanced med **Restart Challenge** markeret. Makroen venter på fuld Focus ved startmarkeringen. Ved station 03 skifter den om nødvendigt til R3-visningen og aktiverer Focus. Du kan få brug for at justere stickfølsomheden. De ændrede indstillinger fremgår ikke af rundeloggen.

Test med `--billede`, mens genstart er markeret. Se stationsskiftene i [rundeloggene](baner.md#griffin-3-point).

### Griffin Hook Beginner

Vælg **Griffin → Hook → Beginner** i Story Mode på PS5 som Lucia. Brug engelsk HUD og et ubeskåret Remote Play-billede på 1280 × 720. Sæt øvelsen på pause, og markér **Restart Challenge**. Følg [Hook-vejledningen](hook.da.md#referencebilleder) for at tage referencebillederne og teste menuen offline. Brug `Griffin-Hook-Beginner` i [startkommandoen](#kør-én-runde-på-ps5) ved afspilning.

### Griffin Maze Intermediate

Vælg **Griffin → Maze → Intermediate** i Story Mode på PS5 som Lucia. Brug engelsk HUD og et ubeskåret Remote Play-billede på 1280 × 720. Sæt øvelsen på pause, og markér **Restart Challenge**. Følg [Maze-vejledningen](maze.da.md) for at tage dine egne referencebilleder og teste menuen offline. Brug `Griffin-Maze-Intermediate` i [startkommandoen](#kør-én-runde-på-ps5) ved afspilning.

### HDMI-optagelse til Griffin Maze

Maze Advanced, Maze Master, Compound Intermediate, Compound Advanced, Compound Master og Villa Intermediate bruger en ekstern HDMI-optageenhed i 1080p60 til spilbilledet og PsConnector til controllerinput. Brug engelsk HUD og et ubeskåret farvebillede. OpenCV henter hele billedet fra DirectShow-enheden og skalerer det til 1280 × 720.

Kontrollér, at optageenheden viser PS5, og luk andre programmer, der bruger den. Angiv enhedens heltalsindeks i Windows DirectShow i samme PowerShell-terminal som makroen.

```powershell
$env:GTA6_CAPTURE_INDEX = (Read-Host "DirectShow-indeks for optageenheden").Trim()
```

### Griffin Maze Advanced

Vælg **Griffin → Maze → Advanced** som Lucia med engelsk HUD. Lad **Restart Challenge** stå markeret i pausemenuen. Følg [Advanced-vejledningen](maze-advanced.da.md) for at tage referencebilleder og teste menuen offline. Klargør [HDMI-optagelsen](#hdmi-optagelse-til-griffin-maze), og brug `Griffin-Maze-Advanced` i [startkommandoen](#kør-én-runde-på-ps5).

### Griffin Maze Master

Vælg **Griffin → Maze → Master** som Lucia med engelsk HUD. Lad **Restart Challenge** stå markeret i pausemenuen. Følg [Master-vejledningen](maze-master.da.md) for at tage referencebilleder og teste menuen offline. Klargør [HDMI-optagelsen](#hdmi-optagelse-til-griffin-maze), og brug `Griffin-Maze-Master` i [startkommandoen](#kør-én-runde-på-ps5).

### Griffin Compound Intermediate

Vælg **Griffin → Compound → Intermediate** ved banebordet som Lucia med engelsk HUD. Vent på fuld Focus bag den første startstreg, og sæt spillet på pause med **Map** markeret. Klargør [HDMI-optagelsen](#hdmi-optagelse-til-griffin-maze), og følg [Compound-vejledningen](compound.da.md) for at tage referencebilleder og kontrollere offline, at første tryk er **Options**. Brug `Griffin-Compound-Intermediate` i [startkommandoen](#kør-én-runde-på-ps5).

### Griffin Compound Advanced

Vælg **Griffin → Compound → Advanced** ved banebordet som Lucia med engelsk HUD. Lad **Restart Challenge** være markeret i pausemenuen. Klargør [HDMI-optagelsen](#hdmi-optagelse-til-griffin-maze), og følg [vejledningen til Compound Advanced](compound-advanced.da.md) for at tage referencebilleder og kontrollere offline, at første tryk er **Cross**. Brug `Griffin-Compound-Advanced` i [startkommandoen](#kør-én-runde-på-ps5).

### Griffin Compound Master

Vælg **Griffin → Compound → Master** ved banebordet som Lucia med engelsk HUD. Stå bag startstregen med kameraet mod den lyserøde barriere. Sæt spillet på pause, og markér **Map**. Følg [HDMI-opsætningen](#hdmi-optagelse-til-griffin-maze) og [vejledningen til Compound Master](compound-master.da.md). Offlineprøven skal foreslå **Options**. Brug `Griffin-Compound-Master` i [startkommandoen](#kør-én-runde-på-ps5).

### Griffin Villa Intermediate

Vælg **Griffin → Villa → Intermediate** som Lucia med engelsk HUD. Lad **Restart Challenge** være markeret i pausemenuen. Følg [HDMI-opsætningen](#hdmi-optagelse-til-griffin-maze) og [Villa-vejledningen](villa.da.md) for at gemme dine referencer og kontrollere **Cross** offline. Brug `Griffin-Villa-Intermediate` i [startkommandoen](#kør-én-runde-på-ps5).

### Saloon Beginner

Brug plads 4 på Rodgers Ranch. Kør `python spil.py Saloon-Beginner --filer` for at få billedlisten. Gem hele billeder på 1280 × 720. Filnavnene herunder ender på `.png`.

| Mappe | Hvad du skal gemme |
|---|---|
| `ranch/` | Gem den almindelige pausemenu som `taopt` og samme menu med genstart markeret som `taoptR`. |
| `ranch/` | Gem Bullseyes-tallene 0–7 i rækkefølge som `sz0p`, `sz0c`, `sz2c`, `snend`, `tr6c`, `tv8c`, `ty10c`, `ub16c`. |
| `timing_live/` | Brug `232213_round100/16c`, `232213_round100/18c` og `000905_round100/20c` til tallene 8, 9 og 10. |
| `timing_live/` | Brug `restartbase`, når tiden er udløbet, `231503_round100/result` ved gennemført bane og `zaPauseEnd1` til pausemenuen over resultatet. |
| `timing_live/` | Gem det tomme og det fyldte ikon øverst til højre som `023820_gold13/6bonusPts` og `023820_gold13/6c`. |

Til resten af billederne skal du sammenligne facaderne i `saloon()` og figurernes placering i `figures()` i [makroen](../arkiv/Saloon-Beginner/Guldrunde-4125/051900_saloonLive/saloon_play.py). Tilpas koordinaterne for billedudsnittene i din egen kopi, hvis kameraet står anderledes. Offlineprøven kontrollerer genstartsmenuen. Spilleren eller agenten skal selv bekræfte bane, niveau og plads.

### Saloon Intermediate

Brug plads 4 på Rodgers Ranch. Åbn banens pausemenu, og markér **Restart Challenge**. Kør `python spil.py Saloon-Intermediate --filer`, og gem dine egne fulde billeder på 1280 × 720 under de viste stier.

| Fil under `timing_live/` | Hvad du skal gemme |
|---|---|
| `182059_salStick/before.png` | Banens almindelige pausemenu. |
| `182059_salStick/selected.png` | Pausemenu med **Restart Challenge** markeret. |
| `182059_salStick/final.png` | Gennemført bane. |
| `naarHunting/052526_sIntRestart.png` | Skærmen med **FAILED**, når tiden er udløbet. |

Genbrug tællerbillederne, de to ikoner i `023820_gold13/` og `zaPauseEnd1.png` fra Saloon Beginner. Brug JPG-filnavnene i `CARDS` og lysvarianterne i [saloon_board.py](../arkiv/Saloon-Intermediate/Guldrunde-7675/182059_salStick/saloon_board.py). Hvis pausemenuen dækker resultatet, skal du lukke den og aflæse medaljen på resultatskærmen.

Test menuen med `python spil.py Saloon-Intermediate --billede lokalt/pause.png`. Saloon Intermediate og Hunting Master deler controllerkode. Filen `timing_live/STOP-HUNTING` stopper begge makroer.

### Saloon Advanced

Brug båsen mærket 3 og 4 på Rodgers Ranch. Spil som Lucia med Revolver, og start fra **SALOON - ADVANCED COMPLETE**, hvor **Restart** er tilgængelig. Følg [vejledningen til Saloon Advanced](saloon.da.md) for at klargøre dine egne referencer og teste resultatskærmen offline.

### Saloon Master

Brug plads 4 på Rodgers Ranch. Åbn banens pausemenu, og markér **Restart Challenge**, før du starter makroen. Kør `python spil.py Saloon-Master --filer`, og gem dine egne fulde billeder på 1280 × 720 under de viste stier.

| Fil under `timing_live/` | Hvad du skal gemme |
|---|---|
| `siCar288139879.png` | Banens almindelige pausemenu. |
| `siCar288149581.png` | Pausemenu med **Restart Challenge** markeret. |
| `185902_salStick/start.png` | Statuspanelet ved start med både Bullseyes og Penalties synlige. |
| `185902_salStick/final.png` | Skærmen med **COMPLETE**. |
| `184606_salStick/final.png` | Skærmen med **TIMEOUT**. |
| `naarHunting/052526_sIntRestart.png` | Skærmen med **FAILED**. |

Genbrug tællerbillederne for 0–10 og `zaPauseEnd1.png` fra Saloon Beginner. Til JPG-filerne skal du bruge de tre vinkler i `CAMS` i [saloon_master.py](../arkiv/Saloon-Master/Guldrunde-8350/185902_salStick/saloon_master.py). Figurernes placeringer står i `CARDS`, `CLOSE` og `gallery` i [saloon_final.py](../arkiv/Saloon-Master/Guldrunde-8350/185902_salStick/saloon_final.py).

Saloon Master deler stopfilen `timing_live/STOP-HUNTING` med Saloon Intermediate og Hunting Master. Hvis pausemenuen dækker resultatet, skal du lukke den for at aflæse medaljen.

### Alien

Brug Lucia på Rodgers Ranch. Gem to ubeskårne billeder på 1280 × 720 pr. niveau fra spillets engelske brugerflade i `lokalt/work/timing_live/alien/`.

| Niveau | Igangværende runde på pause med **Map** markeret | Tidligt i runden med ét ciffer ved **Bullseyes** |
|---|---|---|
| Beginner | `beginner-map.png` | `beginner-hud.jpg` |
| Intermediate | `intermediate-map.png` | `intermediate-hud.jpg` |
| Advanced | `advanced-map.png` | `advanced-hud.jpg` |
| Master | `master-map.png` | `master-hud.jpg` |

Start med samme **Map**-valg under en runde. Pause over resultatskærmen kan ændre kameravinklen. Offlineprøven skal foreslå `right`. Ved afspilning kontrollerer makroen **Restart Challenge** før trykket på Cross. Den kontrollerer derefter nul point, fuld tid (70 sekunder på Beginner, 75 på Intermediate, 120 på Advanced, 90 på Master) og teksten Bullseyes. Hvis billedet fryser under disse kontroller, stopper makroen. Stickindstillinger og timing påvirker resultatet. Makroen gentager ikke forsøget automatisk.

På **Advanced** og **Master** skal du lade **Map** være markeret under automatiske pauser. Makroen tjekker point og tid før pausen og efter genoptagelsen. Hvis pointene er synlige, men uret er uklart, tjekker den ét billede mere. Den stopper, hvis uret stadig er ulæseligt, eller en forkert menu er åben.

### Zombie Beginner

1. Kør `python spil.py Zombie-Beginner --filer`. Find menuudsnittene i `start()` og `scoretitle()` i [banekoden](../arkiv/Zombie-Beginner/Guldrunde-6175/zombie_Beginner.py).
2. Gem dine egne billeder af pause, genstart og resultat under de tilsvarende navne. En sti som `191439_zombiePlay/a3.png` betegner et bestemt billede i en runde.
3. Sammenlign hver post i `tiles` med dit billede. Tallene angiver centrum, halv bredde og afstand op og ned. Den sidste værdi angiver figurgruppen. Tilpas koordinaterne i en arbejdskopi, hvis motivet ligger et andet sted.
4. Gem det billede af pausemenuen, du vil teste, som `lokalt/pause.png`. `--billede` stopper før første foreslåede knaptryk og opretter ingen forbindelse til PS5.

```powershell
.\.venv\Scripts\python.exe spil.py Zombie-Beginner --filer
.\.venv\Scripts\python.exe spil.py Zombie-Beginner --billede .\lokalt\pause.png
```

### Zombie Advanced

Spil som Lucia i båsen mærket 5 og 6 på Rodgers Ranch. Kontrollér **CLASS ASSAULT RIFLE**, og start fra **ZOMBIE - ADVANCED COMPLETE**, hvor **Restart** er tilgængelig. Følg [vejledningen til Zombie Advanced](zombie.da.md) for at klargøre dine egne referencer og afprøve resultatskærmen offline.

### Zombie Master

Spil som Lucia i båsen mærket 5 og 6 på Rodgers Ranch. Kontrollér **CLASS SHOTGUN**, og brug engelsk HUD med et ubeskåret billede på 1280 × 720. Lad **ZOMBIE - MASTER COMPLETE** stå med **Restart** tilgængelig. Følg [vejledningen til Zombie Master](zombie-master.da.md) for at kalibrere til haglgeværet i `lokalt/work/zombie_master/` og afprøve startskærmen offline.

### Hunting og Cops & Robbers

Gem tre billeder i `timing_live`. Brug `enkelt.png` med et encifret Bullseyes-tal, `dobbelt.png` med et tocifret tal og `resultat.png` med afslutningsoverskrift og genstartsfelt. Har du allerede en `saloon315.npz`, bruger programmet den sammen med `000905_round100/20c.png`. Cops indlæser også Hunting-skabeloner ved opstart.

### Hunting Master

Brug plads 6 på Rodgers Ranch. Åbn banens pausemenu, og markér **Restart Challenge**. Kør `python spil.py Hunting-Master --filer` for at se navnene på de nødvendige referencebilleder.

Gem dine egne ubeskårne billeder på 1280 × 720 i `timing_live/` under de viste stier. Gem menuen med markeret genstart som `huntMasterRetry.png`. Følg de angivne filendelser `.png` og `.jpg`, når du gemmer billeder af sceneskift og skiftende lys.

Makroen er kalibreret med ændrede stickindstillinger og kan kræve tilpasning til dine. Test menuen med markeret genstart med `--billede` før afspilning. Hvis pausemenuen dækker resultatet, skal du lukke den og aflæse medaljen på resultatskærmen.

### Market

Brug billednavnene i `CHAR_SAMPLES` og `SCENE_SAMPLES` i [byggeprogrammet](../motor/build_references.py). Læg billederne i `lokalt/work/ranch` og angiv de viste tider i `ground_truth.txt`. Skriv billednavn uden filtype, mellemrum og fem cifre for millisekunder. [Se formatet](../motor/ground_truth.example.txt).

Advanced og Master bruger desuden `timing_live/033816_advanced/g5.png` og `timing_live/advancedStage1.png`. Byg filerne fra standardmappen med følgende kommandoer. De overskriver ikke eksisterende filer.

```powershell
.\.venv\Scripts\python.exe motor\build_references.py
.\.venv\Scripts\python.exe motor\build_advanced_refs.py
```

## Kør én runde på PS5

1. Aktivér [Remote Play](https://www.playstation.com/da-dk/remote-play/) på din PS5.
2. Hent og udpak [PsConnector v0.0.1-dev.2 til Windows](https://github.com/loykin/psconnector/releases/tag/v0.0.1-dev.2). Forbind konsollen i `psconnector-view` efter [klientens vejledning](https://github.com/loykin/psconnector).
3. Vælg banen og sværhedsgraden i GTA VI Story Mode. Lad banens **COMPLETE**-skærm stå med **Restart** tilgængelig på Zombie Advanced, Zombie Master og Saloon Advanced. Markér **Map** i pausemenuen på Alien, [Compound Intermediate](#griffin-compound-intermediate) og [Compound Master](#griffin-compound-master). Markér genstart i pausemenuen på de øvrige baner. Kontrollér, at ingen andre programmer styrer konsollen.
4. Test menuen med `--billede`. Kontrollér, at det foreslåede controllerinput passer til den valgte menu.
5. Kør kommandoerne herunder for Zombie Beginner. Indsæt den fulde sti til `python/psconnector.py` fra din udpakkede PsConnector-mappe, når PowerShell spørger.

```powershell
$clientPath = (Read-Host "psconnector.py").Trim().Trim('"')
.\.venv\Scripts\python.exe spil.py Zombie-Beginner --live "$clientPath"
```

Programmet kontrollerer klientfilens SHA-256 og bruger `127.0.0.1` på port `8650`. Kun `--live` aktiverer controllerinput. Brug kun makroen inde i den valgte Story Mode-øvelse.

**Stop** ved at holde F9 nede, trykke Ctrl+C eller oprette filen `STOP` i projektroden. Makroen reagerer ved næste kontrol. Se efter, om øvelsen stadig kører. Ved planlagt pause kan du genoptage øvelsen og lade tiden løbe ud. Kontrollér medaljen på resultatskærmen.

Billeder og `status.json` fra nye forsøg gemmes lokalt i `lokalt/runder`. En fuld filliste garanterer ikke korrekt billedgenkendelse. Et stillbillede kan teste det første foreslåede knaptryk. Under afspilning kontrollerer Saloon og 3-Point også, at videobilledet ændrer sig. Fuld liveafspilning efter installation på en anden pc er ikke verificeret.
