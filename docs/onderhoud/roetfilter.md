# Roetfilter (DPF)

Status van het roetfilter, alle uitlezingen en wat je doet tijdens een regeneratie.

## Huidige status

Laatste uitlezing met de app VAG DPF bij **40.954 km** (19-12-2026), tijdens het rijden. De filterinstellingen in de app zijn aangepast zodat de vulgraad maximaal 100 % is; de percentages van de eerste uitlezing (36.933 km) waren met de oude instelling berekend en zijn daarom niet vergelijkbaar.

| Meetwaarde | 36.933 km | **40.954 km** | Betekenis |
|---|---|---|---|
| Oil ash residue (olie-as) | 15,34 g (14 %) | **17,11 g (16 %)** | Bepaalt de levensduur van het filter. As komt uit de additieven in de motorolie en verbrandt niet weg bij regeneratie. |
| Vulgraad (roet volgens model) | – | **90 %** | Bij 100 % start de ECU een regeneratie. |
| Soot mass calculated | 26,14 g | **26,99 g** | Roetmassa volgens het rekenmodel van de motorcomputer. |
| Soot mass measured | 14,69 g | **11,21 g** | Roetmassa afgeleid uit de verschildruk. Fysiek zit er ruim de helft minder roet in dan het model rekent. |
| Afstand / tijd sinds laatste regeneratie | 165 km / 159 min | **165 km / 218 min** | |
| Regeneratie actief | – | **nee** (naspuiting 2 en 3: 0,00 mg/slag) | |
| Verschildruk | 17 hPa (stationair) | **19 hPa** (rijdend 17–321 hPa) | Laag bij lage flow, loopt op bij vermogen. Normaal. |
| Uitlaatgastemperatuur in / uit DPF | 109 / 87 °C (stationair) | **257 / 295 °C** (rijdend) | |
| Lagedruk-EGR-klep | – | 93 % gesloten (4–100 %) | |

## Wat dit zegt

- **Het filter is gezond.** 16 % as na bijna 41.000 km is laag.
- **Levensduurprognose:** tussen beide metingen kwam er 1,77 g as bij over 4.021 km, ofwel ±0,44 g per 1.000 km. Dat sluit aan bij het gemiddelde sinds nieuw (±0,42 g per 1.000 km). 16 % komt overeen met een asgrens van ±107 g; bij dit tempo is **100 % rond 245.000–255.000 km** bereikt. Reken op **±250.000 km** tot reinigen nodig is, zolang het olieverbruik laag blijft.
- **HVO verlaagt de as nauwelijks.** As komt uit de motorolie, niet uit de brandstof. Wat HVO wel doet: minder echt roet. Dat zie je terug: het gemeten roet (11,2 g) is minder dan de helft van wat het model rekent (27,0 g). De ECU regenereert op basis van het model, dus even vaak als op gewone diesel.
- **Regeneratie komt eraan.** Met 90 % vulgraad start binnen afzienbare tijd een regeneratie. Probeer die dan af te laten ronden (zie hieronder). Afgebroken regeneraties zijn de belangrijkste bron van **olieverdunning**.
- **Correctie op de eerste analyse:** daar stond dat 113 % vulgraad op een afgebroken regeneratie wees. Dat percentage kwam door de oude app-instelling; met de juiste instelling is daar geen aanwijzing voor.

## Advies bij een regeneratie

Je herkent een lopende regeneratie aan een verhoogd stationair toerental (±950–1.000 tpm), een koelventilator die blijft draaien na afzetten en soms een hoger verbruik in de boordcomputer. Rijd dan als het kan **15–30 minuten door** buiten de stad, zodat de cyclus afrondt. Zet de motor niet af tijdens de regeneratie als je kort daarna toch verder rijdt.

!!! tip "Controle via de Core Pro"
    Zodra de CAN-busdata via de Pekaway Core Pro binnenkomt, is "regeneratie actief" een nuttig signaal om op het display te tonen. Dan weet je wanneer je beter even doorrijdt.

## Olieverbruik

Hoeveel olie de motor verbruikt bepaalt hoe snel de as in het roetfilter oploopt. Deze tabel komt automatisch uit de notities bij de onderhoudsregels in Spritmonitor ("Added … cc", met de stand van de peilstok).

--8<-- "olieverbruik.md"

## Alle uitlezingen

| Datum | Km-stand | Olie-as | Soot calc. | Soot measured | Afstand sinds regeneratie | Verschildruk |
|---|---|---|---|---|---|---|
| 19-12-2026 | 40.954 | 17,11 g (16 %) | 26,99 g (90 %) | 11,21 g | 165 km | 19 hPa (rijdend) |
| 12-2026 | 36.933 | 15,34 g (14 %) | 26,14 g (oude app-instelling) | 14,69 g | 165 km | 17 hPa (stationair) |
