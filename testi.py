"""Automātiskie testi. Palaišana: python testi.py

Testi strādā atsevišķā pagaidu shēmā un beigās to izdzēš,
tāpēc īstie pieraksti netiek mainīti.
"""
import asyncio
import os
import unittest
import uuid
from datetime import time, timedelta

import psycopg
from psycopg import sql

import dati
import izveidot_db
import mcp_serveris as riki
from app import app

SHEMA = "tests_" + uuid.uuid4().hex[:8]


def setUpModule():
    with dati.savienojums() as db:
        db.execute(sql.SQL("CREATE SCHEMA {}").format(sql.Identifier(SHEMA)))
    dati.SHEMA = SHEMA
    izveidot_db.izveidot()


def tearDownModule():
    dati.SHEMA = None
    with dati.savienojums() as db:
        db.execute(sql.SQL("DROP SCHEMA {} CASCADE").format(sql.Identifier(SHEMA)))


def diena_pec(dienas):
    """Datums pēc norādītā dienu skaita; ja tā ir svētdiena, tad pirmdiena."""
    d = dati.tagad().date() + timedelta(days=dienas)
    return d + timedelta(days=1) if d.weekday() == dati.SVETDIENA else d


class Testi(unittest.TestCase):
    def setUp(self):
        os.environ["FRIZIERU_PAROLE"] = "testa-parole"
        self.c = app.test_client()
        self.frizieris = app.test_client()
        self.frizieris.post("/frizieriem", data={"parole": "testa-parole"})
        self.anna = next(m for m in dati.meistari() if m["vards"] == "Anna")
        self.griesana = dati.pakalpojumi("sieviešu")[0]  # 60 min

    def pieteikt(self, **maina):
        forma = {"meistars": self.anna["id"], "pakalpojums": self.griesana["id"],
                 "datums": diena_pec(30).isoformat(), "laiks": "10:00", "klients": "Tests"}
        forma.update(maina)
        return self.c.post("/pieteikties", data=forma)

    def noraidits(self, teksts, **maina):
        atb = self.pieteikt(**maina)
        self.assertEqual(atb.status_code, 400)
        self.assertIn(teksts, atb.get_data(as_text=True))

    def test_sakuma_dati(self):
        # Pārējie testi pierakstus veido tikai pēc 30 dienām, tāpēc tos te neskaita.
        robeza = dati.tagad().date() + timedelta(days=20)
        sakuma = [p for p in dati.pierakstu_saraksts() if p["sakums"].date() < robeza]
        self.assertEqual(len(sakuma), 18)
        self.assertFalse(izveidot_db.izveidot(), "otrreiz datus nedrīkst veidot")

    def test_lapas_atveras(self):
        for adrese in ("/", "/pakalpojumi", "/pieteikties", "/pieraksts/1"):
            self.assertEqual(self.c.get(adrese).status_code, 200, adrese)

    def test_nav_atrasts(self):
        self.assertEqual(self.c.get("/pieraksts/999999999999").status_code, 404)
        self.assertEqual(self.c.get("/nav-tadas").status_code, 404)

    def test_meklesana(self):
        lapa = self.frizieris.get("/?meklet=ILZE").get_data(as_text=True)
        self.assertIn("Ilze", lapa)
        self.assertNotIn("Laura", lapa)
        self.assertIn("Nav atrasts", self.c.get("/?meklet=xyz").get_data(as_text=True))
        self.assertEqual(self.c.get("/?datums=blabla").status_code, 400)

    def test_derigs_pieraksts_un_dubulta_rezervacija(self):
        d = diena_pec(31).isoformat()
        atb = self.pieteikt(datums=d)
        self.assertEqual(atb.status_code, 302)
        self.assertIn("saglabāts", self.c.get(atb.location).get_data(as_text=True))
        self.noraidits("nav brīvs", datums=d)                  # tas pats laiks
        self.noraidits("nav brīvs", datums=d, laiks="10:30")   # daļēji pārklājas
        self.assertEqual(self.pieteikt(datums=d, laiks="11:00").status_code, 302)  # tūlīt pēc

    def test_datubaze_pati_aptur_dubultu_rezervaciju(self):
        pirmais = dati.pierakstu_saraksts()[0]
        with self.assertRaises(psycopg.errors.ExclusionViolation), dati.savienojums() as db:
            db.execute(
                "INSERT INTO pieraksti (meistara_id, pakalpojuma_id, klients, sakums, beigas, cena_centi) "
                "SELECT meistara_id, pakalpojuma_id, 'Otrs', sakums, beigas, cena_centi "
                "FROM pieraksti WHERE id = %s", (pirmais["id"],))

    def test_nederiga_ievade(self):
        self.noraidits("jau ir pagājis", datums="2020-01-06")
        self.noraidits("dienas uz priekšu", datums=diena_pec(90).isoformat())
        self.noraidits("pareizu datumu", datums="2026-99-99")
        self.noraidits("no 2 līdz 40", klients="   ")
        self.noraidits("no 2 līdz 40", klients="A" * 41)
        self.noraidits("jābūt burtiem", klients="12345")
        self.noraidits("nav brīvs", laiks="03:00")
        self.noraidits("nav brīvs", laiks="10:07")
        self.noraidits("pieraksta laiku", laiks="")
        self.noraidits("Izvēlies meistaru", meistars="999")

    def test_meistars_dara_tikai_savus_pakalpojumus(self):
        viriesu = dati.pakalpojumi("vīriešu")[0]
        self.noraidits("Anna neveic pakalpojumu", pakalpojums=viriesu["id"])
        martins = next(m for m in dati.meistari() if m["vards"] == "Mārtiņš")
        atb = self.pieteikt(pakalpojums=viriesu["id"], meistars=martins["id"])
        self.assertEqual(atb.status_code, 302)

    def test_sakuma_pieraksti_atbilst_prasmem(self):
        pari = {(m, p["nosaukums"]) for p in dati.pakalpojumi() for m in p["meistari"]}
        for p in dati.pierakstu_saraksts():
            self.assertIn((p["meistars"], p["pakalpojums"]), pari)

    def test_svetdiena(self):
        d = dati.tagad().date() + timedelta(days=7)
        while d.weekday() != dati.SVETDIENA:
            d += timedelta(days=1)
        self.noraidits("slēgta", datums=d.isoformat())

    def test_atcelsana_atbrivo_laiku(self):
        d = diena_pec(33)
        adrese = self.pieteikt(datums=d.isoformat()).location.split("?")[0]
        self.assertNotIn(time(10), dati.brivie_laiki(self.anna, d, 60))
        self.assertEqual(self.c.post(adrese + "/atcelt").status_code, 403)
        self.assertNotIn(time(10), dati.brivie_laiki(self.anna, d, 60))
        self.assertEqual(self.frizieris.post(adrese + "/atcelt").status_code, 302)
        self.assertIn(time(10), dati.brivie_laiki(self.anna, d, 60))
        self.assertEqual(self.frizieris.post(adrese + "/atcelt").status_code, 400)

    def test_brivie_laiki_darba_laika(self):
        laiki = dati.brivie_laiki(self.anna, diena_pec(40), 60)
        self.assertEqual((laiki[0], laiki[-1]), (time(9), time(16)))

    def test_noslodze(self):
        d = diena_pec(36)
        self.pieteikt(datums=d.isoformat())
        pirmais = dati.dienas_noslodze(d)[0]
        self.assertEqual((pirmais["meistars"], pirmais["pieraksti"], pirmais["aiznemts_min"]), ("Anna", 1, 60))

    def test_vards_nav_html(self):
        atb = self.pieteikt(datums=diena_pec(38).isoformat(), klients="<b>Anna</b>")
        self.assertIn("&lt;b&gt;", self.frizieris.get(atb.location).get_data(as_text=True))

    # ---------- Klientu vārdi un parole ----------

    def test_klientu_vardus_redz_tikai_frizieris(self):
        atb = self.pieteikt(datums=diena_pec(48).isoformat(), klients="Slepenais")
        for adrese in ("/", atb.location):
            self.assertNotIn("Slepenais", self.c.get(adrese).get_data(as_text=True))
            self.assertIn("Slepenais", self.frizieris.get(adrese).get_data(as_text=True))
        # Arī meklēšana neatklāj, ka tāds klients ir.
        self.assertIn("Nav atrasts", self.c.get("/?meklet=Slepenais").get_data(as_text=True))

    def test_atceltos_saraksta_redz_tikai_frizieris(self):
        d = diena_pec(50).isoformat()
        adrese = self.pieteikt(datums=d).location.split("?")[0]
        self.assertIn(adrese, self.c.get(f"/?datums={d}").get_data(as_text=True))
        self.frizieris.post(adrese + "/atcelt")
        self.assertNotIn(adrese, self.c.get(f"/?datums={d}").get_data(as_text=True))
        self.assertIn(adrese, self.frizieris.get(f"/?datums={d}").get_data(as_text=True))

    def test_pieslegsanas(self):
        atb = self.c.post("/frizieriem", data={"parole": "nepareiza"})
        self.assertEqual(atb.status_code, 401)
        self.assertNotIn("Ilze", self.c.get("/").get_data(as_text=True))
        self.assertIn("Ilze", self.frizieris.get("/").get_data(as_text=True))
        self.frizieris.post("/iziet")
        self.assertNotIn("Ilze", self.frizieris.get("/").get_data(as_text=True))

    def test_bez_iestatitas_paroles_pieslegties_nevar(self):
        os.environ["FRIZIERU_PAROLE"] = ""
        self.assertEqual(self.c.post("/frizieriem", data={"parole": ""}).status_code, 503)
        self.assertNotIn("Ilze", self.c.get("/").get_data(as_text=True))

    # ---------- MCP rīki ----------

    def test_mcp_riki_tikai_lasa(self):
        saraksts = asyncio.run(riki.mcp.list_tools())
        self.assertEqual({r.name for r in saraksts},
                         {"brivie_laiki", "meklet_pakalpojumus", "dienas_noslodze"})
        for r in saraksts:
            self.assertIn("Lieto, kad", r.description)
            self.assertTrue(r.annotations.model_dump(by_alias=True)["readOnlyHint"])

    def test_mcp_brivie_laiki_sakrit_ar_lapu(self):
        d = diena_pec(42)
        self.pieteikt(datums=d.isoformat())
        atb = riki.brivie_laiki(d.isoformat(), "anna", "sieviešu")
        laiki = atb["meistari"][0]["brivie_laiki"]
        self.assertNotIn("10:00", laiki)
        lapa = self.c.get(f"/pieteikties?meistars={self.anna['id']}&pakalpojums={self.griesana['id']}"
                          f"&datums={d}").get_data(as_text=True)
        self.assertEqual(lapa.count('type="radio"'), len(laiki))
        for t in laiki:
            self.assertIn(f'value="{t}"', lapa)

    def test_mcp_nav_atrasts(self):
        d = diena_pec(43).isoformat()
        for atb in (riki.meklet_pakalpojumus("manikīrs"), riki.brivie_laiki(d, "Zigmunds"),
                    riki.brivie_laiki(d, "Anna", "krāsošana"), riki.brivie_laiki("rīt"),
                    riki.dienas_noslodze("2020-01-06")):
            self.assertFalse(atb["atrasts"])
            self.assertTrue(atb["zinojums"])

    def test_mcp_noslodze_un_cena(self):
        d = diena_pec(45).isoformat()
        self.pieteikt(datums=d)
        atb = riki.dienas_noslodze(d)
        self.assertEqual((atb["pieraksti_kopa"], atb["noslogotakie"]), (1, ["Anna"]))
        self.assertNotIn("Tests", str(atb))  # klientu vārdus neatdod
        self.assertEqual(riki.meklet_pakalpojumus("sieviešu")["pakalpojumi"][0]["cena"], "35,00 €")


if __name__ == "__main__":
    unittest.main(verbosity=2)
