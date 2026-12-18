# Griffin Compound Advanced

[English](compound-advanced.en.md) · **Dansk** · [Makroer](../README.da.md) · [Opsætning](opsaetning.md) · [Agent](agent.da.md) · [Baner](baner.md#griffin-compound-advanced) · [Compound Intermediate](compound.da.md) · [Compound Master](compound-master.da.md)

Vælg **Griffin → Compound → Advanced** ved banebordet som Lucia i GTA VI Story Mode på PS5. Guld kræver **højst 45 sekunder**. Lad **Restart Challenge** være markeret i den engelske pausemenu. Makroen trykker én gang på Cross og venter bag startstregen på fuld Focus. [Python-makro](../arkiv/Griffin-Compound-Advanced/Guldrunde-41-320/griffin_compound_advanced/compound.py) · [Rundelog](../arkiv/Griffin-Compound-Advanced/Guldrunde-41-320/log.json)

## Klargør billedkilden

PsConnector sender DualSense-input. Python 3.14 og OpenCV læser ubeskåret HDMI-video i 1080p60 fra en Windows DirectShow-optageenhed og skalerer den til 1280 × 720. Følg den [fælles HDMI-opsætning](opsaetning.md#hdmi-optagelse-til-griffin-maze), og sæt `GTA6_CAPTURE_INDEX` i samme PowerShell-terminal som makroen.

Gem dine egne, hele billeder på 1280 × 720 under `lokalt/work`. Makroen tager selv udsnit af skiverne fra referencebilledet.

| Fil | Billede |
|---|---|
| `griffin/compound-advanced/restart.png` | Pausemenuen på **COMPOUND - ADVANCED** med **Restart Challenge** markeret. |
| `griffin/compound-advanced/complete.jpg` | **COMPOUND - ADVANCED COMPLETE** fra et vilkårligt gennemført forsøg. |
| `griffin/compound-advanced/targets.png` | De to første pistolskiver i sigtevisning. Placér midten af panden på venstre skive ved (608, 65) og på højre ved (912, 108). Makroen bruger et udsnit på 85 × 91 pixel omkring hvert ansigt. |

Genbrug `griffin/loop/hud.jpg`, `griffin/loop/north.jpg`, `griffin/loop/finish.jpg` og `griffin/loop/advanced-arrow.png` fra [billedlisten til Maze Advanced](maze-advanced.da.md#klargør-billedkilden). Gem et nyt billede af den markerede pausemenu som `lokalt/compound-advanced-pause.png`. Offlineprøven skal foreslå **Cross**.

```powershell
.\.venv\Scripts\python.exe spil.py Griffin-Compound-Advanced --filer
.\.venv\Scripts\python.exe ai.py probe Griffin-Compound-Advanced lokalt/compound-advanced-pause.png
```

Brug `Griffin-Compound-Advanced` i [startkommandoen til PS5](opsaetning.md#kør-én-runde-på-ps5). Den offentlige makro er kun testet offline.

## Rute og knapper

Makroen styrer efter minikortet og kompasset, samler våben op med L1 og holder L2 for at sigte. Den bruger pilen til at finde skiven og billedet af panden til at placere skuddet. Hvis sigteprikken dækker feltet, kan den bruge en nylig måling fra samme skive. Den trykker R2 og korrigerer for rekyl før næste skud.

| Poster | Våben og handling |
|---|---|
| 01–04 | Pistolen **Duke 1922**. Skyd det første par og de tre skiver ved vinduet. Tag derefter de to enkeltskiver ved hver sin post. |
| 05–06 | Riflen **Duke 556 Assault Rifle**. Skyd tre skiver ved 05 og fem ved 06. |
| 07–09 | Haglgeværet **Kozlov KVGA-12**. Skyd parret ved 07 og enkeltskiven ved 08. Ved 09 går makroen op ad trappen og trykker L3 og R3 samtidigt i sigtevisning for at bruge Focus på de sidste tre skiver. |
| Mål | Følg den lyserøde målmarkør, når minikortet er fri for røde skivemarkører. Makroen kontrollerer derefter for **COMPOUND - ADVANCED COMPLETE**. |

Aflæs medaljen og tiden på den nye resultatskærm. Afbryd makroen med F9, Ctrl+C eller STOP-filen. Stopper den før tid, så se på et nyt billede før næste input.
