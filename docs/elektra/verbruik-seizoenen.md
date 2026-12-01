# Verbruik per seizoen

Schattingen per 24 uur in **Wh**, 24V-kant, tenzij anders vermeld. Winter is het vorstseizoen. D = overdag, N = 's nachts, D+N = beide.

!!! note "Status"
    Dit zijn berekende schattingen. Ze worden vervangen door meetwaarden (Victron SmartShunt of BMV, een week per seizoen) zodra die er zijn.

## Overzicht per verbruiker

| Verbruiker | Lente | Herfst | Zomer | Winter (vorst) |
|---|---|---|---|---|
| Koelkast Vitrifrigo (70 W, nachtmodus) | D+N, 800 | D+N, 800 | D+N, 1000 | D+N, 600 |
| Baltica (vloer, water, HHA, pulsen) | – | – | – | D+N, 100 |
| Air 2D (laag/hoog) | – | N, 100 | – | N, 150–350 |
| Starlink Mini (2–3 u) | D, 100 | D, 100 | D, 100 | D, 150 |
| Laptop (60 W laden, 57 Wh accu) | D, 60 | D, 60 | D, 60 | D, 60 |
| Verlichting | N, 100 | N, 100 | N, 50 | N, 100 |
| Domes (2 × 2 A) | N, 50 | N, 50 | N, 50 | N, 50 |
| MaxxFan Deluxe (12V, 20 W) | N, 100 | N, 100 | N, 200 | – (dicht) |
| MaxxFan Dome FAN badkamer (24 W, 30 min bij douchen) | D, 12 | D, 12 | D, 12 | D, 12 |
| MaxxFan Dome FAN keuken (24 W, 30 min bij koken) | D, 12 | D, 12 | D, 12 | – (niet in de winter) |
| Ogo (8× 45 s per dag) | D, 12 | D, 12 | D, 12 | D, 12 |
| Dashcam (15 W, 24 u) | D+N, 360 | D+N, 360 | D+N, 360 | D+N, 360 |
| Waterkoker (3× per dag) | D, 300 | D, 300 | D, 300 | D, 300 |
| Telefoons / USB | D+N, 50 | D+N, 50 | D+N, 50 | D+N, 50 |
| Ablemail AMT12-2, basisverbruik | D+N, 1 | D+N, 1 | D+N, 1 | D+N, 1 |
| Ablemail, pulsen bij lage startaccu | onbekend | onbekend | onbekend | onbekend |
| **Totaal per 24 uur** | **ca. 1950** | **ca. 2050** | **ca. 2200** | **ca. 2040** |

De dome-ventilatoren draaien elk 30 minuten per dag: de badkamer bij douchen, ook in de winter, en de keuken bij koken, niet in de winter. Lente en herfst zijn schattingen. Lente heeft geen verwarming en een zonnigere dag. Herfst heeft een beperkte Air 2D 's nachts.

Inductie (ca. 1900 Wh DC, 50 minuten per dag) en slow cooker (ca. 1800 Wh DC, 8 uur) staan niet in het totaal. Inductie geldt alleen in de zomer, dagelijks. De slow cooker vooral op ritdagen.

## Ablemail AMT12-2

Het basisverbruik van de Ablemail volgt uit de handleiding: minder dan 2 mA op 12V, en 1 Ah per 20 dagen. Dat is ongeveer 1 Wh per dag. Het is dus verwaarloosbaar.

Het pulseren is daar niet in opgenomen. Wanneer de startaccu onder de drempel komt, trekt de Ablemail elke 6 seconden enkele ampère, voor enkele seconden. Dat kan het verbruik sterk verhogen. Een schatting: 3 A gedurende 2 seconden per 6 seconden is gemiddeld 1 A, dus ongeveer 24 Ah en 290 Wh per dag. Dat getal is een voorbeeld, de werkelijke pulsduur en stroom zijn nog niet gemeten.

Uit de handleiding:
- Het apparaat laadt de startaccu bij tot ongeveer 11,5 V en 11,7 V.
- Wanneer een zonnepaneel of lader op de huishoudaccu zit, laat hij maximaal 4 A stromen van de huishoudaccu naar de startaccu, meestal minder.
- Het werkt op 12V en op 24V, en de uitgang is altijd 12V.

Consequentie: houd de startaccu boven de drempel (12,4 V of 12,8 V, afhankelijk van de instelling). Dan pulseert hij niet, en het basisverbruik blijft ongeveer 1 Wh per dag. Meet de pulsen met een SmartShunt of BMV, voordat je de cijfers in de totalen opneemt.

## Grafieken

### Totaal per seizoen

