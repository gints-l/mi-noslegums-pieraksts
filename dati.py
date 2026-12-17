"""Darbs ar datiem: visi SQL vaicājumi un pieraksta noteikumi.

Šo failu izmanto lapa (app.py), un to pašu izmanto MCP serveris (mcp_serveris.py).
Tāpēc lapa un Claude vienmēr atbild pēc vieniem un tiem pašiem datiem.
"""
import os
from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo

import psycopg
from dotenv import load_dotenv
from psycopg import sql
from psycopg.rows import dict_row

load_dotenv()  # nolasa DATABASE_URL no faila .env, ja tāds ir

SOLIS_MIN = 30         # pieraksti sākas ik pēc 30 minūtēm
MAX_DIENAS = 60        # cik dienas uz priekšu var pierakstīties
SVETDIENA = 6          # date.weekday(): pirmdiena ir 0, svētdiena ir 6

SHEMA = None           # testi te ieraksta pagaidu shēmas nosaukumu


class DatuKluda(Exception):
    """Nederīga ievade. Tekstu rāda lietotājam."""


def savienojums():
    """Savienojums ar datubāzi. `with` beigās saglabā izmaiņas, bet kļūdas gadījumā atceļ."""
    adrese = os.environ.get("DATABASE_URL")
    if not adrese:
        raise RuntimeError("Nav DATABASE_URL. Nokopē .env.example kā .env un ieraksti datubāzes adresi.")
    db = psycopg.connect(adrese, row_factory=dict_row, prepare_threshold=None, connect_timeout=15)
    if SHEMA:
        db.execute(sql.SQL("SET LOCAL search_path TO {}").format(sql.Identifier(SHEMA)))
    return db


def tagad():
    """Pašreizējais laiks Latvijā (serveris internetā parasti strādā pēc UTC)."""
    return datetime.now(ZoneInfo("Europe/Riga")).replace(tzinfo=None)


# ---------- Ievades pārbaude ----------

def parbaudit_datumu(teksts):
    """Pārvērš tekstu GGGG-MM-DD datumā."""
    try:
        return date.fromisoformat((teksts or "").strip())
    except ValueError:
        raise DatuKluda("Izvēlies pareizu datumu.") from None


def parbaudit_pieraksta_dienu(diena):
    """Pierakstīties var no šodienas līdz MAX_DIENAS uz priekšu, izņemot svētdienas."""
    sodien = tagad().date()
    if diena < sodien:
        raise DatuKluda("Šis datums jau ir pagājis.")
    if diena > sodien + timedelta(days=MAX_DIENAS):
        raise DatuKluda(f"Pierakstīties var ne vairāk kā {MAX_DIENAS} dienas uz priekšu.")
    if diena.weekday() == SVETDIENA:
        raise DatuKluda("Svētdienās frizētava ir slēgta.")


def parbaudit_laiku(teksts):
    try:
        return datetime.strptime((teksts or "").strip(), "%H:%M").time()
    except ValueError:
        raise DatuKluda("Izvēlies pieraksta laiku.") from None


def parbaudit_klientu(teksts):
    klients = " ".join((teksts or "").split())
    if not 2 <= len(klients) <= 40:
        raise DatuKluda("Vārdam jābūt no 2 līdz 40 rakstzīmēm garam.")
    if not klients.isprintable() or not any(z.isalpha() for z in klients):
        raise DatuKluda("Vārdā jābūt burtiem.")
    return klients


def _atrast(saraksts, id_teksts, kluda):
    """Atrod sarakstā ierakstu, kura id sakrīt ar formā izvēlēto."""
    for ieraksts in saraksts:
        if str(ieraksts["id"]) == str(id_teksts or "").strip():
            return ieraksts
    raise DatuKluda(kluda)


def atrast_meistaru(id_teksts):
    return _atrast(meistari(), id_teksts, "Izvēlies meistaru no saraksta.")


def atrast_pakalpojumu(id_teksts):
    return _atrast(pakalpojumi(), id_teksts, "Izvēlies pakalpojumu no saraksta.")


