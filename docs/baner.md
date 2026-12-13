# Baneoversigt

[Projektet](../README.md) · [Opsætning](opsaetning.md) · [Rundekatalog](../baner.json)

Den 13. december 2026 var der registreret 13 guldmedaljer ved Rodgers Ranch. Alle 42 udfordringer er med i tabellen. En streg betyder, at det pågældende niveau ikke indgår i banens tre eller fire udfordringer. En tom medaljeplads i spillet er gengivet som »Åben«.

| Sted | Bane | Beginner | Intermediate | Advanced | Master |
|---|---|---|---|---|---|
| Rodgers Ranch | Market | Guld¹ | Guld² | Guld | Guld |
| Rodgers Ranch | Cops & Robbers | Guld | Guld | Guld | Guld |
| Rodgers Ranch | Hunting | Guld | Guld | Guld | Sølv |
| Rodgers Ranch | Zombie | Guld | Guld | Åben | Låst |
| Rodgers Ranch | Saloon | Sølv | Bronze | Åben | Låst |
| Rodgers Ranch | Alien | Åben | Låst | Låst | Låst |
| Griffin | 3-Point | Sølv | Bronze | Åben | — |
| Griffin | Hook | Bronze | Åben | Låst | — |
| Griffin | Loop | Bronze | Åben | Låst | — |
| Griffin | Maze | — | Åben | Låst | Låst |
| Griffin | Compound | — | Åben | Låst | Låst |
| Griffin | Villa | — | Åben | Låst | Låst |

¹ Guld fra før makroerne blev gemt. ² Senere kopi af kildekoden. Oversigten viser spillets gemte resultater på det angivne tidspunkt. En banes medalje siger ikke i sig selv, at en makro er tilgængelig.

## Cops & Robbers

På [Beginner](../arkiv/Cops-Beginner/Guldrunde-1300) gav de første fem Bullseyes 100 point hver og de næste fire 200 hver. Den niende udløste 1.300 point, mens der var 14,516 s tilbage.

På [Intermediate](../arkiv/Cops-Intermediate/Guldrunde-1800) rykkede teksten ti pixels, da tælleren gik fra 9 til 10. Makroen måtte genkende begge placeringer. På [Advanced](../arkiv/Cops-Advanced/Guldrunde-3000) kom den højre figur først og derefter den venstre. Runden endte med 15 Bullseyes og 3.000 point.

På [Master](../arkiv/Cops-Master/Guldrunde-5000) er `["win147", 5000, 5, 2853, 94100]` en observation. De fire tal er point, multiplikator, resterende millisekunder i spillet og tid målt på pc'en siden rundens start i millisekunder. Spillets efterfølgende COMPLETE-skærm viste guld. Der blev ikke gemt et særskilt billede af banemenuen efter denne runde.

## Market

På [Intermediate](../arkiv/Market-Intermediate/Kildekopi) bestod første række af fem figurer og den næste af seks. En Bullseye gav 0,500 s i bonus. Det forklarer, hvorfor koden accepterer et bestemt spring tilbage i tiden. Koden kontrollerer også bodens udseende. I et tidligt forsøg var tælleren synlig, selv om kameraet havde forladt øvelsen. En fast sekvens fortsatte derfor kortvarigt uden for minispillet.

[Advanced](../arkiv/Market-Advanced/Guldrunde-10-916) havde 15 figurer og [Master](../arkiv/Market-Master/Guldrunde-13-660) havde 18. De sidste urprøver i loggene var 11,081 og 13,859 s. Resultatskærmene viste henholdsvis 10,916 og 13,660 s. Brug derfor spillets sluttid, når du sammenligner runder.

## Hunting

[Beginner](../arkiv/Hunting-Beginner/Guldrunde-2550) har to logge. Den første dækker pointene frem til pausen ved 2.550. Den anden viser genoptagelsen. [Intermediate](../arkiv/Hunting-Intermediate/Guldrunde-5000) nåede præcis 5.000 point med 90 ms tilbage. [Advanced](../arkiv/Hunting-Advanced/Guldrunde-8150) fik 8.150 point og 24 Bullseyes. De to filer med navnet `hunt_int.py` tilhører hver sit niveau. Advanced fordeler også billedsøgningen mellem flere tråde.

Den oprindelige session kaldte funktionerne fra et separat startforløb. [Starten i dette projekt](../motor/hunting.py) genskaber menu- og urkontrollen og kører ét forsøg. Master har [sølv på 9.275](../arkiv/Hunting-Master/Soelvrunde-9275). Guld kræver 10.000.

## Zombie

På [Beginner](../arkiv/Zombie-Beginner/Guldrunde-6175) stod der 6.175 point med 5,917 s tilbage. På [Intermediate](../arkiv/Zombie-Intermediate/Guldrunde-6200) stod der 6.200 point med 2,874 s tilbage. Begge logge slutter ved en pause. Spillet bekræftede medaljerne efter genoptagelsen. Intermediate har særskilt kontrol af det røde ur i de sidste sekunder.

## Saloon

[De første seks trin](../arkiv/Saloon-Beginner/Makroer/Originaler.json) er gemt med kontrolsummer. [Markeringer](../arkiv/Saloon-Beginner/Makroer/Markeringer) viser controllerhændelser relativt til begyndelsen af det enkelte trin. [De tolv trin](../arkiv/Saloon-Beginner/Makroer/Tolv-trin.json) har `same_round = false`. De kan ikke lægges sammen til en dokumenteret gennemspilning.

[Planer](../arkiv/Saloon-Beginner/Planer) indeholder de tidligere sekvenser, og [Ekstra](../arkiv/Saloon-Beginner/Ekstra) bevarer yderligere gemte trin. I JSON kan der være filnavne på de lokale billeder, der oprindeligt blev brugt til kontrol. Billederne forbliver lokale. Sølvresultatet på 2.100 stammer fra et andet forsøg. Guld kræver 4.000.
