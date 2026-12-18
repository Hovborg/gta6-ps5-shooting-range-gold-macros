# Tilføj en guldrunde

[English](publishing.en.md) · **Dansk** · [Makroer](../README.da.md)

1. Kontrollér bane, niveau, guldmedalje og slutresultat på spillets resultat- eller baneskærm. Sammenhold med rundeloggen.
2. Gem den anvendte kode og de relevante JSON-logge i `arkiv/<bane>-<niveau>/Guldrunde-<resultat>`. Bevar tidligere versioner. Hold billeder, profiler, chatudskrifter og personlige oplysninger ude af Git.
3. Opdatér [baner.json](../baner.json) med kode, log, resultat, guldkrav og billedets SHA-256. Brug heltal til point og millisekunder til tider. Markér senere kildekopier. Ved delrunder med forskellige versioner skal stierne i `koder` følge rækkefølgen i `log`. Angiv startversionen i `kode` og kildemappens navn i `kildemappe`, hvis det afviger fra banens ID.
   Ved nummererede Alien-runder angiver du den relative niveaumappe i `kildemappe` og rundemappens navn i `kilderunde`. Sammenhold hvert planlagt input med afsendelsesloggen, også det sidste knapslip.
   Kør `python baner.py nye` med kildemappen som argument til Griffin Loop Beginner og Intermediate. Kommandoen tjekker `Griffin-Loop/Guld` for Beginner og `Griffin-Loop/Intermediate/Guld` for Intermediate. Brug stien til guldrundens overmappe som `kildemappe` og rundemappens navn som `kilderunde`. På Beginner skal den gemte kodehash, alle seks stræk, fem bekræftede afgange og rutevalget ved 04 høre til samme forsøg. Aflæs **TIME** på den aktuelle resultattavle. Udelad forrige forsøg og lokale billeder fra eksporten.
   På Loop Intermediate skal den gemte kodehash, de syv gennemførte stræk og resultatet stamme fra samme uafbrudte forsøg. Kontrollér ruten gennem post 03, og aflæs **TIME** for det aktuelle forsøg. Behold første stræk som nulpunkt for arkivets tider.
   På Loop Intermediate dækker `billede_sha256` slutbilledet, `board_sha256` resultattavlen og `source_sha256` de otte oprindelige moduler i startprogrammets rækkefølge.
   På Loop Advanced bruger du guldmedaljen og tiden fra **LOOP - ADVANCED COMPLETE**. Kontrollér, at inputloggen hører til samme forsøg. Brug hashværdien for **COMPLETE**-billedet i `billede_sha256`, og angiv særskilt, hvordan den offentlige version er afprøvet. Her er `source_sha256` hashværdien for den oprindelige inputlog. Sammenhold `original_code_sha256` med de fire gemte moduler. Sammenlign de ti input i `til-2.json` med afsendelsesloggen, og kontrollér alle efterfølgende poster mod de målte rutepunkter.
   På [Griffin Hook Beginner](hook.da.md) skal du kontrollere guldmedaljen og den aktuelle tid på **HOOK - BEGINNER COMPLETE**. Kontrollér, at slutbilledet og inputloggen stammer fra samme uafbrudte forsøg. Arkivér den oprindelige inputsekvens fra **Map**, og test den offentlige makros åbning fra **Restart Challenge** særskilt. Beskriv offlinekontrollen af den offentlige makro særskilt fra medaljen i spillet.
   På [Griffin Maze Intermediate](maze.da.md) skal du aflæse medaljen og tiden på den nye **MAZE - INTERMEDIATE COMPLETE**-skærm og sammenholde den med inputloggen fra samme forsøg. Kontrollér guldkravet på 35 sekunder på HUD og klassen **Pistol, Shotgun, Rifle** i menuen. Brug dine egne referencebilleder til at teste den offentlige makro fra **Restart Challenge** offline.
   På [Griffin Maze Advanced](maze-advanced.da.md) skal du sammenholde den nye **MAZE - ADVANCED COMPLETE**-skærm, guldkravet på 35 sekunder og inputloggen fra samme forsøg. Kontrollér, at loggen starter på **Map** og ender med, at controllerinput slippes. Brug egne referencebilleder til at teste den offentlige åbning fra **Restart Challenge**, og test HDMI-tilpasningen offline med optagne billeder.
   På [Griffin Maze Master](maze-master.da.md) skal du sammenholde den nye **MAZE - MASTER COMPLETE**-skærm og guldkravet på 40 sekunder med inputloggen fra samme forsøg. Bevar ventetiderne fra den arkiverede rundes rekylmåling. Test den offentlige åbning fra **Restart Challenge** og HDMI-tilpasningen offline som ved Advanced.
   På [Griffin Compound Intermediate](compound.da.md) skal du sammenholde **COMPOUND - INTERMEDIATE COMPLETE** og guldkravet på 60 sekunder med inputloggen. Er optagelsen delt ved en pause, så kontrollér på HUD og i inputloggen, at samme forsøg fortsætter. Test åbningen fra **Map** og kontrollen ved mål offline med optagne HDMI-billeder.
   På [Griffin Compound Advanced](compound-advanced.da.md) skal du sammenholde **COMPOUND - ADVANCED COMPLETE** i `efter09.jpg` og guldkravet på 45 sekunder med inputloggen. Kontrollér de oprindelige filers hashværdier i den rækkefølge, de står i `GULD.sha256`. Bekræft, at loggen starter med **Map** markeret, højre på styrekrydset og derefter Cross. Test den offentlige åbning fra **Restart Challenge** og HDMI-tilpasningen offline.
   På [Saloon Advanced](saloon.da.md) skal du skelne mellem resultatet før Cross og den nye **COMPLETE**-skærm. Sammenhold de sidste point og guldkravet med rundens skudlog og menuens medalje og våbenklasse. Kontrollér kildens SHA-256 og inputparrene. Gem kun målinger og tidsforskelle. Prøv startskærmen med egne skabeloner.
   På [Zombie Advanced](zombie.da.md) skal du kontrollere den nye **COMPLETE**-skærm, våbenklassen i menuen og de sidste point på HUD. Sammenhold R2-tryk og genladninger med inputloggen. Hold kamerabevægelser efter sidste måling adskilt fra selve runden.
   På [Zombie Master](zombie-master.da.md) skal den nye **ZOMBIE - MASTER COMPLETE**-skærm og slutpointene stamme fra samme forsøg. Kontrollér **CLASS SHOTGUN** og guldkravet på 10000 point. Tjek i inputloggen, at højre stick bevæges nedad, og at Cross trykkes én gang. Angiv, hvordan den offentlige makro er testet.
4. Opdatér [referencer.json](../referencer.json) og afprøv startmenuen offline. Tilføj samme kodelinks, krav og logge på [dansk](../README.da.md) og [engelsk](../README.md).
5. Gendan [AI.json](../AI.json) fra kataloget, kontrollér den nye bane og test [agenten](agent.da.md) offline. Gennemgå filerne, opdatér kontrolsummerne og kør testene. Lav ét commit pr. ny guldbane.

```powershell
python ai.py export | Set-Content -Encoding ascii AI.json
python -c "import baner; (baner.ROOT/'SHA256SUMS').write_text(baner.checksums(),encoding='utf-8',newline=chr(10))"
python baner.py tjek
python -m unittest discover -s tests
gitleaks dir --redact --no-banner .
```

`tjek` kontrollerer arkivets SHA-256, Python-syntaks, JSON og loghenvisninger. Den angivne score skal findes i pointloggen. På tidsbaner sammenlignes den indtastede sluttid med guldkravet. Medaljen skal altid bekræftes i spillet.
