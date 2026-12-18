# Spil banerne med en AI-agent

[English](agent.en.md) · **Dansk** · [Makroer](../README.da.md) · [Installation](opsaetning.md)

Brug en agent, der kan køre lokale kommandoer og se billeder. Hent [projektet som ZIP](https://github.com/Hovborg/gta6-ps5-shooting-range-gold-macros/archive/refs/heads/main.zip), pak det ud og følg [installationsvejledningen](opsaetning.md). Åbn mappen med `ai.py` i agenten. Giv den [AI.json](../AI.json) og beskeden herunder.

> Gennemfør alle understøttede baner i GTA VI Story Mode fra AI.json. Følg docs/agent.da.md. Start med offlinekontrollen. Når jeg har godkendt styring af PS5, skal du bruge de synlige menuer og køre én passende makro ad gangen. Kontrollér rundens medalje og resultat, før du går videre. Prøv hver klar bane én gang, og giv derefter baner uden guld ét ekstra forsøg, hvor vejledningen tillader det. Stop ved en ukendt skærm. Fortæl, hvilke filer og baner der mangler.

Agenten læser menuerne og vælger næste bane. Python sørger for timingen af knaptrykkene. En chat, der kun kan læse JSON-filen, kan analysere målingerne. Afspilning kræver lokal Python, PsConnector, spillet og dine egne referencebilleder.

## Kontrollér filerne offline

Kør kommandoerne fra projektmappen. Erstat `Zombie-Beginner` med et af banenavnene fra `plan`.

```powershell
.\.venv\Scripts\python.exe ai.py plan
.\.venv\Scripts\python.exe ai.py data Zombie-Beginner
.\.venv\Scripts\python.exe ai.py probe Zombie-Beginner .\lokalt\pause.png
```

- `plan` viser antal manglende filer, forsøg og registrerede guldmedaljer. `next` prioriterer uprøvede baner med alle filer på plads. Først når `complete` er `true`, er der registreret guld på alle baner.
- `data` viser filnavne og målinger fra de gemte runder. Stierne i `missing` starter i `lokalt/work`. Følg [kalibreringen](opsaetning.md#kalibrering), hvis du mangler billeder.
- `probe` afprøver dit eget billede af startskærmen på 1280 × 720. Den stopper før første controllerinput. Kontrollér, at det foreslåede input passer til billedet.

Brug `python spil.py Griffin-Loop-Beginner --filer` til at vise de nødvendige billeder og `python spil.py Griffin-Loop-Beginner --billede lokalt/loop-pause.png` til at teste pausebilledet offline. Kontrollér, at det foreslåede første tryk er **Cross**.

`python ai.py data Griffin-Loop-Beginner` viser aflæsninger i `runs`, controllerinput i `inputs` og de seks løbestræk på tid i `legs`. Brug kun loggen til analyse. Under runden skal makroen kontrollere det aktuelle spilbillede og vælge ruten fra 04 til 05 ud fra minikortet.

Til `Griffin-Loop-Intermediate` viser `python spil.py Griffin-Loop-Intermediate --filer` referencebillederne. Afprøv pausemenuen med genstart markeret med `python spil.py Griffin-Loop-Intermediate --billede lokalt/loop-intermediate-pause.png`. Det forventede tryk er **Cross**. `python ai.py data Griffin-Loop-Intermediate` viser `runs`, `inputs` og de syv tidsstyrede stræk i `legs` med samme enheder som Beginner. Brug arkivet til at sammenligne forsøg, og lad makroen styre efter spilbilledet under afspilning.

Til `Griffin-Loop-Advanced` skal du følge [opsætningen og offlinetesten til Advanced](opsaetning.md#griffin-loop-advanced). Kør `python ai.py data Griffin-Loop-Advanced` for at se det dokumenterede resultat og inputloggen.

I `AI.json` og `python ai.py data Griffin-3-Point-Advanced` har `runs` to ekstra hændelsestyper. Hver `step` viser tiden ved stationen, afvigelser i pixels, antallet af markører og om afvigelserne er inden for grænsen. Hver `grid` viser markørernes placering ved station 03. Feltet `inputs` samler knaptryk og stickbevægelser pr. log med millisekunder fra første bevægelse. Brug inputloggen til analyse, og lad makroen styre efter spilbilledet.

Følg [Hook-vejledningen](hook.da.md#referencebilleder) til `Griffin-Hook-Beginner`, og kontrollér, at `probe` foreslår **Cross**, når **Restart Challenge** er markeret. Kør `python ai.py data Griffin-Hook-Beginner` for at se den gemte runde. Den arkiverede inputlog starter med **Map** markeret.

Følg [Maze-vejledningen](maze.da.md) til `Griffin-Maze-Intermediate`, og kontrollér, at `probe` foreslår **Cross**, når **Restart Challenge** er markeret.

Følg [Advanced-vejledningen](maze-advanced.da.md) til `Griffin-Maze-Advanced`. Forvent **Cross** fra pausemenuen med **Restart Challenge** markeret. Kør `python ai.py data Griffin-Maze-Advanced` for at se rundeloggen, som også indeholder det oprindelige skift fra **Map** til **Restart Challenge**.

Følg [Master-vejledningen](maze-master.da.md) til `Griffin-Maze-Master`, og kontrollér, at `probe` foreslår **Cross** med **Restart Challenge** markeret. Kør `python ai.py data Griffin-Maze-Master` for at se den arkiverede rundes input.

Følg [Compound-vejledningen](compound.da.md) til `Griffin-Compound-Intermediate`, og kontrollér, at `probe` foreslår **Options** med **Map** markeret. Kør `python ai.py data Griffin-Compound-Intermediate` for at se rundeloggen.

Følg [vejledningen til Compound Advanced](compound-advanced.da.md), og kontrollér, at `probe` foreslår **Cross** med **Restart Challenge** markeret. Kør `python ai.py data Griffin-Compound-Advanced` for at se rundeloggen.

Følg [vejledningen til Compound Master](compound-master.da.md), og kontrollér, at `probe` foreslår **Options** med **Map** markeret. Kør `python ai.py data Griffin-Compound-Master` for at se rundeloggen.

Følg [Villa-vejledningen](villa.da.md) til `Griffin-Villa-Intermediate`. Kontrollér, at `probe` foreslår **Cross** med **Restart Challenge** markeret.

For Hunting Master viser `python ai.py data Hunting-Master` menutryk, stickbevægelser og `release_all`. Træk `start_ms[i]` fra hvert tidsstempel i `inputs[i]` for at få millisekunder siden genstart. Negative værdier hører til menuen. Optagelsen begyndte på resultatskærmen. Start makroen fra banens pausemenu, og lad den aflæse spilbilledet frem for at gentage de optagede knaptryk.

Til `Zombie-Advanced` skal du følge [offlinetesten af startskærmen](zombie.da.md#kontrollér-startskærmen). Test et billede af **ZOMBIE - ADVANCED COMPLETE**, hvor **Restart** er tilgængelig. Se efter `first_stick` sat til `right` med `x` på `0.5`.

Til `Zombie-Master` skal du bruge [Master-referencerne og offlinetesten](zombie-master.da.md). Test et billede af **ZOMBIE - MASTER COMPLETE**, hvor **Restart** er tilgængelig. `first_stick` skal vise `right` med `x` på `0` og `y` på `1`. Det er en bevægelse nedad med højre stick. Den offentlige makro er kun testet offline.

For Saloon Intermediate skal du bruge `tracking_columns` til `h`-rækker og `columns` til `pt`-rækker i `AI.json` eller `python ai.py data Saloon-Intermediate`. Tiderne i `inputs[i]` er millisekunder fra logstart og omfatter første menuvalg. Første input er `right` i den almindelige pausemenu. `start_ms[i]` angiver, hvornår aflæsningen af spiluret begynder, ca. 2,95 sekunder efter genstart. Start makroen med **Restart Challenge** allerede markeret.

Følg [Saloon-vejledningen](saloon.da.md#lokale-referencer) til `Saloon-Advanced`. Test et billede af **SALOON - ADVANCED COMPLETE**, hvor **Restart** er tilgængelig. Se efter `first_stick` sat til `right` med `x` på 0,5. Det drejer kameraet. Kør `python ai.py data Saloon-Advanced` for at se rundeloggen.

For Saloon Master bruger `AI.json` og `python ai.py data Saloon-Master` feltet `tracking_columns` til `h`-rækker og `columns` til `pt`-rækker. Sidste felt i begge er `penalties`. Tiderne i `inputs[i]` er millisekunder fra logstart og omfatter menuinput. Første input er `options` fra pausemenuen over resultatet. `start_ms[i]` markerer aflæsningen af 0 point og 60 sekunder tilbage lige før `L2`.

På alle Alien-niveauer viser `inputs[i]` de planlagte input i millisekunder fra første menuvalg til sidste slip af L2. Hver tilsvarende række i `timing_ms[i]` angiver pc’ens afsendelsestid og kaldets varighed i millisekunder. Brug `columns` til at læse pointmålingerne i `runs[i]`.

I `python ai.py data Alien-Advanced` og `python ai.py data Alien-Master` angiver `segment_offsets_ms[0]` starttiderne for hver del af samme runde. Advanced har tre dele og Master to. Starttiderne efter pauserne er skøn, markeret i `estimated_offsets[0]`. Træk den aktuelle dels starttid fra `scheduled_ms`, `sent_ms` eller `frame_ms` for at få tiden inden for den del. Bevar `remaining_ms` som aflæsning af spiluret.

Brug én projektmappe pr. spiller. Ligger dine referencebilleder et andet sted, skal du tilføje `--data` og samme mappesti i anførselstegn ved alle kald til `plan`, `data`, `probe`, `screen`, `menu` og `run`.

## Spil ét trin ad gangen

Forbind PsConnector, og åbn skydebanen i Story Mode. Angiv den faktiske sti til klienten `python/psconnector.py`. Disse PowerShell-kommandoer henter det aktuelle spilbillede.

```powershell
$clientPath = (Read-Host "psconnector.py").Trim().Trim('"')
.\.venv\Scripts\python.exe ai.py screen --live "$clientPath"
```

Hver aflæsning erstatter `lokalt/ai/screen.png`. Se billedet, før du bruger dets `token`. Det udløber efter to minutter. Erstat ordene med store bogstaver i tabellen med de aflæste værdier. Kør én kommando ad gangen, og læs svaret.

| Opgave | Argumenter efter `.\.venv\Scripts\python.exe ai.py` |
|---|---|
| Hent nyt billede | `screen --live "$clientPath"` |
| Vælg ét menupunkt | `menu KEY --seen TOKEN --live "$clientPath"` |
| Start ét forsøg | `run ID --seen TOKEN --live "$clientPath"` |
| Registrér resultatet | `record ID MEDAL VALUE --seen TOKEN` |
| Find næste bane | `plan` |

**[Griffin 3-Point](baner.md#griffin-3-point)** slutter ved den lyserøde målmarkering. Ved pause midt på banen skal du kontrollere skærmen, før du fortsætter. Registrér tiden fra spillets resultatskærm. Pc-tiden nulstilles i Beginner-loggene. Focus gør spillets ur langsommere på Intermediate og Advanced. På Advanced skal du vente på fuld Focus ved startmarkeringen.

**[Griffin Loop Beginner](loop.da.md)** · Kontrollér, at du spiller som Lucia i blåt på **Beginner**, og at **Restart Challenge** er markeret. Start ét forsøg med `run Griffin-Loop-Beginner`. Hent et nyt billede efter mål, aflæs medaljen og **TIME** på resultatskærmen, og registrér tiden i millisekunder. Guld kræver 30 sekunder eller mindre. Spilleren eller agenten står for aflæsning og eventuel genstart. Hvis makroen stopper før mål, så se et nyt billede før næste input.

**[Griffin Loop Intermediate](loop.da.md#griffin-loop-intermediate)** · Kontrollér Lucia i blåt, sværhedsgraden **Intermediate** og at **Restart Challenge** er markeret før `run Griffin-Loop-Intermediate`. Hent et nyt billede efter mål, og registrér medaljen og **TIME** i millisekunder. **BEST TIME** kan stamme fra et andet forsøg. Guld kræver højst 40 sekunder. Hvis makroen stopper før mål, skal du se på skærmen igen før næste input.

**[Griffin Loop Advanced](loop.da.md#griffin-loop-advanced)** · Kontrollér Lucia i blåt, **LOOP - ADVANCED** og at **Restart Challenge** er markeret før `run Griffin-Loop-Advanced`. Aflæs medaljen og tiden på et nyt billede af **COMPLETE**, og registrér tiden i millisekunder. Guld kræver højst 45 sekunder. Hvis makroen stopper før mål, så se på skærmen igen før næste input. Brug makroen sammen med nye billeder fra spillet. Den oprindelige log starter på Map og indeholder input efter mål. Afspiller du de input med Restart Challenge markeret, flytter du menuvalget.

**[Griffin Hook Beginner](hook.da.md)** · Kontrollér, at du spiller som Lucia på **HOOK - BEGINNER**, og at **Restart Challenge** er markeret før `run Griffin-Hook-Beginner`. Kør ét forsøg uden pause eller omforsøg. Aflæs medaljen og tiden på et nyt billede af **HOOK - BEGINNER COMPLETE**, og registrér tiden i millisekunder. Guld kræver højst 25 sekunder. Hvis makroen stopper før mål, så se på skærmen igen før næste input. Den offentlige makro er kun testet offline.

**[Griffin Maze Intermediate](maze.da.md)** · Kontrollér, at du spiller som Lucia på **MAZE - INTERMEDIATE** med **Restart Challenge** markeret før `run Griffin-Maze-Intermediate`. Lad makroen vente bag startstregen, til Focus er fuld. Aflæs medaljen og tiden på et nyt billede af **MAZE - INTERMEDIATE COMPLETE**, og registrér tiden i millisekunder. Guld kræver højst 35 sekunder. Hvis makroen stopper før mål, så se på skærmen igen før næste input.

Til Maze Advanced, Maze Master, Compound Intermediate, Compound Advanced, Compound Master og Villa Intermediate skal du følge den [fælles HDMI-opsætning](opsaetning.md#hdmi-optagelse-til-griffin-maze) og sætte `GTA6_CAPTURE_INDEX` i terminalen før `run`. Agenten bruger PsConnectors forhåndsvisning før og efter løbet. Under løbet bruger makroen HDMI-optageenheden til billeder og PsConnector til input.

**[Griffin Maze Advanced](maze-advanced.da.md)** · Kontrollér, at Lucia er på **MAZE - ADVANCED** med **Restart Challenge** markeret før `run Griffin-Maze-Advanced`. Aflæs medaljen og tiden på et nyt billede af **MAZE - ADVANCED COMPLETE**, og registrér tiden i millisekunder. Guld kræver højst 35 sekunder.

**[Griffin Maze Master](maze-master.da.md)** · Kontrollér, at Lucia er på **MAZE - MASTER** med **Restart Challenge** markeret før `run Griffin-Maze-Master`. Aflæs medaljen og tiden på et nyt billede af **MAZE - MASTER COMPLETE**, og registrér tiden i millisekunder. Guld kræver højst 40 sekunder.

**[Griffin Compound Intermediate](compound.da.md)** · Gå ind fra banebordet som Lucia, vent på fuld Focus bag den første startstreg, og sæt på pause med **Map** markeret. Kør ét forsøg med `run Griffin-Compound-Intermediate`. Aflæs medaljen og tiden på et nyt billede af **COMPOUND - INTERMEDIATE COMPLETE**. Guld kræver højst 60 sekunder. Stopper makroen før tid, så se på et nyt billede før næste input.

**[Griffin Compound Advanced](compound-advanced.da.md)** · Kontrollér, at Lucia er på **COMPOUND - ADVANCED** med **Restart Challenge** markeret før `run Griffin-Compound-Advanced`. Aflæs medaljen og tiden på et nyt billede af **COMPOUND - ADVANCED COMPLETE**, og registrér tiden i millisekunder. Guld kræver højst 45 sekunder.

**[Griffin Compound Master](compound-master.da.md)** · Kontrollér, at Lucia står bag startstregen med kameraet mod den lyserøde barriere på **COMPOUND - MASTER** og **Map** markeret. Kør ét forsøg med `run Griffin-Compound-Master`. Aflæs medaljen og tiden på et nyt billede af **COMPOUND - MASTER COMPLETE**. Guld kræver højst 55 sekunder.

**[Griffin Villa Intermediate](villa.da.md)** · Kontrollér, at Lucia er på **VILLA - INTERMEDIATE** med **Restart Challenge** markeret før `run Griffin-Villa-Intermediate`. Kør ét forsøg uden pause. Aflæs medaljen og tiden tilbage på et nyt billede af **VILLA - INTERMEDIATE COMPLETE**. Registrér tiden tilbage i millisekunder. Guld kræver mindst `50000`. Stopper makroen før tid, så se på et nyt billede før næste input.

**Hunting Master** kræver [plads 6 på Rodgers Ranch](opsaetning.md#hunting-master) med **Restart Challenge** markeret i banens pausemenu. Hvis pausemenuen dækker resultatet, skal du lukke den og aflæse den aktuelle medalje, før du registrerer den.

**[Zombie Advanced](zombie.da.md)** · Kontrollér Lucia, båsen mærket 5 og 6, **CLASS ASSAULT RIFLE** og **ZOMBIE - ADVANCED COMPLETE**, hvor **Restart** er tilgængelig. Kør ét forsøg med `run Zombie-Advanced`. Registrér medaljen og pointene for forsøget på et nyt **COMPLETE**-billede. Hvis makroen stopper tidligt, så se på skærmen igen før næste input.

**[Zombie Master](zombie-master.da.md)** · Kontrollér Lucia, båsen mærket 5 og 6, **CLASS SHOTGUN** og **ZOMBIE - MASTER COMPLETE**, hvor **Restart** er tilgængelig. Kør ét forsøg med `run Zombie-Master`. Aflæs medaljen og pointene på den nye **COMPLETE**-skærm. Guld kræver 10000 point. Hvis makroen stopper tidligt, så se på skærmen igen før næste input.

**Saloon Beginner** kræver [plads 4](opsaetning.md#saloon-beginner). Hvis pausemenuen dækker resultatet, skal du lukke den og se det nye billede, før du registrerer medaljen.

**Saloon Intermediate** bruger [plads 4 på Rodgers Ranch](opsaetning.md#saloon-intermediate). Kontrollér, at **Restart Challenge** er markeret før start. Hvis pausemenuen dækker resultatet, skal du lukke den og aflæse den synlige medalje, før du registrerer den.

**[Saloon Advanced](saloon.da.md)** · Kontrollér Lucia, båsen mærket 3 og 4, **CLASS REVOLVER** og **SALOON - ADVANCED COMPLETE**, hvor **Restart** er tilgængelig. Kør ét forsøg med `run Saloon-Advanced`. Registrér medaljen og pointene for forsøget på et nyt **COMPLETE**-billede. Hvis makroen stopper tidligt, så se på skærmen igen før næste input.

**Saloon Master** bruger [plads 4 på Rodgers Ranch](opsaetning.md#saloon-master). Start med **Restart Challenge** markeret i banens pausemenu. Luk pausemenuen, hvis den dækker resultatskærmen, og aflæs medaljen.

**[Alien](opsaetning.md#alien)** · Sæt en aktiv runde med Lucia på pause. Med **Map** markeret skal `probe` svare `right`. Advanced holder to pauser. Master holder én på ca. 129 sekunder. Begge fortsætter automatisk. Send ingen menuvalg under pauserne. De samlede sekvenser er kun testet offline. På Intermediate og Advanced tæller uret videre efter sidste input. Vent på resultatet, og hent et nyt skærmbillede, før du registrerer medaljen.

1. Brug `up`, `down`, `left`, `right`, `cross`, `circle`, `l1`, `r1` eller `options` til at navigere. Se det nye billede efter hvert trin. Stop og hent et nyt billede, hvis skærmen har ændret sig eller er uklar.
2. Kontrollér bane og sværhedsgrad. Start Zombie Advanced, Zombie Master og Saloon Advanced fra deres **COMPLETE**-skærme med **Restart** tilgængelig. Brug pausemenuen på de øvrige baner, og markér **Map** på Alien, Griffin Compound Intermediate og Griffin Compound Master, **Restart Challenge** på Griffin Loop, Hook, Maze, Compound Advanced og Villa Intermediate eller genstart på resten. `run` tjekker startskærmen, før makroen går i gang. Lad andre controllere ligge.
3. Hvis runden går på pause, så kontrollér skærmen, før du genoptager. Gennemfør øvelsen og aflæs resultatet på resultatskærmen. Kontrollér bane og sværhedsgrad igen. Den sidste aflæsning af uret kan afvige fra sluttiden.
4. Brug `gold`, `silver`, `bronze`, `none` eller `unknown` som `MEDAL`. Angiv `VALUE` som heltal i point eller millisekunder. Eksempelvis er 7,5 sekunder `7500`. Brug `unknown 0`, hvis runden ikke kom i gang. Agenten aflæser medaljen. Programmet kontrollerer guldkravet og kræver, at det har registreret rundens start.
5. Kør `plan` igen. Afklar `pending`, før du starter næste runde. Hvis en kommando fejler, så hent et nyt billede, før du beslutter, om du vil fortsætte. Resultaterne gemmes i `lokalt/ai/progress.json`.

**Stop** med F9, Ctrl+C eller en fil med navnet `STOP` i projektmappen. Agenten skal stoppe med at sende kommandoer. Kontrollér spillet, før du fortsætter. Samlet liveafspilning af alle baner på en anden PS5 er ikke verificeret.