def parbaudit_prasmi(meistars, pakalpojums):
    """Meistars drīkst veikt tikai savus pakalpojumus (tabula meistaru_pakalpojumi)."""
    if meistars["id"] not in pakalpojums["meistaru_id"]:
        raise DatuKluda(f"{meistars['vards']} neveic pakalpojumu „{pakalpojums['nosaukums']}”. "
                        f"To veic: {', '.join(pakalpojums['meistari'])}.")


# ---------- Datu lasīšana ----------

def meistari():
    with savienojums() as db:
        return db.execute(
            "SELECT m.*, ARRAY(SELECT pakalpojuma_id FROM meistaru_pakalpojumi "
            "                  WHERE meistara_id = m.id) AS pakalpojumu_id "
            "FROM meistari m ORDER BY m.vards"
        ).fetchall()


def pakalpojumi(meklet=""):
    """Visi pakalpojumi vai tie, kuru nosaukumā ir meklētais teksts, un kas tos veic."""
    with savienojums() as db:
        return db.execute(
            """
            SELECT p.*,
                   coalesce(array_agg(m.id ORDER BY m.vards) FILTER (WHERE m.id IS NOT NULL), '{}') AS meistaru_id,
                   coalesce(array_agg(m.vards ORDER BY m.vards) FILTER (WHERE m.id IS NOT NULL), '{}') AS meistari
            FROM pakalpojumi p
            LEFT JOIN meistaru_pakalpojumi mp ON mp.pakalpojuma_id = p.id
            LEFT JOIN meistari m ON m.id = mp.meistara_id
            WHERE strpos(lower(p.nosaukums), lower(%s)) > 0
            GROUP BY p.id
            ORDER BY p.nosaukums
            """, (meklet.strip(),)
        ).fetchall()


PIERAKSTA_SQL = """
    SELECT p.id, p.klients, p.sakums, p.beigas, p.cena_centi, p.statuss,
           m.vards AS meistars, pk.nosaukums AS pakalpojums
    FROM pieraksti p
    JOIN meistari m     ON m.id = p.meistara_id
    JOIN pakalpojumi pk ON pk.id = p.pakalpojuma_id
"""


def _bez_klienta(p):
    return {**p, "klients": None}


def pierakstu_saraksts(diena=None, meistara_id=None, meklet="", frizierim=False):
    """Pieraksti izvēlētajā dienā vai, ja diena nav dota, no šodienas uz priekšu.

    Klientu vārdus, meklēšanu pēc tiem un atceltos pierakstus dod tikai tad, ja frizierim=True.
    """
    no = diena or tagad().date()
    lidz = diena + timedelta(days=1) if diena else None
    with savienojums() as db:
        rindas = db.execute(
            PIERAKSTA_SQL + """
            WHERE p.sakums >= %(no)s
              AND (%(lidz)s::date IS NULL OR p.sakums < %(lidz)s::date)
              AND (%(meistars)s::int IS NULL OR p.meistara_id = %(meistars)s::int)
              AND (%(frizierim)s OR p.statuss = 'aktīvs')
              AND ((%(frizierim)s AND strpos(lower(p.klients), lower(%(meklet)s)) > 0)
                   OR strpos(lower(pk.nosaukums), lower(%(meklet)s)) > 0)
            ORDER BY p.sakums, m.vards
            """,
            {"no": no, "lidz": lidz, "meistars": meistara_id, "meklet": meklet.strip(),
             "frizierim": frizierim},
        ).fetchall()
    return rindas if frizierim else [_bez_klienta(p) for p in rindas]


def pieraksts(pieraksta_id, ar_klientu=False):
    """Viens pieraksts vai None, ja tāda nav. Klienta vārdu atdod tikai tad, ja ar_klientu=True."""
    with savienojums() as db:
        p = db.execute(PIERAKSTA_SQL + " WHERE p.id = %s", (pieraksta_id,)).fetchone()
    return p if p is None or ar_klientu else _bez_klienta(p)


