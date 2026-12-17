"""Vienreiz izveido tabulas un sākuma datus. Esošus datus nekad nepārraksta.

Lietošana: python izveidot_db.py
"""
from pathlib import Path

import dati

MAPE = Path(__file__).resolve().parent


def izveidot():
    """Atgriež True, ja tabulas izveidoja, un False, ja tās jau bija."""
    with dati.savienojums() as db:
        if db.execute("SELECT to_regclass('meistari') AS t").fetchone()["t"]:
            return False
        for fails in ("shema.sql", "sakuma_dati.sql"):
            db.execute((MAPE / fails).read_text(encoding="utf-8"))
    return True


if __name__ == "__main__":
    if izveidot():
        print("Gatavs: tabulas un sākuma dati ir izveidoti.")
    else:
        print("Tabulas jau ir. Nekas netika mainīts.")
