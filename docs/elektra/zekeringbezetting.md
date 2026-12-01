# Zekeringbezetting per kast

Berekening van de bezetting van de zekeringkasten, op basis van de verbruiken uit [Verbruik per seizoen](verbruik-seizoenen.md). De verbruikerslijst per kast is bewust niet overgenomen uit het oude mapping-blad; deze pagina bepaalt de bezetting opnieuw.

## Uitgangspunten

- Inverter: Victron MultiPlus-II 24/3000/70-32, 3000 VA continu, rendement ca. 88%.
- DC-DC 24V naar 12V: 20 A uitgang (240 W), rendement ca. 90%. Zekeringen met factor 1,25.
- Zomer: inductie 50 minuten per dag op 2000 W. Slow cooker 8 uur op 200 W, vooral op ritdagen.

## Zekeringen DC-DC

| Positie | Nr. | Waarde | Reden |
|---|---|---|---|
| 24V-ingang (kast 2) | 216 | **15 A** | Bij volle 20 A uitgang trekt de DC-DC ca. 11 A uit 24V; × 1,25 ≈ 14 A. |
| 12V-uitgang (kast 4) | – | **25 A** | 20 A × 1,25. Beschermt de 12V-groep en de kabel. |

## Bezetting per kast

### AC (kast 5xx, 230 V)

| Nr. | Verbruiker | Regel |
|---|---|---|
| 501 | Inductie (2000 W, 8,7 A) | Eigen automaat. Mag met de slow cooker. |
| 502 | Waterkoker (1500 W) óf slow cooker (200 W) | Niet samen met de airfryer. |
| 503 | Buitenkeuken (2000 W) | Nooit samen met inductie. |
| 504 | eBikes (1380 W, 6 A) | Niet samen met inductie. |

**Regel:** de inverter-verbruikers (inductie, buitenkeuken, waterkoker, eBikes) draaien nooit meer dan 3000 VA tegelijk.

### DC 24V

- **Kast 1 (101–118):** warmtewisselaars, waterpomp, vorstkabels, fridge (60 W, start tot 7,5 A), dashcam, USB PD.
- **Kast 2 (201–218):** lampen, MaxxFan-led, ventielen, Autoterm-pompen, Ablemail (217, 36 W in), DC-DC-ingang (216, 15 A).

### 12V (kast 4, 401–412)

- Totaal bij alles aan: ca. 208 W, ca. 17 A. Binnen de 20 A van de DC-DC.
- Ogo: 8× per dag 45 s roerwerk, ca. 6 minuten per dag. Blijft op kast 4.

### Kast 3 (301–306, mini boven de bestuurdersdeur)

- Dashcam (15 W, 24 uur, 360 Wh per dag), Ablemail-invoer (36 W), één spare.

## Tijdschema van de inverter

Voorbeeld van een dag, zodat inverter-verbruikers nooit samenvallen.

| Tijd | Verbruiker | Vermogen |
|---|---|---|
| 07:00 | Waterkoker | 1500 W |
| 10:00 | Waterkoker | 1500 W |
| 14:00 | Waterkoker | 1500 W |
| 14:20–17:20 | eBikes | 1380 W |
| 18:30–19:20 | Inductie | 2000 W |
| 21:00 | Waterkoker | 1500 W |
| 08:00–16:00 | Slow cooker (ritdag, indicatief) | 200 W |

Op een ritdag, met slow cooker en eBikes samen, is het hoogste punt 1580 VA. Met inductie erbij loopt het niet op, want die staat er dan niet naast.

## Open punten

- Slow cooker: vermogen bevestigen (schatting 200 W).
- eBikes: 1380 W controleren, dat lijkt hoog voor een fietslader.
- Ogo: piekvermogen van het roerwerk.
- Zekering 216: bevestigen met de datasheet van de DC-DC.
- DC-zekering naar de inverter: niet op kast 1–4, maar direct aan de accu of het busbar.
