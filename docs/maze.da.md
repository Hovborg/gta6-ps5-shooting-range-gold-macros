# Griffin Maze Intermediate

[English](maze.en.md) · **Dansk** · [Makroer](../README.da.md) · [Opsætning](opsaetning.md) · [Agent](agent.da.md) · [Baner](baner.md#griffin-maze-intermediate) · [Maze Advanced](maze-advanced.da.md) · [Maze Master](maze-master.da.md)

Vælg **Griffin → Maze → Intermediate** som Lucia i GTA VI Story Mode på PS5. Guld kræver **højst 35 sekunder**. [Makroen](../arkiv/Griffin-Maze-Intermediate/Guldrunde-34-277/griffin_maze/spil.py) aflæser skærmen under hele løbet. [Rundeloggen](../arkiv/Griffin-Maze-Intermediate/Guldrunde-34-277/log.json) indeholder input og målinger til analyse. Afspilning med faste tider ville springe rettelserne undervejs over.

## Klargør skærmen

Brug engelsk HUD og et ubeskåret billede på 1280 × 720 fra PsConnector. Python-programmet bruger OpenCV og NumPy til at aflæse billedet og SciPy til at koble markører til skiver. Gem dine egne referencebilleder under `lokalt/work`. Du kan bruge resultatet fra et hvilket som helst gennemført forsøg på dette niveau.

| Fil | Billede |
|---|---|
| `griffin/maze/restart.png` | Hele pausemenuen på **MAZE - INTERMEDIATE** med **Restart Challenge** markeret. |
| `griffin/maze/complete.jpg` | Hele **MAZE - INTERMEDIATE COMPLETE** med synlig titel og resultat. |
| `griffin/loop/hud.jpg` | En igangværende runde med **Bullseyes** og **Penalties** synlige. |
| `griffin/loop/north.jpg`, `griffin/loop/finish.jpg` | Hele [referencebilleder fra Loop](loop.da.md#gem-de-11-referencebilleder) med minikortets N centreret ved henholdsvis (129, 547) og (163, 702). |
| `griffin/loop/advanced-arrow.png` | Udsnit i farver på 29 × 21 med den røde pil over en skive i midten. |

Gem et nyt billede af pausemenuen som `lokalt/pause.png`. Kontrollér filerne og første input offline.

```powershell
python spil.py Griffin-Maze-Intermediate --filer
python ai.py probe Griffin-Maze-Intermediate lokalt/pause.png
python ai.py data Griffin-Maze-Intermediate
```

Prøven skal foreslå **Cross**. Følg derefter [vejledningen til én runde](opsaetning.md#kør-én-runde-på-ps5) med `Griffin-Maze-Intermediate`. Programmet trykker én gang på Cross og venter op til to minutter bag startstregen på fuld Focus. Små kamerabevægelser holder visningen aktiv. Spillets ur starter, når Lucia krydser stregen.

## Rute

| Post | Våben og handling |
|---|---|
| 01–02 | Tag pistolen **Fairview Kalinga .50**, ram fire skiver, genlad undervejs og ram de næste fem. |
| 03 | Tag haglgeværet **Kozlov KVGA-12**. Makroen kontrollerer de fire markører på minikortet, før den skyder. |
| 04 | Tag riflen **Hillinger M306**. Hold L2 nede og tryk samtidig på L3 og R3 for at aktivere Focus. Makroen bruger kikkerten til de otte skiver og kontrollerer, om nogen stadig står. |
| 05 | Bliv ved riffelbordet. Genlad, drej mod syd og skyd de tre skiver gennem kikkerten. |
| Mål | Følg minikortet til åbningen ved END-væggen. Hold kameraet i ro og styr mod det lyserøde felt i almindeligt løb. |

Aflæs medaljen og tiden på den nye **MAZE - INTERMEDIATE COMPLETE**-skærm. Makroen stopper dér. Stopper den tidligere, så kontrollér skærmen før næste forsøg. Afbryd med F9 eller STOP-filen. Den offentlige version er kun testet offline.
