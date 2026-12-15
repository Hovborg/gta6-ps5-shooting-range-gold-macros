# Tilføj en guldrunde

[English](publishing.en.md) · **Dansk** · [Makroer](../README.da.md)

1. Kontrollér bane, niveau, guldmedalje og slutresultat på spillets resultat- eller baneskærm. Sammenhold med rundeloggen.
2. Gem den anvendte kode og de relevante JSON-logge i `arkiv/<bane>-<niveau>/Guldrunde-<resultat>`. Bevar tidligere versioner. Hold billeder, profiler, chatudskrifter og personlige oplysninger ude af Git.
3. Opdatér [baner.json](../baner.json) med kode, log, resultat, guldkrav og billedets SHA-256. Brug heltal til point og millisekunder til tider. Markér senere kildekopier. Ved delrunder med forskellige versioner skal stierne i `koder` følge rækkefølgen i `log`. Angiv startversionen i `kode` og kildemappens navn i `kildemappe`, hvis det afviger fra banens ID.
   Ved nummererede Alien-runder angiver du den relative niveaumappe i `kildemappe` og rundemappens navn i `kilderunde`. Sammenhold hvert planlagt input med afsendelsesloggen, også det sidste knapslip.
   Ved Griffin Loop finder `python baner.py nye` med kildemappen som argument runder i `Griffin-Loop/Guld`. Brug mappen med niveau og tid som `kilderunde`. På Beginner skal den gemte kodehash, alle seks stræk, fem bekræftede afgange og rutevalget ved 04 høre til samme forsøg. Aflæs **TIME** på den aktuelle resultattavle. Udelad forrige forsøg og lokale billeder fra eksporten.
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
