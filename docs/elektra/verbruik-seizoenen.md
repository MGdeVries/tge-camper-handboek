# Verbruik per seizoen

Schattingen per 24 uur, 24V-kant, tenzij anders vermeld. Winter is het vorstseizoen. D = overdag, N = 's nachts, D+N = beide.

!!! note "Status"
    Dit zijn berekende schattingen. Ze worden vervangen door meetwaarden (Victron SmartShunt of BMV, een week per seizoen) zodra die er zijn.

## Overzicht per verbruiker

| Verbruiker | Voorjaar / herfst | Zomer | Winter (vorst) |
|---|---|---|---|
| Koelkast Vitrifrigo (70 W, nachtmodus) | D+N, 1,0 kWh (N 0,33) | D+N, 1,0 kWh (N 0,33) | D+N, 0,6 kWh |
| Baltica (vloer, water, HHA, pulsen) | – | – | D+N, 0,1 kWh |
| Air 2D (laag/hoog) | N, 0,1 kWh | – | N, 0,15–0,35 kWh |
| Starlink Mini (2–3 u) | D, 0,1 kWh | D, 0,1 kWh | D, 0,15 kWh |
| Laptop (60 W laden, 57 Wh accu) | D, 0,06 kWh | D, 0,06 kWh | D, 0,06 kWh |
| Verlichting | N, 0,1 kWh | N, 0,05 kWh | N, 0,1 kWh |
| Domes (2 × 2 A) | N, 0,05 kWh | N, 0,05 kWh | N, 0,05 kWh |
| MaxxFan Deluxe (12V, 20 W) | N, 0,1 kWh | N, 0,2 kWh | – (dicht) |
| Ogo (8× 45 s per dag) | D, 0,012 kWh | D, 0,012 kWh | D, 0,012 kWh |
| Dashcam (15 W) | D+N, 0,36 kWh | D+N, 0,36 kWh | D+N, 0,36 kWh |
| Ablemail (36 W in, 4 u) | D+N, 0,14 kWh | D+N, 0,14 kWh | D+N, 0,14 kWh |
| Telefoons / USB | D+N, 0,05 kWh | D+N, 0,05 kWh | D+N, 0,05 kWh |
| Waterkoker (3×, ca. 0,3 kWh) | D | D | D |
| **Totaal per 24 uur** | **ca. 2,0 kWh** | **ca. 2,0 kWh** | **ca. 1,9 kWh** |

Inductie (ca. 1,9 kWh DC, 50 minuten per dag) en slow cooker (ca. 1,8 kWh DC, 8 uur) staan niet in het totaal. Inductie geldt alleen in de zomer, dagelijks. De slow cooker vooral op ritdagen.

## Grafieken

### Totaal per seizoen

<div class="chart-wrap"><canvas id="seasonChart"></canvas></div>

### Zomer tegenover winter per verbruiker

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
    data: { labels: ['Voorjaar / herfst', 'Zomer basis', 'Zomer met koken', 'Winter (vorst)'],
            datasets: [{ label: 'kWh per 24 uur', data: [2.0, 2.0, 5.7, 1.9], backgroundColor: [grey, teal, coral, blue] }] },
    options: { responsive: true, maintainAspectRatio: false, plugins: { legend: { display: false } },
               scales: { x: axis, y: { ...axis, beginAtZero: true, title: { display: true, text: 'kWh per 24 uur' } } } } });
  draw('deviceChart', { type: 'bar',
    data: { labels: ['Koelkast','Baltica','Air 2D','Starlink','Laptop','Verlichting','Domes','MaxxFan','Ogo','Dashcam','Ablemail','Telefoons'],
            datasets: [{ label: 'Zomer', data: [1.0,0,0,0.1,0.06,0.05,0.05,0.2,0.012,0.36,0.14,0.05], backgroundColor: teal },
                       { label: 'Winter (vorst)', data: [0.6,0.1,0.25,0.15,0.06,0.1,0.05,0,0.012,0.36,0.14,0.05], backgroundColor: blue }] },
    options: { responsive: true, maintainAspectRatio: false, indexAxis: 'y',
               scales: { x: { beginAtZero: true, title: { display: true, text: 'kWh per 24 uur' } }, y: axis } } });
  draw('balanceChart', { type: 'bar',
    data: { labels: ['Zonopbrengst', 'Basisverbruik', 'Inductie', 'Slow cooker'],
            datasets: [{ label: 'kWh per zomerdag', data: [3.5, 2.0, 1.9, 1.8], backgroundColor: [amber, grey, coral, coral] }] },
    options: { responsive: true, maintainAspectRatio: false, plugins: { legend: { display: false } },
               scales: { x: axis, y: { ...axis, beginAtZero: true, title: { display: true, text: 'kWh per zomerdag' } } } } });
})();
</script>

<style>
.chart-wrap { position: relative; height: 320px; margin: 0.5em 0 1.5em; }
.chart-wrap.tall { height: 380px; }
</style>

## Open punten

- Zonopbrengst in voorjaar, herfst en winter (nog te meten).
- Air 2D: uren per dag en de verdeling laag/hoog in de winter.
- Ogo: piekvermogen van het roerwerk.
- Slow cooker en eBikes: vermogen bevestigen.
