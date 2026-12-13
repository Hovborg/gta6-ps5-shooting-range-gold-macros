# GTA VI · Skydebaner på PS5

**13 af 42 guldmedaljer i Story Mode** · 12 niveauer med kode og rundelog · [Alle baner](docs/baner.md) · [Opsætning](docs/opsaetning.md)

Hvordan ved en makro, at spillet er klar? På Cops & Robbers venter den på en genkendelig menu, nul point og et ur, der tæller ned. Først dér begynder den at styre. På Master gav det 5.000 point med 20 Bullseyes og ingen strafpoint. [Se koden](arkiv/Cops-Master/Guldrunde-5000/copsMaster_gold.py) og [følg runden i loggen](arkiv/Cops-Master/Guldrunde-5000/123752_copsMasterPlay/status.json).

**Det kan du prøve med det samme.** Hent projektet, åbn mappen i en terminal og brug Python til at gennemgå runderne. De fire kommandoer virker uden PS5, login eller ekstra pakker.

```powershell
python baner.py tjek
python baner.py vis Cops-Master
python baner.py vis Hunting-Intermediate --alle
python baner.py trin 1
```

Den sidste kommando viser et Saloon-trin i millisekunder. Du kan vælge trin 1–12. Ingen af kommandoerne sender input.

**Til afspilning skal du bruge egne referencebilleder.** De oprindelige spilbilleder og lokale PS5-profiler følger ikke med. En ny installation kan læse arkivet, analysere egne skærmbilleder og vise de nødvendige referencer. Det kræver tilpasning at få en bane til at køre med en anden billedsamling. [Start med offlineprøven](docs/opsaetning.md).

## Guldrunder ved Rodgers Ranch

Resultaterne er aflæst i spillet den 13. december 2026. Følg linket i kolonnen med niveauet for at se koden. Market belønner en kort tid. På de øvrige baner gælder det højeste pointtal.

| Bane | Niveau og kode | Guldgrænse | Resultat | Rundelog |
|---|---|---:|---:|---|
| Cops & Robbers | [Beginner](arkiv/Cops-Beginner/Guldrunde-1300/cops_beginner_gold.py) | 1.200 point | **1.300 point** | [1](arkiv/Cops-Beginner/Guldrunde-1300/102438_copsPlay/status.json) |
| Cops & Robbers | [Intermediate](arkiv/Cops-Intermediate/Guldrunde-1800/copsInt_gold.py) | 1.750 point | **1.800 point** | [1](arkiv/Cops-Intermediate/Guldrunde-1800/110320_copsIntPlay/status.json) |
| Cops & Robbers | [Advanced](arkiv/Cops-Advanced/Guldrunde-3000/copsAdv_gold.py) | 3.000 point | **3.000 point** | [1](arkiv/Cops-Advanced/Guldrunde-3000/112522_copsAdvPlay/status.json) |
| Cops & Robbers | [Master](arkiv/Cops-Master/Guldrunde-5000/copsMaster_gold.py) | 5.000 point | **5.000 point** | [1](arkiv/Cops-Master/Guldrunde-5000/123752_copsMasterPlay/status.json) |
| Market | [Intermediate](arkiv/Market-Intermediate/Kildekopi/fruitplay.py) | 8,000 s | **7,450 s** | [1](arkiv/Market-Intermediate/Guldrunde-7-450/status.json) |
| Market | [Advanced](arkiv/Market-Advanced/Guldrunde-10-916/advanced.py) | 12,000 s | **10,916 s** | [1](arkiv/Market-Advanced/Guldrunde-10-916/041606_adv/status.json) |
| Market | [Master](arkiv/Market-Master/Guldrunde-13-660/master.py) | 15,000 s | **13,660 s** | [1](arkiv/Market-Master/Guldrunde-13-660/044744_master/status.json) |
| Hunting | [Beginner](arkiv/Hunting-Beginner/Guldrunde-2550/hunt.py) | 2.500 point | **2.550 point** | [1](arkiv/Hunting-Beginner/Guldrunde-2550/051527_huntPlay/status.json) · [2](arkiv/Hunting-Beginner/Guldrunde-2550/051636_huntPlay/status.json) |
| Hunting | [Intermediate](arkiv/Hunting-Intermediate/Guldrunde-5000/hunt_int.py) | 5.000 point | **5.000 point** | [1](arkiv/Hunting-Intermediate/Guldrunde-5000/060943_huntIntPlay/status.json) |
| Hunting | [Advanced](arkiv/Hunting-Advanced/Guldrunde-8150/hunt_int.py) | 8.000 point | **8.150 point** | [1](arkiv/Hunting-Advanced/Guldrunde-8150/082237_huntAdvPlay/status.json) |
| Zombie | [Beginner](arkiv/Zombie-Beginner/Guldrunde-6175/zombie_Beginner.py) | 6.000 point | **6.175 point** | [1](arkiv/Zombie-Beginner/Guldrunde-6175/192040_zombiePlay/status.json) |
| Zombie | [Intermediate](arkiv/Zombie-Intermediate/Guldrunde-6200/zombie_Intermediate.py) | 6.000 point | **6.200 point** | [1](arkiv/Zombie-Intermediate/Guldrunde-6200/203322_zombiePlay/status.json) |

