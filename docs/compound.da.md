# Griffin Compound Intermediate

[English](compound.en.md) · **Dansk** · [Makroer](../README.da.md) · [Opsætning](opsaetning.md) · [Agent](agent.da.md) · [Baner](baner.md#griffin-compound-intermediate) · [Compound Advanced](compound-advanced.da.md)

Vælg **Griffin → Compound → Intermediate** ved banebordet som Lucia i GTA VI Story Mode på PS5. Guld kræver **højst 60 sekunder**. Bliv bag den første startstreg, til Focus er fuld. Sæt spillet på pause med **Map** markeret i den engelske menu. [Makroen](../arkiv/Griffin-Compound-Intermediate/Guldrunde-56-142/griffin_compound/compound.py) fortsætter med Options. [Rundelog](../arkiv/Griffin-Compound-Intermediate/Guldrunde-56-142/log.json)

## Klargør billedkilden

Følg den [fælles HDMI-opsætning](opsaetning.md#hdmi-optagelse-til-griffin-maze). Gem hele, ubeskårne billeder på 1280 × 720 under `lokalt/work` til de fem Compound-filer nedenfor. Makroen tager selv udsnit af skiverne fra billederne.

| Fil | Billede |
|---|---|
| `griffin/compound-intermediate/map.png` | Hele pausemenuen på **COMPOUND - INTERMEDIATE** med **Map** markeret. |
| `griffin/compound-intermediate/complete.jpg` | Hele **COMPOUND - INTERMEDIATE COMPLETE** med synlig titel og resultat. |
| `griffin/compound-intermediate/finish.jpg` | Billedet før udgangen med **Reach the finish**, **Bullseyes**, **Penalties** og den lyserøde målmarkør på minikortet. Tag billedet, når de røde skivemarkører er væk. |
| `griffin/compound-intermediate/targets.png` | Første pistolpar i sigtevisning med hovedet på venstre skive omkring (553, 97) og hovedet på højre skive omkring (844, 182). |
| `griffin/compound-intermediate/stairs.png` | Parret i åbningen øverst ved trappen med hovedet på venstre skive omkring (342, 304). |

Genbrug `griffin/loop/hud.jpg`, `griffin/loop/north.jpg`, `griffin/loop/finish.jpg` og `griffin/loop/advanced-arrow.png` fra [billedlisten til Maze Advanced](maze-advanced.da.md#klargør-billedkilden). Gem et nyt billede af pausemenuen ved startstregen som `lokalt/compound-pause.png`.

```powershell
.\.venv\Scripts\python.exe spil.py Griffin-Compound-Intermediate --filer
.\.venv\Scripts\python.exe ai.py probe Griffin-Compound-Intermediate lokalt/compound-pause.png
.\.venv\Scripts\python.exe ai.py data Griffin-Compound-Intermediate
```

Prøven skal foreslå **Options**. Følg [PS5-opsætningen](opsaetning.md#kør-én-runde-på-ps5), og sæt `GTA6_CAPTURE_INDEX` i samme terminal som makroen.

```powershell
$clientPath = (Read-Host "psconnector.py").Trim().Trim('"')
.\.venv\Scripts\python.exe spil.py Griffin-Compound-Intermediate --live "$clientPath"
```

## Rute

[Ruten](../arkiv/Griffin-Compound-Intermediate/Guldrunde-56-142/griffin_compound/route.py) kombinerer punkter på minikortet og drej efter kompasset med tidsstyrede skridt gennem gangene. [Sigtekoden](../arkiv/Griffin-Compound-Intermediate/Guldrunde-56-142/griffin_compound/aim.py) kobler hver rød prik på minikortet til en pil eller en skive. Den korrigerer for afstand og rekyl og tjekker nye billeder før næste skud.

Loggen dækker ét forsøg med en pause efter det sidste par skiver. De to inputlister har hvert sit ur. Den offentlige makro tjekker målteksten direkte og fortsætter uden den pause. Sammenhængende afspilning er kun testet offline.

| Poster | Våben og handling |
|---|---|
| 01–02 | Tag **Gil's Kalinga .50 Pistol**, som målteksten kalder **Fairview Kalinga .50**. Skyd det første par, og drej til højre mod gruppen ved vinduet. Makroen kan bruge Focus ved 02. |
| 03–07 | Tag riflen **Duke 556 Assault Rifle**. Skyd gruppen ved bordet, gå op ad trappen, og skyd grupperne ved åbningen og gelænderet. Fortsæt gennem gangen til det sidste riffelpar. Makroen kan bruge Focus ved 06. |
| 08–10 | Tag haglgeværet **Moreland 850 Shotgun**. Skyd de overlappende skiver ved gelænderet, den enkelte skive rundt om hjørnet og det sidste par. Makroen kan bruge Focus ved 10. |
| Mål | Makroen følger den lyserøde markør til udgangen ved trappen, når de sidste skiver er væk, og den kan aflæse **Reach the finish**. Makroen stopper, hvis den ikke kan bekræfte, at banen er fri. |

Aflæs medaljen og tiden på den nye **COMPOUND - INTERMEDIATE COMPLETE**-skærm. Afbryd makroen med F9, Ctrl+C eller STOP-filen. Stopper den før tid, så se på et nyt billede før næste input.