<div class="chart-wrap"><canvas id="seasonChart"></canvas></div>

### Verbruikers per seizoen

Lichte kleur = overdag, donkere kleur = 's nachts.

<div class="chart-wrap tall"><canvas id="deviceChart"></canvas></div>

### Zomer energiebalans

<div class="chart-wrap"><canvas id="balanceChart"></canvas></div>

<script src="https://cdnjs.cloudflare.com/ajax/libs/Chart.js/4.4.1/chart.umd.min.js"></script>
<script>
(function () {
  const teal = '#1D9E75', blue = '#378ADD', amber = '#BA7517', coral = '#D85A30', grey = '#888780';
  const axis = { ticks: { font: { size: 12 } } };
  function draw(id, cfg) { const el = document.getElementById(id); if (el) new Chart(el, cfg); }
  draw('seasonChart', { type: 'bar',
    data: { labels: ['Lente', 'Herfst', 'Zomer basis', 'Zomer met koken', 'Winter (vorst)'],
            datasets: [{ label: 'Wh per 24 uur', data: [1950, 2050, 2200, 5880, 2040], backgroundColor: [teal, grey, amber, coral, blue] }] },
    options: { responsive: true, maintainAspectRatio: false, plugins: { legend: { display: false } },
               scales: { x: axis, y: { ...axis, beginAtZero: true, title: { display: true, text: 'Wh per 24 uur' } } } } });
  const lichte = { Lente: '#9FE1CB', Herfst: '#D3D1C7', Zomer: '#FAC775', Winter: '#85B7EB' };
  const donker = { Lente: '#0F6E56', Herfst: '#444441', Zomer: '#854F0B', Winter: '#0C447C' };
  const D = {
    Lente:  [470,0,0,100,60,0,0,0,12,12,12,180,300,25,0.5],
    Herfst: [470,0,0,100,60,0,0,0,12,12,12,180,300,25,0.5],
    Zomer:  [670,0,0,100,60,0,0,0,12,12,12,180,300,25,0.5],
    Winter: [400,50,0,150,60,0,0,0,12,0,12,180,300,25,0.5]
  };
  const N = {
    Lente:  [330,0,0,0,0,100,50,100,0,0,0,180,0,25,0.5],
    Herfst: [330,0,100,0,0,100,50,100,0,0,0,180,0,25,0.5],
    Zomer:  [330,0,0,0,0,50,50,200,0,0,0,180,0,25,0.5],
    Winter: [200,50,250,0,0,100,50,0,0,0,0,180,0,25,0.5]
  };
  const seasonen = ['Lente', 'Herfst', 'Zomer', 'Winter'];
  const datasets = [];
  seasonen.forEach(s => {
    datasets.push({ label: s + ' overdag', data: D[s], stack: s, backgroundColor: lichte[s] });
    datasets.push({ label: s + ' \'s nachts', data: N[s], stack: s, backgroundColor: donker[s] });
  });
  draw('deviceChart', { type: 'bar',
    data: { labels: ['Koelkast','Baltica','Air 2D','Starlink','Laptop','Verlichting','Domes','MaxxFan Deluxe','Dome badkamer','Dome keuken','Ogo','Dashcam','Waterkoker','Telefoons','Ablemail (basis)'], datasets: datasets },
    options: { responsive: true, maintainAspectRatio: false, indexAxis: 'y',
               scales: { x: { stacked: true, beginAtZero: true, title: { display: true, text: 'Wh per 24 uur' } }, y: { stacked: true, ...axis } } } });
  draw('balanceChart', { type: 'bar',
    data: { labels: ['Zonopbrengst', 'Basisverbruik', 'Inductie', 'Slow cooker'],
            datasets: [{ label: 'Wh per zomerdag', data: [3500, 2200, 1900, 1800], backgroundColor: [amber, grey, coral, coral] }] },
    options: { responsive: true, maintainAspectRatio: false, plugins: { legend: { display: false } },
               scales: { x: axis, y: { ...axis, beginAtZero: true, title: { display: true, text: 'Wh per zomerdag' } } } } });
})();
</script>

<style>
.chart-wrap { position: relative; height: 320px; margin: 0.5em 0 1.5em; }
.chart-wrap.tall { height: 620px; }
</style>

## Open punten

- Zonopbrengst in lente, herfst en winter (nog te meten).
- Air 2D: uren per dag en de verdeling laag/hoog in de winter en herfst.
- Ablemail: pulsduur en stroom bij lage startaccu, meten met een SmartShunt of BMV.
- Ogo: piekvermogen van het roerwerk.
- Slow cooker en eBikes: vermogen bevestigen.
