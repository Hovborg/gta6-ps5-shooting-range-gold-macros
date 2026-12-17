# Zombie Advanced

[English](zombie.en.md) · **Dansk** · [Makroer](../README.da.md) · [Installation](opsaetning.md) · [AI-agent](agent.da.md) · [Baner](baner.md#zombie)

Spil som Lucia i båsen mærket **5** og **6** på Rodgers Ranch. Vælg **Zombie → Advanced**, kontrollér **CLASS ASSAULT RIFLE**, og brug engelsk HUD med et ubeskåret billede på 1280 × 720 fra PsConnector. Guld kræver **8000 point**. Den arkiverede runde gav guld i spillet. Den offentlige makro er kun testet offline. [Python-makro](../arkiv/Zombie-Advanced/Guldrunde-9300/zombie/spil.py) · [Rundelog](../arkiv/Zombie-Advanced/Guldrunde-9300/log.json)

## Lokale referencer

Brug de samme kamera-, stick- og HUD-indstillinger til kalibrering og afspilning. Gem dine egne referencer under `lokalt/work/zombie_advanced/`.

| Fil | Indhold |
|---|---|
| `complete.png` | Helt billede på 1280 × 720 af **ZOMBIE - ADVANCED COMPLETE**, hvor **Restart** kan vælges med **Cross**. |
| `north.png` | Udsnit på 15 × 15 pixels med minikortets **N** i midten. |
| `score.npz` | Skabeloner til pointtallets cifre. |
| `clock.npz` | Skabeloner til nedtællingsuret. |
| `multiplier.npz` | Skabeloner til pointmultiplikatoren. |
| `backdrop.npz` | Kantskabeloner til at rette kameraet ind efter kulissen. |
| `targets.npz` | Silhuetskabeloner til figurerne A–G, inklusive den civile figur E. |

## Lav de lokale skabeloner

Lad `complete.png` og `north.png` ligge i referencemappen ovenfor. Gem følgende prøver i `lokalt/zombie-samples/`. [zombie_refs.py](../zombie_refs.py) bruger Python, OpenCV og NumPy offline.

1. Beskær hvert ciffer i pointtallet tæt, og gem dem som `score-0.png` til `score-9.png`. Gem hvert ciffer fra nedtællingen i et udsnit på 10 × 18 pixels som `clock-0.png` til `clock-9.png`.
2. Beskær hver multiplikator ved (1232, 554) med en bredde på 26 pixels og en højde på 22. Gem dem som `x1.png` til `x5.png`.
3. Hold **L2** inde og gem hele PNG-billeder på 1280 × 720 mod venstre, midten og højre. Angiv i `views.csv` et kendt punkts placering målt i pixels fra øverste venstre hjørne. Brug midten af O i NO ENTRY med referencen (870, 395) eller øverste venstre hjørne af ambulancens kasse med (1203, 372). Brug dine egne filnavne og skærmkoordinater. Behold punktets to referencetal.

```csv
file,x,y,ref_x,ref_y
centre.png,819,342,870,395
right.png,651,334,1203,372
```

4. Angiv midten af hvert ansigt i `targets.csv` på et tydeligt billede med sigtet fremme. A har rød jakke, B har hjelm, C har gråt hår, D har rød kasket, E er den civile figur, F er betjenten og G kravler. Vælg en skala fra [NAER](../arkiv/Zombie-Advanced/Guldrunde-9300/zombie/zfigur.py). Skala 1 svarer til midterste række for A, B og F og forreste række for de øvrige. Mindre tal svarer til større afstand.

```csv
file,x,y,type,scale
far.png,725,347,A,0.75
centre.png,667,352,B,1
far.png,669,341,C,0.51
cap.png,638,333,D,1
civilian.png,514,322,E,1
officer.png,624,342,F,1
crawler.png,778,456,G,1
```

5. Opret de fem filer. Værktøjet tjekker alle syv markerede ansigter og afviser at overskrive eksisterende filer. Tilføj flere billeder af samme område, hvis kameraet ikke kan rettes ind. Brug et andet billede til startkontrollen.

```powershell
.\.venv\Scripts\python.exe zombie_refs.py lokalt/zombie-samples
```

## Kontrollér startskærmen

Gem et særskilt billede af samme resultatskærm som `lokalt/zombie-complete.png`. Kør kommandoerne fra projektmappen.

```powershell
.\.venv\Scripts\python.exe spil.py Zombie-Advanced --filer
.\.venv\Scripts\python.exe ai.py probe Zombie-Advanced lokalt/zombie-complete.png
```

Kontrollér, at alle de nødvendige filer er på plads. Offlinetesten skal vise `first_stick` som `right` med `x` sat til `0.5`. Den sender ingen controllerinput.

## Spil ét forsøg

1. Lad **ZOMBIE - ADVANCED COMPLETE** stå åben med **Restart** tilgængelig. Luk pausemenuen, hvis den er åben.
2. Brug `Zombie-Advanced` i [kommandoen til PS5](opsaetning.md#kør-én-runde-på-ps5) eller følg [agentvejledningen](agent.da.md#spil-ét-trin-ad-gangen). Lad controlleren ligge, mens makroen kører ét forsøg.
3. Aflæs medaljen og pointene for forsøget på den nye **ZOMBIE - ADVANCED COMPLETE**-skærm. Hvis makroen stopper tidligt, skal du se på et nyt spilbillede før næste input.

Makroen giver højre styrepind et kort vandret udslag for at vække kameraet og trykker én gang på **Cross**. Den vender sig mod banen efter kompasset på minikortet, holder **L2** nede og bruger kulissens kanter til at rette sigtet ind.

Under runden genkender den silhuetterne A–G i flere størrelser og forsøger at holde igen med skuddene, når den civile figur E dækker en skive. Den aflæser point, multiplikator og ur, skyder korte byger efterfulgt af enkeltskud og genlader i mellemrummene. Den stopper med at sende input ved den nye **COMPLETE**-skærm.
