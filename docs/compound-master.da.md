# Griffin Compound Master

[English](compound-master.en.md) · **Dansk** · [Makroer](../README.da.md) · [Opsætning](opsaetning.md) · [Agent](agent.da.md) · [Baner](baner.md#griffin-compound-master) · [Compound Advanced](compound-advanced.da.md)

Vælg **Griffin → Compound → Master** ved banebordet som Lucia i GTA VI Story Mode på PS5. Guld kræver **højst 55 sekunder**. Bliv på Lucias startposition bag stregen. Centrér den lyserøde døråbning med trappen til højre, sæt spillet på pause, og markér **Map** i den engelske menu. Makroen trykker én gang på Options, kontrollerer startmarkøren og kompasretningen og venter på fuld Focus, før den går ind. [Python-makro](../arkiv/Griffin-Compound-Master/Guldrunde-54-953/griffin_compound_master/compound.py) · [Rundelog](../arkiv/Griffin-Compound-Master/Guldrunde-54-953/log.json)

## Klargør billedkilden

PsConnector sender DualSense-input. Python 3.14 og OpenCV læser ubeskåret HDMI-video i 1080p60 fra en Windows DirectShow-optageenhed og skalerer den til 1280 × 720. Følg den [fælles HDMI-opsætning](opsaetning.md#hdmi-optagelse-til-griffin-maze), og sæt `GTA6_CAPTURE_INDEX` i samme PowerShell-terminal som makroen.

Gem dine egne, hele billeder på 1280 × 720 under `lokalt/work`. Genbrug `griffin/loop/hud.jpg`, `griffin/loop/north.jpg`, `griffin/loop/finish.jpg` og `griffin/loop/advanced-arrow.png` fra [billedlisten til Maze Advanced](maze-advanced.da.md#klargør-billedkilden).

| Fil | Billede |
|---|---|
| `griffin/compound-master/map.png` | Den engelske **COMPOUND - MASTER**-pausemenu med **Map** markeret. |
| `griffin/compound-master/complete.jpg` | **COMPOUND - MASTER COMPLETE** med synlig titel, medalje og tid. |

Gem følgende PNG-udsnit enkeltvis i `lokalt/work/griffin/compound-master`. Brug sigtevisningen på 1280 × 720. Placér træffeltets midte i panden vandret midt i udsnittet og 1–3 pixel over midten i højden. Flyt sigteprikken væk fra feltet, og vælg et billede, hvor feltet er frit. Udsnittene kan være i farve eller gråtoner.

| Størrelse (bredde × højde) | Filer og motiv |
|---|---|
| 85 × 91 | `baand.png` og `ring.png`. Tag udsnit af venstre og højre skive fra dit `targets.png` til [Compound Advanced](compound-advanced.da.md#klargør-billedkilden) med centrum ved (608, 68) og (912, 111). |
| 45 × 45 | `r1.png`, `r3.png`, `r5.png` og `r6.png` fra riffelskiver ved post 01. Brug forskellige synlige skiver eller vinkler. `b3.png` er knivskiven i skygge ved samme post. |
| 67 × 67 | `r2.png` og `b4.png`, en større riffelskive og en større knivskive ved post 01. |
| 47 × 47 og 69 × 69 | Henholdsvis `b1.png` og `b2.png`. Brug en mindre og en større knivskive ved post 01. |
| 63 × 63 | `r4.png` og `b5.png`, riffel- og knivskiver i skygge ved post 01. |
| 53 × 53 og 39 × 39 | Henholdsvis `r7.png` og `r8.png`. Brug forskellige vinkler på riffelskiverne ved post 01, og hold den lyse baggrund ude af udsnittet. |
| 37 × 37 | `sol.png`, den solbelyste pande på riffelskiven ved post 07 på taget, mens Focus er aktiv. |

Gem et nyt billede af den markerede pausemenu som `lokalt/compound-master-pause.png`. Offlineprøven skal foreslå **Options**.

```powershell
.\.venv\Scripts\python.exe spil.py Griffin-Compound-Master --filer
.\.venv\Scripts\python.exe ai.py probe Griffin-Compound-Master lokalt/compound-master-pause.png
```

Brug `Griffin-Compound-Master` i [startkommandoen til PS5](opsaetning.md#kør-én-runde-på-ps5). Den offentlige version og dens håndtering af DirectShow-billeder er kun kontrolleret offline.

## Rute og knapper

Makroen følger markørerne på minikortet og retter kameraet efter kompasset. Den samler våben op med L1, kontrollerer de røde skivemarkører ved hver post og holder L2 for at sigte. Makroen kontrollerer træffeltet i panden før R2 og korrigerer for rekyl mellem skuddene. Dækker sigteprikken feltet, kan makroen i op til 0,72 sekunder genbruge afstanden fra pilen til feltet på samme skive.

| Post | Våben og handling |
|---|---|
| 01 | Pistolen **Duke 1922**. Skyd fem skiver ved vinduet. |
| 02 | Behold pistolen til parret ved sandsækkene. |
| 03 | Haglgeværet **Kozlov KVGA-12**. Skyd det første par tæt ved våbenbordet. |
| 04 | Gå op ad første trappe, og skyd tre lave skiver ved vinduet med haglgeværet. |
| 05 | Gå op ad anden trappe, og saml riflen **Duke 556** op. Skyd to skiver neden for gelænderet. |
| 06 | Skyd det næste par med riflen. |
| 07 | Fortsæt ud på taget. Makroen trykker L3 og R3 samtidigt i sigtevisning og skyder fire skiver i Focus. |
| Mål | Når de røde skivemarkører er væk, løber makroen rundt om tønden og ned til det lyserøde målfelt. Makroen kontrollerer for **COMPOUND - MASTER COMPLETE**. |

Aflæs medaljen og tiden på den nye resultatskærm. Afbryd med F9, Ctrl+C eller STOP-filen. Stopper makroen før tid, så se på et nyt billede før næste input.
