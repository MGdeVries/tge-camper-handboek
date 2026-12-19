# Onderhoudsplan op HVO100

Onderhoudsplan, kostenoverzicht en HVO100-analyse voor deze bus: een **MAN TGE 3.180 4x4** (technisch gelijk aan de VW Crafter 2e generatie), gebouwd in 11-2024.

!!! info "Uitgangspunten"
    - **Brandstof:** structureel **HVO100** (EN 15940 / XTL). Buiten Europa waar nodig gewone diesel (EN 590).
    - **Motorolie:** zelf gekozen vast interval van **20.000 km of 1 jaar**, met olie volgens **VW 507.00** (0W-30 of 5W-30 LongLife). Af fabriek staat de bus op een variabel interval van **50.000 km of 2 jaar** (PR VI4).
    - **Jaarkilometrage:** ±22.000 km. Gebruik: wekelijks woon-werkritten, wintersport in de Alpen (tot −20 °C), zomerreizen, op termijn ook afgelegen gebieden.
    - Bedragen zijn **richtprijzen in Nederland, incl. btw**, peildatum eind 2026. Vraag altijd een offerte op chassisnummer.
    - Waar *VW* staat, geldt het ook voor MAN: de TGE volgt het onderhoudsschema van de Crafter (zie [Reparatie-informatie](reparatie.md)).

## Voertuigprofiel

