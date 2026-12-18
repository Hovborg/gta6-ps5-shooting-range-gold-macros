# Griffin Villa Intermediate

[English](villa.en.md) · **Dansk** · [Makroer](../README.da.md) · [Opsætning](opsaetning.md#griffin-villa-intermediate) · [Agent](agent.da.md) · [Baner](baner.md#griffin-villa-intermediate)

Vælg **Griffin → Villa → Intermediate** ved banebordet som Lucia i GTA VI Story Mode på PS5. Brug banens riffel. Guld kræver alle 12 skiver med **mindst 50 sekunder tilbage**. Markér **Restart Challenge** i den engelske pausemenu. [Python-makro](../arkiv/Griffin-Villa-Intermediate/Guldrunde-54-574/griffin_villa_intermediate/villa.py) · [Rundelog](../arkiv/Griffin-Villa-Intermediate/Guldrunde-54-574/log.json)

## Klargør billedkilden

PsConnector sender DualSense-input. OpenCV læser ubeskåret HDMI-video i 1080p60 fra en Windows DirectShow-optageenhed og skalerer den til 1280 × 720. Følg den [fælles HDMI-opsætning](opsaetning.md#hdmi-optagelse-til-griffin-maze), og sæt `GTA6_CAPTURE_INDEX` i samme PowerShell-terminal som makroen.

Gem dine egne, hele billeder på 1280 × 720 i `lokalt/work/griffin/villa/`.

| Fil | Billede |
|---|---|
| `restart.png` | Pausemenuen på **VILLA - INTERMEDIATE** med **Restart Challenge** markeret. |
| `start.jpg` | Lucia bag den lyserøde startstreg med teksten **Cross the starting position**. |
| `complete.jpg` | **VILLA - INTERMEDIATE COMPLETE** fra et gennemført forsøg. |

Gem disse PNG-udsnit i samme mappe. Størrelserne er bredde × højde i pixel målt på billedet på 1280 × 720.

| Filer | Udsnit |
|---|---|
| `arrow.png` | 29 × 21 med den røde pil over den første skive i midten. Brug et billede i sigtevisning med mørk baggrund, hvor pilens midte er 28 pixel over hovedets træfpunkt. |
| `t1.png`–`t4.png` | 41 × 43 for hver af de første fire skiver. Placér midten af udsnittet 30 pixel under midten af den røde pil. |
| `t5.png`–`t9.png`, `t9-sun.png`, `t9-alt.png` | 37 × 37 med hovedets træfpunkt i midten. Gem skive 9 under tre lysforhold. |
| `t10.png` | 65 × 57 med hovedet på skiven ved trappen i midten. |
| `t11.png`, `t11-alt.png` | Vinduesmålet. Placér midten af udsnittet på 47 × 65 10 pixel til højre og 93 ned fra pilens midte. Brug 14 pixel til højre og 113 ned for udsnittet på 63 × 77. |
| `t12.png` | 49 × 52 til sidste skive med midten 47 pixel lodret under pilens midte. |
| `north-alt.png` | 15 × 15 med et alternativt **N** ved minikortets højre kant i midten. |

Genbrug `griffin/loop/hud.jpg`, `griffin/loop/north.jpg` og `griffin/loop/finish.jpg` fra [billedlisten til Maze Advanced](maze-advanced.da.md#klargør-billedkilden). Gem et nyt billede af den markerede pausemenu som `lokalt/villa-pause.png`. Offlineprøven skal foreslå **Cross**.

```powershell
.\.venv\Scripts\python.exe spil.py Griffin-Villa-Intermediate --filer
.\.venv\Scripts\python.exe ai.py probe Griffin-Villa-Intermediate lokalt/villa-pause.png
```

Brug `Griffin-Villa-Intermediate` i [startkommandoen til PS5](opsaetning.md#kør-én-runde-på-ps5). Den offentlige makro er kun testet offline.

## Rute og resultat

Makroen trykker én gang på Cross og kontrollerer startstregen før afgang. Den styrer efter minikortet og kompasset, holder L2 for at sigte og trykker R2 efter at have kontrolleret skiven i spilbilledet. Den kører ét forsøg uden pause eller Focus. Skiver, der falder med det samme, giver ekstra tid på uret.

| Skiver | Rute |
|---|---|
| 01–04 | Kryds den lyserøde streg, og skyd den første gruppe. |
| 05–09 | Løb gennem passagen, og skyd de fem skiver i næste gård. |
| 10 | Fortsæt gennem buegangen, og skyd skiven ved trappen. |
| 11–12 | Gå op på reposen, skyd vinduesmålet, og drej til venstre mod sidste skive over kassen. |

Aflæs medaljen og tiden tilbage på **VILLA - INTERMEDIATE COMPLETE**. Afbryd med F9, Ctrl+C eller STOP-filen. Stopper makroen før tid, så se på et nyt billede før næste input.