def dienas_noslodze(diena):
    """Aktīvo pierakstu skaits un aizņemtās minūtes katram meistaram, noslogotākais pirmais."""
    with savienojums() as db:
        return db.execute(
            """
            SELECT m.vards AS meistars, count(p.id) AS pieraksti,
                   coalesce(sum(extract(epoch FROM p.beigas - p.sakums) / 60), 0)::int AS aiznemts_min
            FROM meistari m
            LEFT JOIN pieraksti p ON p.meistara_id = m.id AND p.statuss = 'aktīvs'
                 AND p.sakums >= %(no)s AND p.sakums < %(lidz)s
            GROUP BY m.id, m.vards
            ORDER BY aiznemts_min DESC, m.vards
            """,
            {"no": diena, "lidz": diena + timedelta(days=1)},
        ).fetchall()


def brivie_laiki(meistars, diena, ilgums_min):
    """Laiki, kuros meistars var sākt tik garu darbu. Pagājušos laikus nerāda."""
    if diena.weekday() == SVETDIENA:
        return []
    with savienojums() as db:
        aiznemti = db.execute(
            "SELECT sakums, beigas FROM pieraksti "
            "WHERE meistara_id = %s AND statuss = 'aktīvs' AND sakums >= %s AND sakums < %s",
            (meistars["id"], diena, diena + timedelta(days=1)),
        ).fetchall()

    brivie = []
    ilgums = timedelta(minutes=ilgums_min)
    sakums = datetime.combine(diena, meistars["darba_sakums"])
    darba_beigas = datetime.combine(diena, meistars["darba_beigas"])
    while sakums + ilgums <= darba_beigas:
        # Divi laika posmi pārklājas, ja katrs sākas pirms otra beigām.
        parklajas = any(sakums < a["beigas"] and a["sakums"] < sakums + ilgums for a in aiznemti)
        if not parklajas and sakums > tagad():
            brivie.append(sakums.time())
        sakums += timedelta(minutes=SOLIS_MIN)
    return brivie


# ---------- Datu maiņa ----------

def izveidot_pierakstu(meistars_id, pakalpojums_id, datums, laiks, klients):
    """Pārbauda visu ievadi un tikai tad saglabā. Atgriež jaunā pieraksta numuru."""
    meistars = atrast_meistaru(meistars_id)
    pakalpojums = atrast_pakalpojumu(pakalpojums_id)
    parbaudit_prasmi(meistars, pakalpojums)
    diena = parbaudit_datumu(datums)
    parbaudit_pieraksta_dienu(diena)
    laiks = parbaudit_laiku(laiks)
    klients = parbaudit_klientu(klients)

    if laiks not in brivie_laiki(meistars, diena, pakalpojums["ilgums_min"]):
        raise DatuKluda("Šis laiks nav brīvs. Izvēlies citu laiku.")

    sakums = datetime.combine(diena, laiks)
    beigas = sakums + timedelta(minutes=pakalpojums["ilgums_min"])
    try:
        with savienojums() as db:
            return db.execute(
                "INSERT INTO pieraksti (meistara_id, pakalpojuma_id, klients, sakums, beigas, cena_centi) "
                "VALUES (%s, %s, %s, %s, %s, %s) RETURNING id",
                (meistars["id"], pakalpojums["id"], klients, sakums, beigas, pakalpojums["cena_centi"]),
            ).fetchone()["id"]
    except psycopg.errors.ExclusionViolation:
        # Kāds cits šo laiku aizņēma starp pārbaudi un saglabāšanu.
        raise DatuKluda("Šo laiku tikko aizņēma cits klients. Izvēlies citu laiku.") from None


def atcelt_pierakstu(pieraksta_id):
    """Atceļ nākotnes pierakstu. Ieraksts paliek datubāzē, bet laiks atkal ir brīvs."""
    with savienojums() as db:
        mainits = db.execute(
            "UPDATE pieraksti SET statuss = 'atcelts' "
            "WHERE id = %s AND statuss = 'aktīvs' AND sakums > %s RETURNING id",
            (pieraksta_id, tagad()),
        ).fetchone()
    if mainits is None:
        raise DatuKluda("Šo pierakstu vairs nevar atcelt.")