| Onderdeel | Uitvoering | Opmerking |
|---|---|---|
| Model | MAN TGE 3.180 4x4, lange wielbasis, hoog dak | gelijk aan VW Crafter SY, 4MOTION |
| Motor | 2.0 TDI (EA288-familie), **130 kW / 177 pk**, motorcode **DMZB** (biturbo), Euro 6e met DPF en AdBlue/SCR | |
| HVO-goedkeuring | VW keurt alle 4-cilinder-TDI's goed die vanaf eind juni 2021 zijn geleverd | controleer de **XTL-sticker** in de tankklep |
| Motorolie | VW 507.00, ±7,4 l incl. filter | inhoud nog bevestigen in het instructieboekje |
| Versnellingsbak | Aisin 8-traps koppelomvormer-automaat **AQ450** (VW 09Q, bakcode VPG) | VW: "lifetime"-vulling |
| 4x4 | **Haldex-lamellenkoppeling** (4MOTION) vóór het achterdifferentieel, hoekoverbrenging aan de versnellingsbak | |
| Achteras | mechanische, handmatig inschakelbare **differentieelsper** (PR 1Y4) | |
| Banden | 235/65 R16C 115/113 R allseason, 4,1 / 4,2 bar bij volle belading | zie [Voertuig](../voertuig/index.md#banden-en-bandenspanning) |

---

## 1. Roetfilter (DPF): huidige status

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

### Wat dit zegt

- **Het filter is gezond.** 16 % as na bijna 41.000 km is laag.
- **Levensduurprognose:** tussen beide metingen kwam er 1,77 g as bij over 4.021 km, ofwel ±0,44 g per 1.000 km. Dat sluit aan bij het gemiddelde sinds nieuw (±0,42 g per 1.000 km). 16 % komt overeen met een asgrens van ±107 g; bij dit tempo is **100 % rond 245.000–255.000 km** bereikt. Reken op **±250.000 km** tot reinigen nodig is, zolang het olieverbruik laag blijft.
- **HVO verlaagt de as nauwelijks.** As komt uit de motorolie, niet uit de brandstof. Wat HVO wel doet: minder echt roet. Dat zie je terug: het gemeten roet (11,2 g) is minder dan de helft van wat het model rekent (27,0 g). De ECU regenereert op basis van het model, dus even vaak als op gewone diesel.
- **Regeneratie komt eraan.** Met 90 % vulgraad start binnen afzienbare tijd een regeneratie. Probeer die dan af te laten ronden (zie hieronder). Afgebroken regeneraties zijn de belangrijkste bron van **olieverdunning**.
- **Correctie op de eerste analyse:** daar stond dat 113 % vulgraad op een afgebroken regeneratie wees. Dat percentage kwam door de oude app-instelling; met de juiste instelling is daar geen aanwijzing voor.

### Advies bij een regeneratie

Je herkent een lopende regeneratie aan een verhoogd stationair toerental (±950–1.000 tpm), een koelventilator die blijft draaien na afzetten en soms een hoger verbruik in de boordcomputer. Rijd dan als het kan **15–30 minuten door** buiten de stad, zodat de cyclus afrondt. Zet de motor niet af tijdens de regeneratie als je kort daarna toch verder rijdt.

!!! tip "Controle via de Core Pro"
    Zodra de CAN-busdata via de Pekaway Core Pro binnenkomt, is "regeneratie actief" een nuttig signaal om op het display te tonen. Dan weet je wanneer je beter even doorrijdt.

---

## 2. Gewone diesel (B7) versus HVO100

### Wat verandert er door HVO100?

- **Geen andere olie, filters of onderdelen nodig.** De motor is af fabriek goedgekeurd voor EN 15940. Blijf VW 507.00-olie en originele filters gebruiken.
- **Geen additieven nodig.** HVO heeft een hoog cetaangetal (±70–80 tegen ±51 minimaal voor EN 590), bevat geen FAME en is standaard voorzien van smeringsadditief volgens de norm.
- **Mengen en terugwisselen mag.** HVO en EN 590-diesel mogen in elke verhouding gemengd worden. Op reis gewoon diesel tanken waar geen HVO is, is geen probleem.
- **Iets meer liters.** HVO heeft een lagere dichtheid (±0,78 kg/l tegen ±0,83 kg/l). Reken op **2–4 % hoger volumeverbruik**; de energie per kilo is iets hoger.
- **Koudebestendigheid verschilt per leverancier en seizoen.** Veel Nederlandse HVO100 heeft een filtreerbaarheidsgrens (CFPP) rond −20 °C of lager, maar niet alle. Voor wintersport tot −20 °C: **controleer het productblad van je vaste pomp** of tank vóór vertrek nog vol met HVO van een bekende winterkwaliteit. Gewone Alpen-winterdiesel is ook een goede optie.
- **Olieverdunning blijft het aandachtspunt.** Tijdens regeneratie spuit de motor na (*post injection*). Bij een afgebroken regeneratie komt een deel daarvan in de olie. HVO heeft een smaller kooktraject dan B7 en verdampt redelijk goed uit warme olie, maar de ECU regenereert even vaak. Met je interval van **20.000 km / jaarlijks** is dit ruim afgedekt.
- **AdBlue.** In metingen is de NOx-uitstoot met HVO gelijk tot iets lager. Een merkbare besparing op AdBlue moet je niet verwachten. Wel minder roet en geen FAME-afzettingen, dus mogelijk minder vervuiling rond injector en sensoren.
- **Reinigende werking.** HVO kan oude afzettingen uit het brandstofsysteem losmaken. Bij een bus die van nieuw af HVO rijdt speelt dat nauwelijks. Houd je aan het normale brandstoffilterinterval.

### Overzicht per onderdeel

De levensduurverschillen hieronder zijn **verwachtingen** op basis van hoe de brandstoffen werken, geen meetwaarden voor deze motor.

| Onderdeel | B7-diesel + VW-interval (50.000 km / 2 jaar) | HVO100 + 20.000 km / 1 jaar | Wat het in de praktijk betekent |
|---|---|---|---|
| **Motorolie** | Lange intervallen, meer roet en brandstof in de olie aan het eind van het interval | Elke 20.000 km of jaarlijks, ±€ 250–300 per keer | Hogere oliekosten, betere bescherming van turbo's, lagers, zuigerveren en distributie |
| **Roetfilter (DPF)** | As-opbouw vooral door olieverbruik | Vrijwel gelijke as-opbouw; minder echt roet | Nauwelijks verschil in DPF-levensduur. Verse olie en weinig olieverbruik helpen het meest. |
| **EGR-klep en -koeler** | Roet en koolaanslag bouwen op, vooral bij korte ritten | Minder roet in het uitlaatgas | Naar verwachting minder vervuiling; geen garantie dat een EGR-reparatie (± € 700–1.200) wegblijft |
| **Verstuivers en hogedrukpomp** | FAME (tot 7 %) kan afzettingen vormen | Geen FAME, schone verbranding | Naar verwachting minder kans op vervuilde verstuivers (revisie ± € 1.200–2.200) |
| **Zuigerveren en olieverbruik** | Meer kans op koolaanslag bij lange olie-intervallen | Schone olie, minder aanslag | Lager olieverbruik op lange termijn, en dus ook minder as in het DPF |
| **AdBlue / SCR** | Normaal verbruik | Gelijk tot iets lager | Geen noemenswaardig kostenverschil |
| **Brandstoffilter** | Volgens schema | Volgens schema; geen additieven nodig | Gelijk interval |
| **Distributie, remmen, 4x4, automaat** | Mechanische en tijdgebonden slijtage | **Identiek** | Hier zit het grootste deel van het onderhoudsbudget |

---

## 3. Aandachtspunten voor deze uitvoering

### 8-traps Aisin-automaat (AQ450)
VW noemt de ATF-vulling *lifetime*. Een zware camper op of rond 3.500 kg, met bergritten en eventueel een aanhanger, belast de olie zwaar. **Advies: preventief verversen elke 80.000–100.000 km of 5 jaar** met de originele ATF-specificatie, bij voorkeur bij een specialist met ervaring in deze bak (± € 350–500). Groot voordeel tegenover een handbak: geen koppeling of tweemassavliegwiel om te vervangen.

### Haldex-koppeling (4MOTION)
- Olie verversen **elke 3 jaar** (zo staat het voor de Haldex 5e generatie in de VW-schema's; bij nieuwere modeljaren van andere VW-modellen soms 2 jaar, **check het servicedocument van deze bus**). Bij 22.000 km/jaar valt dat rond 60.000 km.
- **Correctie op de eerste versie:** de 5e generatie heeft **geen los filter** meer. Er zit een **zeefje aan de pomp**. Vervangen is niet voorgeschreven, maar het **zeefje laten reinigen** bij elke olieverversing is goedkoop en voorkomt dat de pomp verstopt raakt.
- Na de olieverversing moet de koppeling soms met diagnose (ODIS) worden ingeleerd; vraag of de werkplaats dat kan.
- Kosten: ± € 150–250.

### Hoekoverbrenging en achterdifferentieel
VW schrijft hier geen vast interval voor. **Preventief verversen rond 120.000 km of 6 jaar** (± € 150–250). Bij veel waadwerk of zand eerder controleren op water in de olie.

### Differentieelsper achter
Gebruik de sper **een paar keer per jaar** kort op een onverharde ondergrond, zodat het mechaniek niet vastzit als je hem echt nodig hebt.

### Cardanas
Boven ±200.000 km de steunlagers en kruiskoppelingen controleren op speling en trillingen. Bij elke grote beurt laten meekijken.

### Banden en remmen
- Door het gewicht en de windvang slijten remmen en banden sneller dan bij een lege bestelbus.
- Bij 4MOTION **altijd vier gelijke banden** met weinig profielverschil (max. ±2 mm voor/achter), anders werkt de Haldex-koppeling continu en slijt hij sneller.
- Banden niet ouder laten worden dan **6–8 jaar**, ook bij voldoende profiel (camperbanden staan veel stil).
- Voor wintersport: allseason met **3PMSF-symbool** (sneeuwvlok in berg) en sneeuwkettingen mee.
- **Uitlijnen** na de ombouw, omdat het gewicht en de gewichtsverdeling veranderen.

### Standkachels op HVO
De bus heeft een fabrieksstandkachel (Webasto Thermo Top Evo, alleen motor/cabine) en krijgt Autoterm-kachels voor het woongedeelte (zie [Verwarming](../verwarming/index.md)). Die draaien op dezelfde brandstof.

- **Controleer per kachel in de handleiding of EN 15940 (HVO/XTL) is toegestaan.** Dat verschilt per merk en type.
- Laat elke kachel **ook in de zomer maandelijks 10–15 minuten op vol vermogen** draaien om koolaanslag en vastzittende pompen te voorkomen.
- Laat de dieselkachels **elke 2 jaar** nakijken (gloeistift, brander, brandstoffilter in de doseerpomp, uitlaat).

### Ver van een dealer
Voor reizen naar afgelegen gebieden (bijvoorbeeld de Marokkaanse woestijn):
- Distributieriem en waterpomp liever ruim vóór het einde van het interval laten doen dan onderweg.
- Reserve meenemen: luchtfilter, brandstoffilter, multiriem, een liter motorolie (VW 507.00), Haldex- en ATF-olie zijn niet overal te koop.
- In stof en zand het **luchtfilter vaker controleren** en na terugkomst vervangen.
- Bij twijfelachtige lokale diesel: tank niet leeg rijden, overweeg een extra voorfilter met waterafscheider.

---

## 4. Vaste onderhoudspunten

| Onderdeel | Interval in dit plan | Basis | Opmerking |
|---|---|---|---|
| Motorolie + filter + aftapplug | **20.000 km of 1 jaar** | eigen keuze (VW: variabel tot 50.000 km / 2 jaar) | VW 507.00 |
| Interieurfilter (pollenfilter) | elke 1–2 jaar | VW-schema | bij veel stof jaarlijks |
| Luchtfilter | ±60.000–90.000 km of 4 jaar | VW-schema, zie servicedocument | in stof vaker |
| Brandstoffilter | ±60.000–90.000 km | VW-schema, zie servicedocument | |
| Remvloeistof | **eerst na 3 jaar, daarna elke 2 jaar** | VW-schema | |
| Haldex-olie + zeefje reinigen | elke 3 jaar | VW-schema (gen 5) | |
| ATF automaat | 80.000–100.000 km of 5 jaar | eigen preventieve keuze | VW: lifetime |
| Hoekoverbrenging + achterdifferentieel | ±120.000 km of 6 jaar | eigen preventieve keuze | VW: geen vast interval |
| Distributieriem + waterpomp + multiriem | **±200.000 km of 10 jaar, wat eerst komt** | VW geeft voor de Crafter 2.0 TDI intervallen tussen 100.000 en 210.000 km (afhankelijk van motor en uitvoering) | **exact interval voor DMZB opvragen bij de dealer** |
| Koelvloeistof (G12evo) | bij de distributiewissel | VW: geen vast interval | |
| Airco | elke 2 jaar onderhoud | gangbaar advies | |
| Startaccu en 2e accu (AGM) | jaarlijks testen, vervanging na ±5–7 jaar | gangbaar | |
| APK | eerst na 3 jaar (11-2027), daarna jaarlijks | RDW, diesel bedrijfsauto | bij registratie als kampeerauto opnieuw nagaan |
| Standkachels | maandelijks laten draaien, elke 2 jaar nakijken | fabrikant | |
| Bodem en holle ruimtes | na elk wintersportseizoen onderkant afspuiten, jaarlijks holleruimtebescherming controleren | gangbaar | zout uit de Alpen |

---

## 5. Richtprijzen (Nederland, incl. btw)

| Onderhoudspost | VAG-specialist / universeel | MAN- of VW Bedrijfswagens-dealer | Toelichting |
|---|---|---|---|
| Kleine olieservice | € 220 – 300 | € 300 – 400 | olie VW 507.00, filter, aftapplug |
| Grote beurt (excl. distributie) | € 550 – 750 | € 750 – 950 | olie, lucht-, brandstof- en interieurfilter, inspectie |
| Distributieriem + waterpomp + multiriem | € 950 – 1.250 | € 1.200 – 1.550 | incl. rollen, rekbouten, koelvloeistof, vacuüm ontluchten |
| ATF automaat verversen / spoelen | € 350 – 500 | € 450 – 650 | 8-traps AQ450 |
| Haldex-olie + zeefje reinigen | € 150 – 250 | € 220 – 320 | |
| Olie hoekoverbrenging + achterdifferentieel | € 150 – 250 | € 200 – 300 | |
| Remvloeistof | € 70 – 110 | € 90 – 140 | |
| DPF professioneel reinigen | € 350 – 600 | – | incl. uit- en inbouw en as-reset |
| DPF nieuw | – | € 1.500 – 3.500 | |

---

## 6. Jaarplan onderhoud bij 22.000 km per jaar

Startpunt: 40.954 km in december 2026. Elk jaar zit er een olieservice in (20.000 km of jaarlijks) en vanaf 2027 een APK. De **begroting** is het midden van de richtprijs en komt terug in de [kostenbegroting](#7-kostenbegroting-begroot-en-gerealiseerd).

| Jaar | Leeftijd | Verwachte km-stand | Werkzaamheden | Richtprijs | Begroot |
|---|---|---|---|---|---|
| **2027** | 3 jaar | ±59.000 km | olieservice + interieurfilter + **eerste remvloeistof** + **Haldex-olie en zeefje** + eerste **APK** | € 550 – 800 | **€ 675** |
| **2028** | 4 jaar | ±81.000 km | grote beurt (**lucht-, brandstof- en interieurfilter**) + **ATF automaat** + APK | € 950 – 1.300 | **€ 1.125** |
| **2029** | 5 jaar | ±103.000 km | olieservice + remvloeistof + accu's testen (evt. vervangen) + airco + APK | € 550 – 1.100 | **€ 825** |
| **2030** | 6 jaar | ±125.000 km | olieservice + **2e Haldex-olie** + **olie hoekoverbrenging en achterdifferentieel** + remblokken/-schijven + APK | € 850 – 1.500 | **€ 1.175** |
| **2031** | 7 jaar | ±147.000 km | grote beurt + remvloeistof + airco + **4 banden** (leeftijd) + APK | € 1.400 – 2.300 | **€ 1.850** |
| **2032** | 8 jaar | ±169.000 km | olieservice + **2e ATF** + APK | € 600 – 850 | **€ 725** |
| **2033** | 9 jaar | ±191.000 km | grote beurt + **distributieriem, waterpomp, multiriem en koelvloeistof** + **3e Haldex-olie** + remvloeistof + airco + APK | € 1.900 – 2.700 | **€ 2.300** |
| **2034** | 10 jaar | ±213.000 km | olieservice + **schokdempers en draagarmrubbers** + **gloeibougies** + cardanas controleren + APK | € 1.200 – 2.000 | **€ 1.600** |
| **2035** | 11 jaar | ±235.000 km | olieservice + remvloeistof + airco + **accu's vervangen** + APK | € 500 – 900 | **€ 700** |
| **2036** | 12 jaar | ±257.000 km | grote beurt + **3e ATF** + **2e hoekoverbrenging/differentieel** + **4e Haldex-olie** + **DPF reinigen** (as ±100 %) + wiellagers controleren + APK | € 1.700 – 2.600 | **€ 2.150** |
| **2037** | 13 jaar | ±279.000 km | olieservice + remvloeistof + airco + remmen rondom + APK | € 650 – 1.150 | **€ 900** |
| **2038** | 14 jaar | ±301.000 km | olieservice + **4 banden** (leeftijd) + APK | € 1.000 – 1.500 | **€ 1.260** |
| **2039** | 15 jaar | ±323.000 km | grote beurt + **5e Haldex-olie** + remvloeistof + airco + koelslangen en keerringen controleren + APK | € 1.100 – 1.900 | **€ 1.500** |

Daarna loopt het ritme door: ATF in 2040, de **2e distributieriem met waterpomp en multiriem rond 2043** (±411.000 km, € 1.200 – 1.600).

!!! note "Distributieriem eerder doen?"
    Het plan gaat uit van ±200.000 km of 10 jaar. Staat er een lange reis naar afgelegen gebied op het programma rond 2031–2033, dan is het verstandig de riem **vóór vertrek** te laten vervangen, ook al is het interval nog niet bereikt.

### Doorkijk richting 500.000 km

- **350.000–400.000 km:** verstuivers laten testen, EGR-klep en turbo-actuatoren controleren, slangen van de inlaat vernieuwen (± € 1.600–2.800).
- **400.000–450.000 km:** revisie wielophanging, bladveren achter controleren (± € 1.900–2.800).
- **450.000–500.000 km:** kleine olielekken verhelpen (keerringen aandrijfassen en differentieel, kleppendekselpakking, koelslangen) en het normale 4x4- en automaatonderhoud (± € 1.000–1.800).

---

## 7. Kostenbegroting: begroot en gerealiseerd

Alle autokosten per jaar, in vijf categorieën. **Gerealiseerd** komt uit de rekeningen en uit Spritmonitor; brandstof en AdBlue worden bij elke build van de site automatisch bijgewerkt uit de [tankbeurten](../voertuig/verbruik.md).

!!! info "Uitgangspunten begroting (prijspeil 2026, incl. btw)"
    - **Onderhoud:** het midden van de richtprijs uit het [jaarplan](#6-jaarplan-onderhoud-bij-22000-km-per-jaar), inclusief APK en banden.
    - **Reparatie:** buffer voor onvoorziene reparaties buiten garantie: € 300 per jaar t/m 2029, € 600 in 2030–2034, € 900 vanaf 2035.
    - **Verzekering:** huidige premie € 106,23 per maand.
    - **MRB:** huidige € 211 per kwartaal (tarief bestelauto). Bij inschrijving als kampeerauto verandert de MRB, en vaak ook de verzekering.
    - **Brandstof + AdBlue:** 22.000 km × 9,4 l/100 km × € 2,50 per liter HVO100 ≈ € 5.170, plus ±€ 30 AdBlue.
    - Geen inflatiecorrectie. Ombouwkosten van de camper (accessoires) tellen niet mee.

--8<-- "kostenoverzicht.md"

## 8. Zelf controleren

### Elke maand of voor een lange rit
- [ ] Oliepeil op de peilstok, op een vlakke ondergrond, warme motor, 5 minuten na afzetten. **Stijgt het oliepeil tussen twee wissels, dan is er brandstof in de olie** (afgebroken regeneraties). Meld dat bij de volgende beurt.
- [ ] Koelvloeistof, ruitensproeiervloeistof, AdBlue-melding
- [ ] Bandenspanning koud (4,1 bar voor / 4,2 bar achter bij volle belading)
- [ ] Standkachels 10–15 minuten laten draaien

### Elk jaar bij de olieservice
- [ ] DPF-waarden uitlezen en in de log onderaan zetten
- [ ] Foutcodes uitlezen (OBDLink MX of VAG-diagnose)
- [ ] Remmen, onderstel, cardanas en lekkages laten meekijken
- [ ] Differentieelsper testen

## 9. Offerte-checklist voor de grote beurt met distributiewissel

Vraag een gespecificeerde offerte aan op chassisnummer:

- [ ] **Distributieset en waterpomp:** riem, spanrol, geleiderollen, nieuwe rekbouten, waterpomp, koelvloeistof (G12evo) en vacuüm ontluchten
- [ ] **Multiriem-set:** riem, spanner en looprol (nu alles toch open ligt)
- [ ] **Olieservice:** VW 507.00, oliefilter, nieuwe aftapplug
- [ ] **Filters:** lucht, brandstof, interieur
- [ ] **Aandrijflijn:** ATF automaat, Haldex-olie met zeefje reinigen en inleren, olie hoekoverbrenging en achterdifferentieel (afhankelijk van interval)
- [ ] **Remvloeistof**
- [ ] **Inspectie en diagnose:** remmen, onderstel, cardanas-steunlagers, foutcodes, **DPF-asbelasting** en roetwaarden

---

## Onderhoudslog

### DPF-uitlezingen

| Datum | Km-stand | Olie-as | Soot calc. | Soot measured | Afstand sinds regeneratie | Verschildruk |
|---|---|---|---|---|---|---|
| 19-12-2026 | 40.954 | 17,11 g (16 %) | 26,99 g (90 %) | 11,21 g | 165 km | 19 hPa (rijdend) |
| 12-2026 | 36.933 | 15,34 g (14 %) | 26,14 g (oude app-instelling) | 14,69 g | 165 km | 17 hPa (stationair) |

### Uitgevoerd onderhoud en reparaties

Zie de lijst *Gerealiseerde kosten per post* onder [Kostenbegroting](#7-kostenbegroting-begroot-en-gerealiseerd). Bron: `docs/data/kosten.csv`.

## Bronnen
- [Volkswagen – XTL-dieselbrandstof en goedgekeurde motoren](https://www.volkswagen.co.uk/en/owners-and-services/my-car/xtl-diesel-fuel.html)
- [repareo – Zahnriemenwechsel VW Crafter (intervallen)](https://www.repareo.de/zahnriemenwechsel-vw-crafter/)
- [carwiki – Ölstand und Ölfreigaben VW Crafter II](https://carwiki.de/vw-crafter-oelstand-pruefen-nachfuellen/)
- [JCR – Haldex generatie 5: geen los filter, wel een zeef](https://jcr-leeds.com/haldex-servicing-gen5)
- [gearboxlist – VW AQ450 (09Q voor de Crafter)](https://gearboxlist.com/volkswagen/aq450/)
- MAN-instructieboekje TGE (11-2024), eigen archief