Market Beginner havde allerede guld på **2,005 s**. Der er ingen gemt makro fra den runde. For Market Intermediate er **7,450 s** bekræftet i spillet. Den gemte kildekopi er taget senere, så den præcise kodeversion er uafklaret.

## Sådan foregår det i spillet

1. Vælg den rigtige skydebane og det rigtige niveau i GTA VI Story Mode. Start fra øvelsens egen pausemenu med genstart valgt, eller brug den resultatskærm, som den pågældende makro genkender.
2. PsConnector henter et billede på 1280 × 720 fra PS5 via Remote Play. Python sammenligner udsnit af menuen, pointpanelet og banen med gemte eksempler.
3. Makroen følger spillets ur og justerer controllerinput efter det næste billede. På Market kan en tidsbonus flytte uret baglæns. På Zombie kan en ny kameravinkel ændre, hvor figurerne dukker op.
4. Ved afslutning frigiver programmet knapper og pinde. Nogle forløb går på pause, mens der stadig er tid tilbage. Genoptag i så fald øvelsen og lad tiden løbe ud.
5. Kontrollér medaljen på resultat- eller baneskærmen. Et tal midt i en runde er kun en observation. [Se eksempler og undtagelser](docs/baner.md).

## Programmer og udstyr

| Del | Opgave |
|---|---|
| PlayStation 5 og GTA VI | Kører øvelserne i Story Mode og registrerer medaljerne. |
| Windows og [PsConnector v0.0.1-dev.2](https://github.com/loykin/psconnector/releases/tag/v0.0.1-dev.2) | `psconnector-view` viser Remote Play. Det medfølgende Python-modul henter RGB-billeder og sender controllerinput gennem det lokale program. |
| Python 3.14, OpenCV og NumPy | Python styrer forløbet. OpenCV sammenligner billedudsnit. NumPy behandler farver, tal og tidsmålinger. [Afprøvede pakkeversioner](requirements.txt). |
| OpenAI Codex | Blev brugt under udviklingen til at gennemgå spilbilleder, skrive og tilpasse makroer samt sammenligne forsøg. Python-koden kan køre uden modelkald og uden en AI-nøgle. |
| Git, GitHub CLI og Gitleaks | Bruges til versionsstyring, udgivelse og kontrol for utilsigtet deling af hemmeligheder. |

## Forsøg og kildefiler

[Hunting Master](arkiv/Hunting-Master/Soelvrunde-9275) nåede **9.275 point og sølv**. [Saloon Beginner](arkiv/Saloon-Beginner) nåede **2.100 point og sølv**. De [tolv Saloon-trin](arkiv/Saloon-Beginner/Makroer/Tolv-trin.json) kommer fra flere forsøg. En fil med navnet `gold.py` beskriver et forsøg på guld.

[Arkivet](arkiv) indeholder også tidlige varianter, trin og prøvekode. [Kataloget](baner.json) forbinder guldet med den valgte kode og log. [Motoren](motor) samler fællesfunktionerne. [Sådan kontrolleres nye runder](docs/udgivelse.md).

Uofficielt projekt til Story Mode. Brug kun din egen konsol og dine egne spilbilleder. Ingen spilfiler, gemte spil eller loginoplysninger medfølger.
