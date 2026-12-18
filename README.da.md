# GTA 6 · Makroer til skydebanerne på PS5

[English](README.md) · **Dansk** · [Installation](docs/opsaetning.md) · [AI-agent](docs/agent.da.md) · [Baner og rundelogge](docs/baner.md)

[Griffin Loop](#griffin-loop) · [Griffin 3-Point](#griffin-3-point) · [Griffin Hook](#griffin-hook) · [Griffin Maze](#griffin-maze) · [Griffin Compound](#griffin-compound) · [Griffin Villa](#griffin-villa) · [Rodgers Ranch](#makroer-til-rodgers-ranch)

Makroerne kører på Windows og styrer GTA VI Story Mode via PS5 Remote Play. De bruger billeder på 1280 × 720 til at kontrollere startmenuen. De fleste følger også spillets ur, point eller figurer undervejs.

**Du skal bruge egne referencebilleder til afspilning.** Se [opsætning og kalibrering](docs/opsaetning.md), før du starter en makro.

## Makroer til Griffin

### Griffin Loop

| Python-makro | Banenavn | Guldkrav | Rundelog |
|---|---|---:|---|
| [Griffin Loop Beginner](arkiv/Griffin-Loop-Beginner/Guldrunde-29-595/griffin_loop/spil.py) | `Griffin-Loop-Beginner` | 30 s | [Log](arkiv/Griffin-Loop-Beginner/Guldrunde-29-595/log.json) |
| [Griffin Loop Intermediate](arkiv/Griffin-Loop-Intermediate/Guldrunde-37-527/griffin_loop/spil.py) | `Griffin-Loop-Intermediate` | 40 s | [Log](arkiv/Griffin-Loop-Intermediate/Guldrunde-37-527/log.json) |
| [Griffin Loop Advanced](arkiv/Griffin-Loop-Advanced/Guldrunde-36-161/griffin_loop/spil.py) | `Griffin-Loop-Advanced` | 45 s | [Log](arkiv/Griffin-Loop-Advanced/Guldrunde-36-161/log.json) |

Spil som Lucia i blåt. Markér **Restart Challenge**, og lad menuen stå åben. Aflæs medaljen og tiden for det aktuelle forsøg på resultatskærmen. De offentlige Loop-makroer er kun testet offline.

[Opsætning og rute for Beginner](docs/loop.da.md#griffin-loop-beginner) · Makroen tjekker minikortet før afgang fra hver post. Ved 04 vælger den vejen til 05 ud fra to aflæsninger.

[Opsætning og rute for Intermediate](docs/loop.da.md#griffin-loop-intermediate) · Makroen følger hjulet ved 01, stopper også ved 03 og tjekker minikortet før hvert løbestræk.

[Opsætning og rute for Advanced](docs/loop.da.md#griffin-loop-advanced) · Tactical Rifle med kikkert ved 01, pistol ved 02–04 og haglgevær ved 05–07. Makroen følger minikortet fra 03 til mål.

### Griffin 3-Point

| Python-makro | Banenavn | Guldkrav | Rundelog |
|---|---|---:|---|
| [Griffin 3-Point Beginner](arkiv/Griffin-3-Point-Beginner/Guldrunde-29-715/071959_gPointPlay/griffin_points.py) | `Griffin-3-Point-Beginner` | 30 s | [Del 1](arkiv/Griffin-3-Point-Beginner/Guldrunde-29-715/071918_gPointPlay/status.json) · [Del 2](arkiv/Griffin-3-Point-Beginner/Guldrunde-29-715/071959_gPointPlay/status.json) |
| [Griffin 3-Point Intermediate](arkiv/Griffin-3-Point-Intermediate/Guldrunde-27-708/073029_gPointPlay/griffin_points.py) | `Griffin-3-Point-Intermediate` | 30 s | [Log](arkiv/Griffin-3-Point-Intermediate/Guldrunde-27-708/073029_gPointPlay/status.json) |
| [Griffin 3-Point Advanced](arkiv/Griffin-3-Point-Advanced/Guldrunde-30-488/advanced.py) | `Griffin-3-Point-Advanced` | 40 s | [Log](arkiv/Griffin-3-Point-Advanced/Guldrunde-30-488/run.json) |

**3-Point Beginner** · De [to logge](docs/baner.md#griffin-3-point) dækker ét forsøg med pause ved station 02. Afspilningen bruger den reviderede kode fra start. Guld i ét uafbrudt forsøg er ikke verificeret.

**3-Point Intermediate** · Gem Focus til station 03. Brug sluttiden fra resultatskærmen.

**3-Point Advanced** · Start med fuld Focus. Makroen bruger R3-visningen ved station 03. [Tjek dine stickindstillinger](docs/opsaetning.md#griffin-3-point), hvis bevægelserne rammer ved siden af.

### Griffin Hook

| Python-makro | Banenavn | Guldkrav | Rundelog |
|---|---|---:|---|
| [Griffin Hook Beginner](arkiv/Griffin-Hook-Beginner/Guldrunde-20-201/griffin_hook/spil.py) | `Griffin-Hook-Beginner` | 25 s | [Log](arkiv/Griffin-Hook-Beginner/Guldrunde-20-201/log.json) |

Spil som Lucia med engelsk HUD. Markér **Restart Challenge**. Makroen kører ét forsøg uden pause eller omforsøg. Aflæs medaljen og tiden på **HOOK - BEGINNER COMPLETE**. Den offentlige makro er kun testet offline. [Opsætning og rute til Hook](docs/hook.da.md)

### Griffin Maze

| Python-makro | Banenavn | Guldkrav | Rundelog |
|---|---|---:|---|
| [Griffin Maze Intermediate](arkiv/Griffin-Maze-Intermediate/Guldrunde-34-277/griffin_maze/spil.py) | `Griffin-Maze-Intermediate` | 35 s | [Log](arkiv/Griffin-Maze-Intermediate/Guldrunde-34-277/log.json) |
| [Griffin Maze Advanced](arkiv/Griffin-Maze-Advanced/Guldrunde-34-618/griffin_maze_advanced/advanced.py) | `Griffin-Maze-Advanced` | 35 s | [Log](arkiv/Griffin-Maze-Advanced/Guldrunde-34-618/log.json) |
| [Griffin Maze Master](arkiv/Griffin-Maze-Master/Guldrunde-35-788/griffin_maze_master/master.py) | `Griffin-Maze-Master` | 40 s | [Log](arkiv/Griffin-Maze-Master/Guldrunde-35-788/log.json) |

Spil som Lucia i **Maze → Intermediate** med **Restart Challenge** markeret i pausemenuen. Brug pistolen **Fairview Kalinga .50** ved 01–02, haglgeværet **Kozlov KVGA-12** ved 03 og riflen **Hillinger M306** ved 04–05. Makroen venter på fuld Focus bag startstregen, aktiverer Focus ved 04 og skyder skiverne ved 05 fra samme bord. Den følger det lyserøde felt i mål. Aflæs selv medaljen og tiden på den nye **MAZE - INTERMEDIATE COMPLETE**-skærm. Den offentlige makro er kun testet offline. [Opsætning og rute til Maze](docs/maze.da.md)

I **Maze → Advanced** starter du som Lucia med **Restart Challenge** markeret og en HDMI-optageenhed tilsluttet i 1080p60. Brug **Fairview Kalinga .50** ved 01–02, **Moreland 850 Shotgun** ved 03 og **Duke 556 Assault Rifle** ved 04–05. Makroen bruger Focus ved 04 og går ind i åbningen til 05. Aflæs medaljen og tiden på **MAZE - ADVANCED COMPLETE**. Den offentlige version er kun testet offline. [Opsætning og rute til Advanced](docs/maze-advanced.da.md)

I **Maze → Master** starter du som Lucia med **Restart Challenge** markeret og samme HDMI-opsætning. Brug pistolen **Fairview Kalinga .50** ved 01–02, **Moreland 850 Shotgun** ved 03 og **Duke 556 Assault Rifle** ved 04–05. Hver skive har ét træffelt. Makroen bruger Focus ved 04. Aflæs medaljen og tiden på **MAZE - MASTER COMPLETE**. Den offentlige version er kun testet offline. [Opsætning og rute til Master](docs/maze-master.da.md)

### Griffin Compound

| Python-makro | Banenavn | Guldkrav | Rundelog |
|---|---|---:|---|
| [Griffin Compound Intermediate](arkiv/Griffin-Compound-Intermediate/Guldrunde-56-142/griffin_compound/compound.py) | `Griffin-Compound-Intermediate` | 60 s | [Log](arkiv/Griffin-Compound-Intermediate/Guldrunde-56-142/log.json) |
| [Griffin Compound Advanced](arkiv/Griffin-Compound-Advanced/Guldrunde-41-320/griffin_compound_advanced/compound.py) | `Griffin-Compound-Advanced` | 45 s | [Log](arkiv/Griffin-Compound-Advanced/Guldrunde-41-320/log.json) |
| [Griffin Compound Master](arkiv/Griffin-Compound-Master/Guldrunde-54-953/griffin_compound_master/compound.py) | `Griffin-Compound-Master` | 55 s | [Log](arkiv/Griffin-Compound-Master/Guldrunde-54-953/log.json) |

Vælg **Compound → Intermediate** ved banebordet som Lucia. Sæt spillet på pause bag startstregen med fuld Focus og **Map** markeret. Makroen fortsætter med Options og bruger HDMI-optagelse i 1080p60 til at følge minikortet og kontrollere skiverne.

Brug **Gil's Kalinga .50 Pistol** ved 01–02, **Duke 556 Assault Rifle** ved 03–07 og **Moreland 850 Shotgun** ved 08–10. Aflæs medaljen og tiden på **COMPOUND - INTERMEDIATE COMPLETE**. Den offentlige makro er kun testet offline. [Opsætning og rute til Compound](docs/compound.da.md)

På **Compound → Advanced** skal du starte som Lucia med **Restart Challenge** markeret og en HDMI-optageenhed i 1080p60 tilsluttet. Brug **Duke 1922** ved 01–04, **Duke 556 Assault Rifle** ved 05–06 og **Kozlov KVGA-12** ved 07–09. Makroen bruger Focus ved 09. Den offentlige version er kun testet offline. [Opsætning og rute til Advanced](docs/compound-advanced.da.md)

På **Compound → Master** skal du stå som Lucia bag startstregen med kameraet mod den lyserøde barriere og **Map** markeret i pausemenuen. Brug HDMI-optagelse i 1080p60. Brug **Duke 1922** ved 01–02, **Kozlov KVGA-12** ved 03–04 og **Duke 556** ved 05–07. Makroen bruger Focus på taget ved 07. Aflæs medaljen og tiden på **COMPOUND - MASTER COMPLETE**. Den offentlige version er kun testet offline. [Opsætning og rute til Compound Master](docs/compound-master.da.md)

### Griffin Villa

| Python-makro | Banenavn | Guldkrav | Rundelog |
|---|---|---:|---|
| [Griffin Villa Intermediate](arkiv/Griffin-Villa-Intermediate/Guldrunde-54-574/griffin_villa_intermediate/villa.py) | `Griffin-Villa-Intermediate` | ≥ 50 s tilbage | [Log](arkiv/Griffin-Villa-Intermediate/Guldrunde-54-574/log.json) |

Spil som Lucia på **Villa → Intermediate** med **Restart Challenge** markeret og en HDMI-optageenhed i 1080p60 tilsluttet. Brug banens riffel til alle 12 skiver. Makroen kører hele runden uden pause eller Focus. Aflæs medaljen og tiden tilbage på **VILLA - INTERMEDIATE COMPLETE**. Den offentlige makro er kun testet offline. [Opsætning og rute til Villa](docs/villa.da.md)

## Spil med en AI-agent

Giv [AI.json](AI.json) til en agent, der kan køre Python på din pc og se spilbilleder. Filen indeholder guldkrav, stier til koden og målinger fra hver understøttet bane. I [vejledningen til AI-agenten](docs/agent.da.md) finder du en besked, du kan kopiere, og en kommando, der viser, hvilke filer du mangler.

## Makroer til Rodgers Ranch

![Skydebanen Saloon på Rodgers Ranch i GTA VI](https://gta6wiki.eu/media/loc-rodgers-ranch-shooting-range-960.webp)

*Rodgers Ranch, Saloon Range · © Rockstar Games · [FP Good Game via GTA6Wiki](https://gta6wiki.eu/map/shooting-range/rodgers-ranch-shooting-range/)*

Klik på niveauet for at åbne koden. Brug banenavnet fra tredje kolonne i kommandoerne nedenfor.

| Bane | Kode | Banenavn | Guldkrav |
|---|---|---|---:|
| Cops & Robbers | [Beginner](arkiv/Cops-Beginner/Guldrunde-1300/cops_beginner_gold.py) | `Cops-Beginner` | 1200 |
| Cops & Robbers | [Intermediate](arkiv/Cops-Intermediate/Guldrunde-1800/copsInt_gold.py) | `Cops-Intermediate` | 1750 |
| Cops & Robbers | [Advanced](arkiv/Cops-Advanced/Guldrunde-3000/copsAdv_gold.py) | `Cops-Advanced` | 3000 |
| Cops & Robbers | [Master](arkiv/Cops-Master/Guldrunde-5000/copsMaster_gold.py) | `Cops-Master` | 5000 |
| Market | [Intermediate](arkiv/Market-Intermediate/Kildekopi/fruitplay.py) | `Market-Intermediate` | 8 s |
| Market | [Advanced](arkiv/Market-Advanced/Guldrunde-10-916/advanced.py) | `Market-Advanced` | 12 s |
| Market | [Master](arkiv/Market-Master/Guldrunde-13-660/master.py) | `Market-Master` | 15 s |
| Hunting | [Beginner](arkiv/Hunting-Beginner/Guldrunde-2550/hunt.py) | `Hunting-Beginner` | 2500 |
| Hunting | [Intermediate](arkiv/Hunting-Intermediate/Guldrunde-5000/hunt_int.py) | `Hunting-Intermediate` | 5000 |
| Hunting | [Advanced](arkiv/Hunting-Advanced/Guldrunde-8150/hunt_int.py) | `Hunting-Advanced` | 8000 |
| Hunting | [Master](arkiv/Hunting-Master/Guldrunde-10200/170943_HMStick/round_options.py) | `Hunting-Master` | 10000 |
| Zombie | [Beginner](arkiv/Zombie-Beginner/Guldrunde-6175/zombie_Beginner.py) | `Zombie-Beginner` | 6000 |
| Zombie | [Intermediate](arkiv/Zombie-Intermediate/Guldrunde-6200/zombie_Intermediate.py) | `Zombie-Intermediate` | 6000 |
| Zombie | [Advanced](arkiv/Zombie-Advanced/Guldrunde-9300/zombie/spil.py) | `Zombie-Advanced` | 8000 |
| Zombie | [Master](arkiv/Zombie-Master/Guldrunde-14825/zombie_master/master.py) | `Zombie-Master` | 10000 |
| Saloon | [Beginner](arkiv/Saloon-Beginner/Guldrunde-4125/051900_saloonLive/saloon_play.py) | `Saloon-Beginner` | 4000 |
| Saloon | [Intermediate](arkiv/Saloon-Intermediate/Guldrunde-7675/182059_salStick/saloon_board.py) | `Saloon-Intermediate` | 7500 |
| Saloon | [Advanced](arkiv/Saloon-Advanced/Guldrunde-6650/saloon/spil.py) | `Saloon-Advanced` | 6500 |
| Saloon | [Master](arkiv/Saloon-Master/Guldrunde-8350/185902_salStick/saloon_final.py) | `Saloon-Master` | 8000 |
| Alien | [Beginner](arkiv/Alien-Beginner/Guldrunde-8025/alien_beginner.py) | `Alien-Beginner` | 8000 |
| Alien | [Intermediate](arkiv/Alien-Intermediate/Guldrunde-4650/alien_intermediate.py) | `Alien-Intermediate` | 4500 |
| Alien | [Advanced](arkiv/Alien-Advanced/Guldrunde-6025/alien_advanced.py) | `Alien-Advanced` | 6000 |
| Alien | [Master](arkiv/Alien-Master/Guldrunde-14025/alien_master.py) | `Alien-Master` | 14000 |

Market måles i sekunder. De øvrige krav er point. Koden til Market Intermediate er en senere kopi. Den præcise version fra guldrunden er ukendt.

### Zombie Advanced

Spil som Lucia i båsen mærket 5 og 6 med **CLASS ASSAULT RIFLE**. Start på **ZOMBIE - ADVANCED COMPLETE**, hvor **Restart** er tilgængelig. Makroen genstarter én gang, følger de bevægelige figurer og lader det nye resultat stå på skærmen. Den offentlige makro er kun testet offline. [Opsætning til Zombie Advanced](docs/zombie.da.md) · [Rundelog](arkiv/Zombie-Advanced/Guldrunde-9300/log.json)

### Zombie Master

Spil som Lucia i båsen mærket 5 og 6 med **CLASS SHOTGUN**. Start på **ZOMBIE - MASTER COMPLETE**, hvor **Restart** er tilgængelig. Makroen genstarter én gang, sigter mellem figurer, der står tæt, og lader det nye resultat stå på skærmen. Den offentlige makro er kun testet offline. [Opsætning til Zombie Master](docs/zombie-master.da.md) · [Rundelog](arkiv/Zombie-Master/Guldrunde-14825/log.json)

### Saloon Advanced

Spil som Lucia i båsen mærket 3 og 4 med Revolver. Start på **SALOON - ADVANCED COMPLETE**, hvor **Restart** er tilgængelig. Makroen genstarter én gang, følger figurerne og tjekker point efter hvert skud. Den offentlige makro er kun testet offline. [Opsætning til Saloon Advanced](docs/saloon.da.md) · [Rundelog](arkiv/Saloon-Advanced/Guldrunde-6650/log.json)

### Sådan virker Alien-makroerne

Spil som Lucia, og [sæt banen på pause med **Map** markeret](docs/opsaetning.md#alien). Hvert knaptryk og hver bevægelse af styrepinden har et fast tidspunkt i millisekunder fra første tryk i menuen. Python tjekker skærmen ved start og omkring pauser. Forsvinder en skive tidligt, fortsætter makroen med de planlagte tryk.

**Advanced** holder to pauser. **Master** holder én på ca. 129 sekunder. Lad **Map** være markeret. Begge fortsætter automatisk. De samlede sekvenser er kun testet offline.

Brug de samme kamera- og stickindstillinger, når du tilpasser en makro.

1. Genstart fra **Map**, og test to eller tre skiver ad gangen.
2. Sammenlign efter hvert forsøg skærmbilleder af point og **Bullseyes** med loggen over tryk og bevægelser.
3. Behold de tryk og bevægelser, der virkede. Ret én ting ved første fejl, f.eks. hvor længe du holder styrepinden.
4. Prøv igen fra start, før du tilføjer de næste skiver. Når hele banen er klar, så tjek, om samme makro giver guld tre gange i træk.

Kør `python ai.py data Alien-Master` for at se guldrunden. Sammenlign de planlagte tryk og bevægelser (`inputs`) med tidspunkterne, hvor pc’en sendte dem (`timing_ms`), og pointene ved hver aflæsning (`runs`).

## Prøv en makro uden PS5

Kør fra projektmappen med Python 3.14. Første kommando viser rundeloggen. Den næste viser, hvilke billedfiler banen bruger.

```powershell
python baner.py vis Cops-Master --alle
python spil.py Cops-Master --filer
```

Følg [vejledningen](docs/opsaetning.md), og læg dine referencebilleder i `lokalt/work`. Gem et billede af pausemenuen i Cops Master på 1280 × 720 som `lokalt/pause.png`. Prøven stopper før første knaptryk.

```powershell
.\.venv\Scripts\python.exe spil.py Cops-Master --billede .\lokalt\pause.png
```

## Programmer

| Program | Funktion |
|---|---|
| [PsConnector](https://github.com/loykin/psconnector/releases/tag/v0.0.1-dev.2) | Sender controllerinput og henter forhåndsvisning fra PS5. Maze Advanced, Maze Master, Compound Intermediate, Compound Advanced, Compound Master og Villa Intermediate bruger billeder fra en ekstern HDMI-optageenhed under løbet. |
| Python 3.14 | Kører makroerne og styrer tidspunktet for hvert tryk og hver bevægelse. |
| OpenCV og NumPy | Tjekker menuer og aflæser spillets ur, point og andre oplysninger på skærmen. |
| SciPy | Kobler registrerede markører til skiver i Griffin Loop Advanced, Hook Beginner, Maze og Compound Intermediate. |
| OpenAI Codex | Hjalp med at tilpasse makroerne ved at sammenligne skærmbilleder og logge mellem forsøgene. Afspilning kræver ingen AI-konto. |
| Claude Code og FFmpeg | Brugt til at udvikle Loop Advanced og Hook Beginner og sammenholde optagelserne med tidspunkterne for controllerinput. Afspilning kræver ingen af dem. |

[Alle kodevarianter](arkiv) · [Kontrol af nye guldrunder](docs/udgivelse.md)
