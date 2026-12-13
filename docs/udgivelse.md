# Kontrol af en ny guldrunde

[Projektet](../README.md) · [Baner](baner.md) · [Opsætning](opsaetning.md)

En guldrunde tilføjes, når spillets egen resultat- eller baneskærm viser den rigtige bane, niveauet, medaljen og tiden eller pointtallet. Bevar den konkrete kode sammen med rundeloggen. Hvis spillet kun har vist en foreløbig score, skal runden fortsat stå som forsøg.

1. Find nye mapper med `python baner.py nye <mappe-med-Makrooversigt.md>`. Kommandoen sammenligner mapper med navnet `Guldrunde-*` med stierne til de registrerede logge. Et fund er en kandidat.
2. Kontrollér kilden og resultatbilledet lokalt. Sammenlign med loggen og gem en SHA-256 af resultatbilledet i kataloget. En kontrolsum kan bruges til at genkende filen, men kan ikke vise, hvilken medalje den indeholder.
3. Kopiér kun gennemgået banekode, nødvendige egne hjælpere og rensede JSON-logge til `arkiv/<bane>-<niveau>/Guldrunde-<resultat>`. Beskyt tidligere varianter. Udelad login, lokationsoplysninger, skærmbilleder, binære filer, tredjepartskode og chatudskrifter.
4. Opdatér [baner.json](../baner.json), [referencer.json](../referencer.json), startforløbet, oversigten og links. Point regnes som heltal, tid i millisekunder. Angiv tydeligt, om en kodefil er fra selve runden eller fra en senere kopi.
5. Sammenhold ændringerne med originalerne. Efter gennemgang af hver ny fil kan kontrolsummerne opdateres med kommandoerne nedenfor. Kontrollér også de nye startbilleder offline og lav en særskilt version pr. ny guldbane.

```powershell
python -c "import baner; (baner.ROOT/'SHA256SUMS').write_text(baner.checksums(),encoding='utf-8',newline=chr(10))"
python baner.py tjek
python -m unittest discover -s tests
gitleaks dir --redact --no-banner .
```

`tjek` kontrollerer arkivets filnavne, syntaks, JSON, SHA-256 og koblingen mellem kode og log. Ved pointbaner skal resultatet forekomme i den valgte log. Ved tidsbaner sammenligner programmet den registrerede sluttid med guldgrænsen. Sidste urprøve kan afvige fra spillets slutresultat. Ingen af testene sender controllerinput.
