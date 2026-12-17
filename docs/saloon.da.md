# Saloon Advanced

[English](saloon.en.md) · **Dansk** · [Makroer](../README.da.md) · [Installation](opsaetning.md) · [AI-agent](agent.da.md) · [Baner](baner.md#saloon)

Spil som Lucia i Saloon-båsen mærket **3** og **4** på Rodgers Ranch. Vælg **Advanced**, kontrollér **CLASS REVOLVER**, og brug engelsk HUD med et ubeskåret billede på 1280 × 720 fra PsConnector. Guld kræver **6500 point**. Den offentlige makro er kun testet offline. [Python-makro](../arkiv/Saloon-Advanced/Guldrunde-6650/saloon/spil.py) · [Rundelog](../arkiv/Saloon-Advanced/Guldrunde-6650/log.json)

## Lokale referencer

Brug de samme kamera-, stick- og HUD-indstillinger til kalibrering og afspilning. Gem dine egne referencer under `lokalt/work/saloon_advanced/`.

| Fil | Indhold |
|---|---|
| `complete.png` | Helt billede på 1280 × 720 af **SALOON - ADVANCED COMPLETE**, hvor **Restart** kan vælges med **Cross**. |
| `north.png` | Udsnit på 15 × 15 pixels med minikortets **N** i midten, i farver eller gråtoner. |
| `salo_facade.npz` | Kantskabeloner til at genkende Saloon-facaden og rette kameraet ind. |
| `salo_kant.npz` | Kantskabeloner til faste og bevægelige figurer og tomme pladser. |
| `patroner.npz` | Skabeloner til revolverens patrontæller. |
| `salo_tal.npz` | Skabeloner til pointtallets ti cifre. |
| `spilur.npz` | Skabeloner til spillets nedtællingsur. |

## Lav skabelonerne lokalt

Brug [saloon_refs.py](../saloon_refs.py), hvis du mangler skabelonerne. Programmet bruger Python, OpenCV og NumPy og kører offline. Læg `complete.png` og `north.png` i referencemappen ovenfor. Vælg et billede, hvor ingen andre ikoner dækker **N**.

1. Gem dine eksempler i `lokalt/saloon-samples/`. Klip de ti hvide cifre fra pointtallet tæt til kanten, og gem dem som `score-0.png` til `score-9.png`. Gem hvert hvidt ciffer fra spiluret i et udsnit på 10 × 18 pixels som `clock-0.png` til `clock-9.png`.
2. Klip patrontallet fra billeder med 0–6 patroner. Brug et udsnit på 22 × 22 pixels fra (1218, 18). Gem filerne som `ammo-0.png` til `ammo-6.png`.
3. Tag billeder af hver skive inden første skud og af de tomme faste pladser under nedtællingen. Gem hele billedet på 1280 × 720 som PNG, mens du sigter. Hold sigteprikken væk fra ansigtet. Du kan bruge flere forsøg.
4. Opret `slots.csv` i mappen med eksempler. Skriv filnavnet og ansigtets midtpunkt i pixels fra øverste venstre hjørne. Markér, hvor ansigtet ville være på en tom plads. Erstat eksemplerne nedenfor med dine egne koordinater.

```csv
slot,file,x,y
T0,first.png,651,334
empty-T0,empty.png,643,342
b3,moving.png,685,342
```

Brug én række for hver fast plads og en ekstra række med `empty-` foran navnet for hver tom plads. Numrene følger rækkefølgen i [SPOR](../arkiv/Saloon-Advanced/Guldrunde-6650/saloon/runde.py) fra nul. Nogle pladser bruges to gange.

| Type | Navne |
|---|---|
| Faste | `T0 T1 T2 T4 T5 T6 T8 T11 T13 T15` |
| Bevægelige | `b3 b7 b10 b12 b14 b16` |

```powershell
.\.venv\Scripts\python.exe saloon_refs.py lokalt/saloon-samples
```

Programmet bruger de faste pladser til at finde de bevægelige skiver. Hvis facaden ikke genkendes, så tilføj flere billeder af tomme pladser med egne filnavne og gentag de tilsvarende `empty-`-rækker. Programmet bevarer eksisterende skabeloner. Brug en ny mappe med `--data` til næste kalibrering. Læg først de to PNG-referencer i undermappen `saloon_advanced`.

## Kontrollér startskærmen

Vis filkravene og test et skærmbillede offline fra projektmappen. Brug et særskilt billede af samme resultatskærm som `lokalt/saloon-complete.png`.

```powershell
.\.venv\Scripts\python.exe spil.py Saloon-Advanced --filer
.\.venv\Scripts\python.exe spil.py Saloon-Advanced --billede lokalt/saloon-complete.png
```

Billedtesten skal foreslå en vandret bevægelse med højre styrepind på 0,5. Under afspilning drejer makroen kameraet, før den trykker **Cross**.

## Spil ét forsøg

1. Lad **SALOON - ADVANCED COMPLETE** stå åben med **Restart** tilgængelig. Luk pausemenuen, hvis den dækker resultatet.
2. Brug `Saloon-Advanced` i [kommandoen til PS5](opsaetning.md#kør-én-runde-på-ps5). Lad controlleren ligge, mens makroen genstarter én gang og spiller runden.
3. Aflæs medaljen og pointene for forsøget på den nye **SALOON - ADVANCED COMPLETE**-skærm. Hvis makroen stopper tidligt, skal du se på et nyt spilbillede før næste input.

Makroen holder **L2** nede for at sigte og måler de tomme figurpladser under nedtællingen. Den retter kameraet ind efter facadens kanter, sigter foran bevægelige figurer og aflæser spillets ur. Efter hvert skud bruger den point og antal patroner til at vurdere træffere og beregne multiplikatoren. Fra tredje figur bruger den **L3 + R3** under genladning, når en figur er synlig, og der er nok Focus. Den stopper ved den nye **COMPLETE**-skærm. Aflæs medaljen dér.
