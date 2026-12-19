#!/usr/bin/env python3
"""Maakt snippets/kostenoverzicht.md: begroot tegenover gerealiseerd per jaar en categorie.

Invoer:
  docs/data/budget.csv                  begroting per jaar (bedragen incl. btw, prijspeil 2026)
  docs/data/kosten.csv                  gerealiseerde kosten (onderhoud, reparatie, verzekering, mrb)
  docs/data/spritmonitor-tankbeurten.csv  brandstof en AdBlue (gerealiseerd)

De pagina docs/onderhoud/hvo100-onderhoudsplan.md neemt het resultaat op met pymdownx.snippets.
Alleen standaardbibliotheek.
"""
import csv
import datetime as dt
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "docs/data"
OUT = ROOT / "snippets/kostenoverzicht.md"

CATS = [
    ("onderhoud", "Onderhoud"),
    ("reparatie", "Reparatie"),
    ("verzekering", "Verzekering"),
    ("mrb", "MRB"),
    ("brandstof", "Brandstof + AdBlue"),
]


def nl(x, d=0):
    s = f"{x:,.{d}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def eur(x):
    return "–" if x is None else f"€ {nl(x)}"


def diff(b, r):
    if b is None or r is None:
        return "–"
    v = r - b
    teken = "+" if v > 0 else ("−" if v < 0 else "")
    return f"{teken}€ {nl(abs(v))}"


def datum(s):
    return dt.datetime.strptime(s[:10], "%d.%m.%Y").date()


def load():
    budget = {}
    with (DATA / "budget.csv").open() as f:
        for r in csv.DictReader(f):
            budget[int(r["jaar"])] = {k: float(r[k]) for k, _ in CATS}

    real = defaultdict(lambda: defaultdict(float))
    regels = []
    with (DATA / "kosten.csv").open() as f:
        for r in csv.DictReader(f):
            d = datum(r["datum"])
            cat = r["categorie"].strip().lower()
            bedrag = float(r["bedrag"])
            real[d.year][cat] += bedrag
            regels.append((d, cat, bedrag, r["omschrijving"], r.get("km") or "", r.get("bron") or ""))

    with (DATA / "spritmonitor-tankbeurten.csv").open() as f:
        for r in csv.DictReader(f):
            if r["kosten"]:
                real[datum(r["datum"]).year]["brandstof"] += float(r["kosten"])
    return budget, real, sorted(regels)


def build():
    budget, real, regels = load()
    vandaag = dt.date.today()
    jaren = sorted(set(budget) | set(real))
    L = []
    a = L.append

    a("### Totaal per jaar\n")
    a("| Jaar | Begroot | Gerealiseerd | Verschil |")
    a("|---|---|---|---|")
    for j in jaren:
        b = sum(budget[j].values()) if j in budget else None
        r = sum(real[j].values()) if j in real else None
        lopend = " *(lopend)*" if j == vandaag.year else ""
        a(f"| {j}{lopend} | {eur(b)} | {eur(r)} | {diff(b, r)} |")
    a("")
    a("*Verschil = gerealiseerd min begroot; een minteken betekent onder budget. "
      "2025 en 2026 zijn niet vooraf begroot.*\n")

    a("### Begroting per categorie\n")
    a("| Jaar | " + " | ".join(n for _, n in CATS) + " | Totaal |")
    a("|---|" + "---|" * (len(CATS) + 1))
    for j in sorted(budget):
        b = budget[j]
        a(f"| {j} | " + " | ".join(eur(b[k]) for k, _ in CATS) + f" | **{eur(sum(b.values()))}** |")
    a("")

    a("### Begroot en gerealiseerd per categorie\n")
    toon = [j for j in jaren if j in real or j <= vandaag.year + 1]
    for j in reversed(toon):
        a(f'=== "{j}"\n')
        a("    | Categorie | Begroot | Gerealiseerd | Verschil |")
        a("    |---|---|---|---|")
        tb = tr = 0.0
        for k, n in CATS:
            b = budget.get(j, {}).get(k)
            r = real[j].get(k) if j in real else None
            if r is None and j in real:
                r = 0.0
            tb += b or 0
            tr += r or 0
            a(f"    | {n} | {eur(b)} | {eur(r)} | {diff(b, r)} |")
        a(f"    | **Totaal** | **{eur(tb if j in budget else None)}** | **{eur(tr if j in real else None)}** | "
          f"{diff(tb if j in budget else None, tr if j in real else None)} |")
        a("")

    a('??? info "Gerealiseerde kosten per post (excl. brandstof)"\n')
    a("    | Datum | Categorie | Omschrijving | Km-stand | Bedrag | Bron |")
    a("    |---|---|---|---|---|---|")
    for d, cat, bedrag, oms, km, bron in reversed(regels):
        kms = nl(float(km)) if km else "–"
        a(f"    | {d:%d-%m-%Y} | {dict(CATS).get(cat, cat)} | {oms} | {kms} | € {nl(bedrag, 2)} | {bron} |")
    a("")
    a("    Brandstof en AdBlue komen uit de tankbeurten op [Verbruik](../voertuig/verbruik.md).\n")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(L))
    print(f"{OUT.relative_to(ROOT)} geschreven")


if __name__ == "__main__":
    build()
