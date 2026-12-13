# Fra arkiv til egen prøve

[Projektet](../README.md) · [Baner og resultater](baner.md) · [Kontrol af en ny runde](udgivelse.md)

## Først et forsøg uden konsol

Kør kommandoerne fra projektmappen. Kataloget og kontrolsummerne virker med Pythons standardbibliotek. Eksemplerne er til Windows og PowerShell.

```powershell
git clone https://github.com/Hovborg/gta6-range-macros.git
cd gta6-range-macros
python baner.py tjek
python baner.py vis Cops-Master
python baner.py trin 6
python spil.py Zombie-Beginner --filer
```

Den sidste kommando viser, hvilke lokale filer et niveau forventer. På en frisk kopi vil der stå »mangler«. Du kan også hente projektet via **Code → Download ZIP** og pakke det ud.

### Aflæs dit eget billede

Til billedanalyse er der brugt Python 3.14.7, NumPy 2.5.2 og opencv-python-headless 5.0.0.93. Pakken hedder `opencv-python-headless` og importeres som `cv2`. Den behøver ikke åbne et vindue.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe baner.py aflaes "D:\GTA-billeder\point.png"
```

Brug et billede fra en igangværende pointrunde med hele panelet synligt i 1280 × 720. På det gemte Cops Master-billede gav funktionen `Point 5000 • multiplikator 5 • resterende ms 2853`. Et spørgsmålstegn betyder, at feltet ikke kunne aflæses sikkert. En medaljemenu og Markets sluttider har andre layouts.

## Hvordan kommer billedet fra PS5?

```text
PS5 med GTA VI i Story Mode
  ↓ Remote Play
psconnector-view på Windows
  ↓ RGB-billede på 1280 × 720
Python → OpenCV og NumPy → genkend menu, ur og bane
  ↓ controllerinput gennem psconnector.py
