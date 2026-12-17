"""Izveido trūkstošās tabulas un to sākuma datus. Esošus datus nekad nepārraksta.

Lietošana: python izveidot_db.py
"""
from pathlib import Path

import dati

MAPE = Path(__file__).resolve().parent

# Ja tabulas nav, izpilda tai norādītos failus.
SOLI = [
    ("meistari", ["shema.sql", "sakuma_dati.sql"]),
    ("meistaru_pakalpojumi", ["meistaru_pakalpojumi.sql"]),
]


def izveidot():
    """Atgriež izpildīto failu sarakstu. Tas ir tukšs, ja viss jau bija."""
    izpilditi = []
    with dati.savienojums() as db:
        for tabula, faili in SOLI:
            if db.execute("SELECT to_regclass(%s) AS t", (tabula,)).fetchone()["t"]:
                continue
            for fails in faili:
                db.execute((MAPE / fails).read_text(encoding="utf-8"))
                izpilditi.append(fails)
    return izpilditi


if __name__ == "__main__":
    izpilditi = izveidot()
    if izpilditi:
        print("Gatavs. Izpildīts:", ", ".join(izpilditi))
    else:
        print("Visas tabulas jau ir. Nekas netika mainīts.")
