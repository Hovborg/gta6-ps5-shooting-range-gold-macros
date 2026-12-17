# Griffin Hook Beginner

[English](hook.en.md) · **Dansk** · [Makroer](../README.da.md) · [Installation](opsaetning.md) · [Agent](agent.da.md) · [Baner](baner.md#griffin-hook-beginner)

Vælg **Griffin → Hook → Beginner** i GTA VI Story Mode på PS5. Spil som Lucia med engelsk HUD og et ubeskåret PsConnector-billede på 1280 × 720. Guld kræver **højst 25 sekunder**. Den arkiverede runde gav guld i spillet. Den offentlige makro er kun testet offline. [Python-makro](../arkiv/Griffin-Hook-Beginner/Guldrunde-20-201/griffin_hook/spil.py) · [Rundelog](../arkiv/Griffin-Hook-Beginner/Guldrunde-20-201/log.json)

## Referencebilleder

Brug de samme kamera-, stick- og HUD-indstillinger som ved afspilning. Gem de syv filer nedenfor relativt til referencemappen `lokalt/work`. Genbrug de tilsvarende Loop-billeder, hvis du allerede har dem.

| Fil | Billede |
|---|---|
| `griffin/hook/restart.png` | Hele pausebilledet fra **HOOK - BEGINNER** med **Restart Challenge** markeret. |
| `griffin/hook/complete.jpg` | Hele resultatbilledet fra **HOOK - BEGINNER COMPLETE**. |
| `griffin/hook/l1.png` | Udsnit på 27 × 22 pixels i gråtoner af det hvide **L1**-ikon. Våbennavnet skal ligge uden for udsnittet. |
| `griffin/loop/hud.jpg`, `griffin/loop/north.jpg`, `griffin/loop/finish.jpg` | Hele billeder af det aktive HUD og de to placeringer af **N** på minikortet fra [Loop Beginner-vejledningen](loop.da.md#gem-de-11-referencebilleder). |
| `griffin/loop/advanced-arrow.png` | Farveudsnit på 29 × 21 pixels centreret på en rød pil ved en skive. |

Kør fra projektmappen med Python-miljøet fra [installationen](opsaetning.md#hent-projektet).

```powershell
.\.venv\Scripts\python.exe spil.py Griffin-Hook-Beginner --filer
.\.venv\Scripts\python.exe spil.py Griffin-Hook-Beginner --billede lokalt/work/griffin/hook/restart.png
```

Billedtesten skal foreslå **Cross** uden at sende input.

## Kør ét forsøg

1. Sæt øvelsen på pause, og markér **Restart Challenge**.
2. Brug `Griffin-Hook-Beginner` i [startkommandoen til PS5](opsaetning.md#kør-én-runde-på-ps5). Makroen trykker én gang på **Cross** og kontrollerer startpositionen, før den bevæger figuren.
3. Lad controlleren ligge under forsøget. Makroen følger ruten nedenfor uden pause eller omforsøg.
4. Aflæs medaljen og tiden for det aktuelle forsøg på **HOOK - BEGINNER COMPLETE**. Makroen lader skærmen stå åben. Hvis den stopper før mål, så se på et nyt spilbillede. Efter et forbindelsesbrud skal du også tjekke, at alle knapper er sluppet, og at begge styrepinde er i neutral, før du fortsætter.

| Post | Rute |
|---|---|
| 01–02 | Saml **Fairview Kalinga .50** op med **L1**. Ved pistolen står der **Gil’s Kalinga .50 Pistol**. Løb gennem åbningen, og ryd begge grupper af skiver fra samme position. |
| 03 | Løb forbi den sorte mur til **Hillinger M306**. Ved bordet står der **M306 Rifle**. Brug kikkerten på de to papskiver og hjulet med fem plader. |
| 04 | Løb gennem passagen til **Kozlov KVGA-12**. Ved bordet står der **KVGA-12 Shotgun**. Ryd de fire skiver. |
| Mål | Løb rundt om murens højre ende og over målstregen ved det røde flag. |

Makroen følger ruten med kompasset og minikortet, skifter våben ved hjælp af **L1**-ikonet og sigter efter markører ved skiverne. Ved post 03 sigter den foran den plade, der bevæger sig, beregner hjulets bevægelse på ny efter hver plade og tjekker, om en plade stadig sidder fast.

Den arkiverede inputlog starter med **Map** markeret. Brug startprogrammet med **Restart Challenge** markeret ved afspilning.