psconnector-view → Remote Play → PS5
```

1. Aktivér Remote Play på din egen konsol. [PlayStations vejledning](https://www.playstation.com/da-dk/remote-play/) beskriver funktionen.
2. Hent [PsConnector v0.0.1-dev.2 til Windows](https://github.com/loykin/psconnector/releases/tag/v0.0.1-dev.2). Pak zip-filen ud. [Projektets vejledning](https://github.com/loykin/psconnector) beskriver klienten og parringen.
3. Åbn `psconnector-view` og forbind din egen PS5. Hold login, registreringsoplysninger og profiler uden for projektet.
4. Kontrollér billedet, størrelsen og at du har valgt den rigtige konsol, figur, øvelse og sværhedsgrad. Lad kun én klient styre.
5. Find filen `python\psconnector.py` i den udpakkede klient. Startprogrammet kontrollerer filens SHA-256 mod den afprøvede Windows-udgave, før det åbner en lokal forbindelse til `127.0.0.1` på port `8650`.

Denne kode bruger PsConnectors eget Python-modul. Sony Remote Play-appen, chiaki-ng, virtuelle gamepads og en AI-tjeneste indgår ikke i denne afspilningsvej.

## Sådan arbejder du med egne referencer

Makroerne blev udviklet ud fra tidligere runder. De leder efter de samme menutekster, tællere og figurer i faste dele af skærmen. [Referencelisten](../referencer.json) samler kendte filnavne fra koden, også varianter til skiftende lys og kameravinkler. Navne som `191439_zombiePlay/a3.png` peger på en bestemt observation fra et tidligere forsøg. En vilkårlig fil med samme navn giver ikke en brugbar kalibrering.

Brug mappen `lokalt/work` under projektet eller peg `--data` på din egen mappe med samme struktur. Kode og billeder skal holdes adskilt. Brug aldrig en mappe med navnet `work` direkte i projektroden.

| Undermappe | Lokalt indhold |
|---|---|
| `timing_live/` | Egne menu-, resultat- og banebilleder som PNG fra det fulde 1280 × 720-billede. Bevar undermapperne i listen. |
| `ranch/` | Market-eksempler til bodens skilt, figurer og ur. |
| `fruitclock/` | De to lokalt byggede Market-filer, når niveauet kræver dem. |

**Eksempel med Zombie Beginner**

1. Kør `python spil.py Zombie-Beginner --filer`. Gem dine egne billeder af pause, genstart og resultat de steder, som `start()` og `scoretitle()` refererer til i [banekoden](../arkiv/Zombie-Beginner/Guldrunde-6175/zombie_Beginner.py).
2. Sammenhold felterne i `tiles` med dine optagelser. Hver post indeholder billednavn, centrum, halv bredde, afstand op og ned samt figurgruppe. `tile()` klipper området ud til sammenligning.
3. Tilpas på en lokal arbejdskopi, hvis placeringen af figurerne afviger. En anden kameravinkel kan kræve nye koordinater. Behold originalarkivet til sammenligning.
4. Kontrollér filerne igen og prøv din egen startmenu med `--billede`. Prøven stopper ved det første foreslåede input. Den åbner ingen forbindelse til PS5.

```powershell
.\.venv\Scripts\python.exe spil.py Zombie-Beginner --data D:\GTA-data\work --filer
.\.venv\Scripts\python.exe spil.py Zombie-Beginner --data D:\GTA-data\work --billede D:\GTA-data\pause.png
```

**Cops & Robbers og Hunting** bruger også tre egne billeder i `timing_live`. Brug `enkelt.png` med et encifret Bullseyes-tal, `dobbelt.png` med et tocifret tal og `resultat.png` med afslutningsoverskrift og genstartsfelt. Den oprindelige kombination af `saloon315.npz` og `000905_round100/20c.png` kan også læses. Nogle Cops-varianter indlæser Hunting-skabeloner ved opstart. Derfor kan der stå Hunting-navne på listen.

**Market** bruger en separat ursamling. Se felterne `CHAR_SAMPLES` og `SCENE_SAMPLES` i [byggeprogrammet](../motor/build_references.py). Læg de tilsvarende billeder i `lokalt/work/ranch` og angiv de tider, der faktisk vises i dine egne billeder, i `ground_truth.txt`. Formatet er billednavn uden filtype, mellemrum og fem cifre for millisekunder. [Eksempelfilen](../motor/ground_truth.example.txt) viser formatet. Til Advanced og Master skal du også have `timing_live/033816_advanced/g5.png` og `timing_live/advancedStage1.png` med de relevante medaljefelter.

```powershell
.\.venv\Scripts\python.exe motor\build_references.py
.\.venv\Scripts\python.exe motor\build_advanced_refs.py
```

De to kommandoer bygger filer i `lokalt/work/fruitclock` og nægter at overskrive eksisterende filer. De bruger standardmappen. Kontrollen `--filer` undersøger filernes tilstedeværelse. Den kan hverken afgøre, om billederne passer til de forventede udsnit, eller om alle dynamisk valgte scener vil blive genkendt.

## Ét liveforsøg

**Kun `--live` giver adgang til controlleren.** Vælg først en øvelse i Story Mode. Kontrollér på skærmen, at du er på den rigtige banes genstartsmenu. Udfør en offlineprøve først. Undgå almindelig fri spiltilstand og onlinespil.

```powershell
.\.venv\Scripts\python.exe spil.py Zombie-Beginner --data D:\GTA-data\work --live D:\PsConnector\python\psconnector.py
```

Hold **F9** nede for at afbryde ved næste kontrol, brug **Ctrl+C** i terminalen eller opret filen `STOP` i projektroden. Et igangværende ventekald kan forsinke reaktionen. Ved normal oprydning frigiver klienten de knapper og pinde, den har brugt. Kontrollér altid selv spilskærmen bagefter. En stoppet makro kan efterlade øvelsen i gang.

Kørsler kan skrive skærmbilleder og `status.json` under `lokalt/runder`. Den mappe er udeladt fra Git. Del aldrig hele datamappen. Ingen kode i projektet sender dine resultater til GitHub.

**Afprøvet omfang.** De tolv startforløb er prøvet på de gemte startbilleder med de oprindelige lokale referencer frem til første foreslåede input. Liveafspilning med det samlede startprogram på en ny installation og guld med en anden billedsamling er ikke verificeret. En fuld genkalibrering kræver egne optagelser og kan kræve kodeændringer.
