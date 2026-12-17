# Zombie Master

[English](zombie-master.en.md) · **Dansk** · [Makroer](../README.da.md) · [Installation](opsaetning.md) · [AI-agent](agent.da.md) · [Baner](baner.md#zombie)

Spil som Lucia på Rodgers Ranch mellem markeringerne **5** og **6**. Vælg **Zombie → Master**, og kontrollér **CLASS SHOTGUN**. Guld kræver **10.000 point**. Brug engelsk HUD og et ubeskåret billede på 1280 × 720 fra PsConnector. Den offentlige makro er kun testet offline. [Python-makro](../arkiv/Zombie-Master/Guldrunde-14825/zombie_master/master.py) · [Rundelog](../arkiv/Zombie-Master/Guldrunde-14825/log.json)

## Lav de lokale skabeloner

Med haglgeværet ser du mere af banen end med riflen på Advanced. Hold de to kalibreringer adskilt. Python, OpenCV og NumPy danner `score.npz`, `clock.npz`, `multiplier.npz`, `backdrop.npz` og `targets.npz` ud fra dine egne billeder.

1. Gem et helt billede af **ZOMBIE - MASTER COMPLETE** med **Restart** synlig som `complete.png`. Gem et udsnit på 15 × 15 pixels med minikortets **N** i midten som `north.png`. Læg begge filer i `lokalt/work/zombie_master/`.
2. Gem prøverne i `lokalt/zombie-master-samples/`. Brug [samme udsnit til point, ur og multiplikator som på Advanced](zombie.da.md#lav-de-lokale-skabeloner). Hold **L2** inde med haglgeværet og gem hele PNG-billeder på 1280 × 720 mod venstre, midten og højre.
3. Opret `views.csv` i mappen med prøverne. Markér midten af O i NO ENTRY med referencen (870, 395) eller øverste venstre hjørne af ambulancens kasse med (1203, 372). Brug dine egne filnavne og skærmkoordinater målt fra øverste venstre hjørne. Behold punktets to referencetal.

```csv
file,x,y,ref_x,ref_y
centre.png,801,363,870,395
right.png,865,336,1203,372
```

4. Angiv midten af hvert ansigt i `targets.csv`. Brug ét tydeligt billede pr. type. A har rød jakke, B har hjelm, C har gråt hår, D har rød kasket og F er betjenten. H kravler bag bilen, og I dukker op ved kasserne. Vælg en skala fra [NAER](../arkiv/Zombie-Master/Guldrunde-14825/zombie_master/zfigur.py) for hver type. Mindre tal svarer til større afstand.

```csv
file,x,y,type,scale
jacket.png,655,357,A,1.06
helmet.png,825,359,B,1.06
grey.png,752,360,C,0.74
cap.png,733,364,D,0.97
officer.png,659,362,F,1.36
car.png,587,416,H,1.02
crates.png,729,440,I,1.01
```

5. Opret de fem filer med [zombie_refs.py](../zombie_refs.py). Værktøjet tjekker alle syv prøver og afviser at overskrive eksisterende filer. Vælg et tydeligere billede eller tilføj et billede med samme kameravinkel, hvis en figur ikke bliver fundet.

```powershell
.\.venv\Scripts\python.exe zombie_refs.py lokalt/zombie-master-samples --level Master
```

## Kontrollér startskærmen

Gem et andet billede af **ZOMBIE - MASTER COMPLETE** med **Restart** synlig som `lokalt/zombie-master-complete.png`. Kør kommandoerne fra projektmappen.

```powershell
.\.venv\Scripts\python.exe spil.py Zombie-Master --filer
.\.venv\Scripts\python.exe ai.py probe Zombie-Master lokalt/zombie-master-complete.png
```

Kontrollér, at alle syv filer er til stede. Offlinetesten skal vise `right` ved `first_stick`, `0` ved `x` og `1` ved `y`. Der sendes ingen input.

## Spil ét forsøg

Lad **ZOMBIE - MASTER COMPLETE** stå åben med **Restart** på **Cross**. Brug `Zombie-Master` i [kommandoen til PS5](opsaetning.md#kør-én-runde-på-ps5) eller følg [agentvejledningen](agent.da.md#spil-ét-trin-ad-gangen). Lad controlleren ligge.

Højre styrepind holdes ned i 1,6 sekunder og op i 0,6 sekunder for at indstille kamerahøjden. Makroen tjekker kompasset, trykker én gang på **Cross** og holder **L2** nede. Den følger grupper af mål, tjekker skjulte steder som varevognens tag og kan sigte mellem to mål, der står tæt. Den afsætter cirka 2,6 sekunder til genladning.

Aflæs medaljen og pointene på den nye **COMPLETE**-skærm. Hvis makroen mister udsynet eller stopper tidligt, så kontrollér billedet før næste input.
