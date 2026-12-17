"""MCP serveris: trīs rīki, ar kuriem Claude nolasa pierakstu datus.

Rīki datus tikai lasa un izmanto tās pašas dati.py funkcijas, ko lapa.
Claude izvēlas rīku pēc tā nosaukuma un apraksta (teksts zem `def`).
Klientu vārdus rīki neatdod.
"""
import functools

import psycopg
from mcp.server.mcpserver import MCPServer
from mcp.types import ToolAnnotations

import dati
from formats import diena_vardiem, eur

mcp = MCPServer(
    name="Frizētavas pieraksti",
    instructions=(
        "Frizētavas „Šķēres” dati: brīvie laiki, pakalpojumi un meistaru noslodze. "
        "Atbildi tikai pēc rīku datiem. Ja atrasts ir false, pasaki, ka tas nav atrasts. "
        "Ar šiem rīkiem pierakstīties nevar, to dara lapā."
    ),
)

TIKAI_LASA = ToolAnnotations(readOnlyHint=True, destructiveHint=False, openWorldHint=False)


def nav_atrasts(teksts):
    return {"atrasts": False, "zinojums": teksts}


def drosi(riks):
    """Kļūdas vietā atdod saprotamu paziņojumu."""
    @functools.wraps(riks)
    def ietits(*args, **kwargs):
        try:
            atbilde = riks(*args, **kwargs)
        except dati.DatuKluda as e:
            atbilde = nav_atrasts(str(e))
        except psycopg.OperationalError:
            atbilde = nav_atrasts("Datubāze šobrīd neatbild. Pēc brīža mēģini vēlreiz.")
        return {"sodien": datums_atbildei(dati.tagad().date()), **atbilde}
    return ietits


def datums_atbildei(d):
    return f"{d.isoformat()} ({diena_vardiem(d)})"


@mcp.tool(title="Brīvie laiki", annotations=TIKAI_LASA)
@drosi
def brivie_laiki(datums: str, meistars: str = "", pakalpojums: str = "") -> dict:
    """Atrod brīvos pieraksta laikus vienā dienā.

    Lieto, kad jautā, kad var pierakstīties, kuri laiki ir brīvi vai vai meistars ir brīvs.
    Nelieto cenām (meklet_pakalpojumus) un pierakstu skaitam (dienas_noslodze).

    datums: GGGG-MM-DD.
    meistars: vārds nominatīvā, piemēram, Anna. Tukšs nozīmē visus meistarus.
    pakalpojums: nosaukums vai tā daļa. No tā ir atkarīgs vajadzīgais ilgums un meistari.
    Ja pakalpojums nav dots, meklē laikus 30 minūšu darbam.
    """
    diena = dati.parbaudit_datumu(datums)
    dati.parbaudit_pieraksta_dienu(diena)

    visi = dati.meistari()
    izveleti = [m for m in visi if not meistars.strip() or m["vards"].lower() == meistars.strip().lower()]
    if not izveleti:
        return nav_atrasts(f"Meistars „{meistars}” nav atrasts. Meistari: "
                           f"{', '.join(m['vards'] for m in visi)}.")

    ilgums, nosaukums = dati.SOLIS_MIN, None
    if pakalpojums.strip():
        atrastie = dati.pakalpojumi(pakalpojums)
        if not atrastie:
            return nav_atrasts(f"Pakalpojums „{pakalpojums}” nav atrasts.")
        if len(atrastie) > 1:
            return nav_atrasts("Atbilst vairāki pakalpojumi, precizē: "
                               f"{', '.join(p['nosaukums'] for p in atrastie)}.")
        viens = atrastie[0]
        if meistars.strip():
            dati.parbaudit_prasmi(izveleti[0], viens)
        izveleti = [m for m in izveleti if m["id"] in viens["meistaru_id"]]
        ilgums, nosaukums = viens["ilgums_min"], viens["nosaukums"]

    saraksts = [
        {"meistars": m["vards"],
         "brivie_laiki": [f"{t:%H:%M}" for t in dati.brivie_laiki(m, diena, ilgums)]}
        for m in izveleti
    ]
    atbilde = {"atrasts": any(s["brivie_laiki"] for s in saraksts), "datums": datums_atbildei(diena),
               "pakalpojums": nosaukums, "ilgums_min": ilgums, "meistari": saraksts}
    if not atbilde["atrasts"]:
        atbilde["zinojums"] = "Šajā dienā brīvu laiku nav."
    return atbilde


@mcp.tool(title="Pakalpojumi un cenas", annotations=TIKAI_LASA)
@drosi
def meklet_pakalpojumus(teksts: str = "") -> dict:
    """Atrod pakalpojumus ar cenu, ilgumu un meistariem, kas tos veic.

    Lieto, kad jautā, cik kaut kas maksā, cik ilgi ilgst, ko frizētava piedāvā
    vai kurš meistars veic pakalpojumu.

    teksts: nosaukuma daļa, piemēram, griešana vai bārda. Tukšs atdod visus pakalpojumus.
    """
    atrastie = dati.pakalpojumi(teksts)
    if not atrastie:
        visi = ", ".join(p["nosaukums"] for p in dati.pakalpojumi())
        return nav_atrasts(f"Pakalpojums „{teksts}” nav atrasts. Frizētava piedāvā: {visi}.")
    return {"atrasts": True, "pakalpojumi": [
        {"nosaukums": p["nosaukums"], "cena": eur(p["cena_centi"]),
         "ilgums_min": p["ilgums_min"], "meistari": p["meistari"]}
        for p in atrastie
    ]}


@mcp.tool(title="Dienas noslodze", annotations=TIKAI_LASA)
@drosi
def dienas_noslodze(datums: str) -> dict:
    """Saskaita aktīvos pierakstus vienā dienā, kopā un katram meistaram.

    Lieto, kad jautā, cik pierakstu ir kādā dienā vai kurš meistars ir visnoslogotākais.
    Nelieto, lai atrastu brīvu laiku (brivie_laiki). Atceltos pierakstus neskaita.
    Noslogotākais ir meistars ar visvairāk aizņemtajām minūtēm.

    datums: GGGG-MM-DD.
    """
    diena = dati.parbaudit_datumu(datums)
    rindas = dati.dienas_noslodze(diena)
    kopa = sum(r["pieraksti"] for r in rindas)
    if kopa == 0:
        return nav_atrasts(f"Dienā {datums_atbildei(diena)} nav neviena aktīva pieraksta.")
    visvairak = rindas[0]["aiznemts_min"]
    return {"atrasts": True, "datums": datums_atbildei(diena), "pieraksti_kopa": kopa,
            "noslogotakie": [r["meistars"] for r in rindas if r["aiznemts_min"] == visvairak],
            "meistari": rindas}
