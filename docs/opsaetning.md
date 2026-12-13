# Installation på Windows

[English](setup.en.md) · **Dansk** · [Makroer](../README.da.md) · [Baner](baner.md)

Du skal bruge Python 3.14. Til liveafspilning skal du også bruge en PS5 med GTA VI, PsConnector og egne referencebilleder. Makroerne forventer et fuldt billede på 1280 × 720 uden beskæring.

## Hent projektet

```powershell
git clone https://github.com/Hovborg/gta6-ps5-shooting-range-gold-macros.git
cd gta6-ps5-shooting-range-gold-macros
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Du kan også vælge **Code → Download ZIP** på GitHub. Pak filen ud og kør de sidste to kommandoer fra projektmappen.

## Prøv uden PS5

```powershell
python baner.py tjek
python baner.py vis Cops-Master
python baner.py trin 6
python spil.py Zombie-Beginner --filer
```

`tjek` kontrollerer arkivet. `vis` finder kode og log. `trin` viser et Saloon-trin. `--filer` viser de lokale billeder, der skal bruges til den valgte bane.

Du kan aflæse point fra et billede af en igangværende pointrunde uden at have en samling af referencebilleder. Sørg for, at hele pointpanelet er synligt.

```powershell
.\.venv\Scripts\python.exe baner.py aflaes "D:\GTA\point.png"
```

Et spørgsmålstegn betyder, at feltet ikke kunne aflæses sikkert. Medaljemenuer og Markets sluttider har en anden opbygning.

## Kalibrering

Gem dine egne PNG-billeder i `lokalt/work` eller angiv en anden mappe med `--data`. Hold billeder, profiler og registreringsoplysninger uden for Git. Opret ikke `work` direkte i projektroden.

| Undermappe | Indhold |
|---|---|
| `timing_live/` | Menuer, pointpaneler, figurer og banebilleder. Brug stierne fra `--filer`. |
| `ranch/` | Market-billeder af skilt, figurer og ur. |
| `fruitclock/` | Lokalt byggede Market-filer til ur og medaljefelter. |

### Zombie Beginner

1. Kør `python spil.py Zombie-Beginner --filer`. Find menuudsnittene i `start()` og `scoretitle()` i [banekoden](../arkiv/Zombie-Beginner/Guldrunde-6175/zombie_Beginner.py).
2. Gem dine egne billeder af pause, genstart og resultat under de tilsvarende navne. En sti som `191439_zombiePlay/a3.png` betegner et bestemt billede i en runde.
3. Sammenlign hver post i `tiles` med dit billede. Tallene angiver centrum, halv bredde og afstand op og ned. Den sidste værdi angiver figurgruppen. Tilpas koordinaterne i en arbejdskopi, hvis motivet ligger et andet sted.
4. Afprøv din pausemenu. `--billede` stopper før første foreslåede knaptryk og opretter ingen forbindelse til PS5.

```powershell
.\.venv\Scripts\python.exe spil.py Zombie-Beginner --data D:\GTA\work --filer
.\.venv\Scripts\python.exe spil.py Zombie-Beginner --data D:\GTA\work --billede D:\GTA\pause.png
```

### Hunting og Cops & Robbers

Gem tre billeder i `timing_live`. Brug `enkelt.png` med et encifret Bullseyes-tal, `dobbelt.png` med et tocifret tal og `resultat.png` med afslutningsoverskrift og genstartsfelt. Har du allerede en `saloon315.npz`, bruger programmet den sammen med `000905_round100/20c.png`. Cops indlæser også Hunting-skabeloner ved opstart.

### Market

Brug billednavnene i `CHAR_SAMPLES` og `SCENE_SAMPLES` i [byggeprogrammet](../motor/build_references.py). Læg billederne i `lokalt/work/ranch` og angiv de viste tider i `ground_truth.txt`. Skriv billednavn uden filtype, mellemrum og fem cifre for millisekunder. [Se formatet](../motor/ground_truth.example.txt).

Advanced og Master bruger desuden `timing_live/033816_advanced/g5.png` og `timing_live/advancedStage1.png`. Byg filerne fra standardmappen med følgende kommandoer. De overskriver ikke eksisterende filer.

```powershell
.\.venv\Scripts\python.exe motor\build_references.py
.\.venv\Scripts\python.exe motor\build_advanced_refs.py
```

## Kør én runde på PS5

1. Aktivér [Remote Play](https://www.playstation.com/da-dk/remote-play/) på din PS5.
2. Hent og udpak [PsConnector v0.0.1-dev.2 til Windows](https://github.com/loykin/psconnector/releases/tag/v0.0.1-dev.2). Forbind konsollen i `psconnector-view` efter [klientens vejledning](https://github.com/loykin/psconnector).
3. Vælg banen og sværhedsgraden i GTA VI Story Mode. Åbn øvelsens pausemenu og markér genstart. Kontrollér, at ingen andre programmer styrer konsollen.
4. Test menuen med `--billede`. Kontrollér, at det foreslåede knaptryk passer til den valgte menu.
5. Angiv stien til PsConnectors medfølgende Python-klient med `--live`. Eksemplet gælder Zombie Beginner.

```powershell
.\.venv\Scripts\python.exe spil.py Zombie-Beginner --data D:\GTA\work --live D:\PsConnector\python\psconnector.py
```

Programmet kontrollerer klientfilens SHA-256 og bruger `127.0.0.1` på port `8650`. Kun `--live` aktiverer controllerinput. Brug kun makroen inde i den valgte Story Mode-øvelse.

**Stop** ved at holde F9 nede, trykke Ctrl+C eller oprette filen `STOP` i projektroden. Makroen reagerer ved næste kontrol. Se efter, om øvelsen stadig kører. Ved planlagt pause kan du genoptage øvelsen og lade tiden løbe ud. Kontrollér medaljen på resultatskærmen.

Billeder og `status.json` fra nye forsøg gemmes lokalt i `lokalt/runder`. En fuld filliste garanterer ikke korrekt billedgenkendelse. Startforløbene er testet offline med de oprindelige billeder frem til første foreslåede input. Fuld liveafspilning efter installation på en anden pc er ikke verificeret.
