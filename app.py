"""Frizētavas pierakstu lapa. Saņem pieprasījumu, paņem datus no dati.py un parāda lapu."""
import hmac
import os
import secrets
from datetime import timedelta

import psycopg
from flask import Flask, redirect, render_template, request, session, url_for

import dati
import formats

app = Flask(__name__)
# Ar šo atslēgu paraksta sīkdatni, lai pieslēgšanos nevarētu viltot.
# Tā katru reizi ir jauna, tāpēc pēc servera pārstartēšanas jāpieslēdzas vēlreiz.
app.secret_key = secrets.token_bytes(32)
app.config.update(
    SESSION_COOKIE_SAMESITE="Lax",             # cita lapa nevar atcelt pierakstu friziera vietā
    SESSION_COOKIE_SECURE="RENDER" in os.environ,  # internetā sīkdatni sūta tikai pa https
)

# Lapās lieto šādi: {{ p.cena_centi|eur }}
app.add_template_filter(formats.eur, "eur")
app.add_template_filter(formats.diena_vardiem, "diena")
app.add_template_filter(formats.laiks, "laiks")


# ---------- Frizieru pieslēgšanās ----------

def ir_frizieris():
    return session.get("frizieris") is True


@app.context_processor
def lapam_kopigais():
    return {"frizieris": ir_frizieris()}


@app.after_request
def neglabat_vardus(atbilde):
    """Pārlūks nedrīkst glabāt lapas, kurās redzami klientu vārdi."""
    if ir_frizieris():
        atbilde.headers["Cache-Control"] = "no-store"
    return atbilde


@app.get("/frizieriem")
def pieslegties():
    return render_template("pieslegties.html")


@app.post("/frizieriem")
def parbaudit_paroli():
    pareiza = os.environ.get("FRIZIERU_PAROLE", "").strip()
    if not pareiza:
        return render_template("pieslegties.html", kluda="Pieslēgšanās nav iestatīta."), 503
    ievadita = request.form.get("parole", "").strip()
    # compare_digest salīdzina vienmēr vienādi ilgi, tāpēc paroli nevar uzminēt pēc atbildes laika.
    if not hmac.compare_digest(ievadita.encode(), pareiza.encode()):
        return render_template("pieslegties.html", kluda="Parole nav pareiza."), 401
    session["frizieris"] = True
    return redirect(url_for("saraksts"))


@app.post("/iziet")
def iziet():
    session.clear()
    return redirect(url_for("saraksts"))


# ---------- Skati ----------

@app.get("/")
def saraksts():
    """Pierakstu saraksts ar atlasi pēc dienas, meistara un teksta."""
    meistari = dati.meistari()
    diena = meistars = kluda = None
    try:
        if request.args.get("datums"):
            diena = dati.parbaudit_datumu(request.args["datums"])
        if request.args.get("meistars"):
            meistars = dati.atrast_meistaru(request.args["meistars"])["id"]
    except dati.DatuKluda as e:
        kluda = str(e)
    meklet = request.args.get("meklet", "").replace("\x00", "")
    return render_template(
        "saraksts.html",
        meistari=meistari, kluda=kluda, diena=diena, meistars=meistars, meklet=meklet,
        pieraksti=[] if kluda else dati.pierakstu_saraksts(diena, meistars, meklet, ir_frizieris()),
        noslodze=dati.dienas_noslodze(diena) if diena else None,
    ), 400 if kluda else 200


@app.get("/pakalpojumi")
def pakalpojumi():
    return render_template("pakalpojumi.html", pakalpojumi=dati.pakalpojumi(), meistari=dati.meistari())


@app.get("/pieraksts/<int:pieraksta_id>")
def viens_pieraksts(pieraksta_id):
    return radit_pierakstu(pieraksta_id)


def radit_pierakstu(pieraksta_id, kluda=None):
    p = dati.pieraksts(pieraksta_id, ir_frizieris())
    if p is None:
        return render_template("kluda.html", teksts="Šāds pieraksts nav atrasts."), 404
    return render_template(
        "pieraksts.html", p=p, kluda=kluda, jauns="jauns" in request.args,
        var_atcelt=ir_frizieris() and p["statuss"] == "aktīvs" and p["sakums"] > dati.tagad(),
    ), 400 if kluda else 200


@app.post("/pieraksts/<int:pieraksta_id>/atcelt")
def atcelt(pieraksta_id):
    if not ir_frizieris():
        return render_template("kluda.html", teksts="Pierakstu var atcelt tikai frizieris."), 403
    try:
        dati.atcelt_pierakstu(pieraksta_id)
    except dati.DatuKluda as e:
        return radit_pierakstu(pieraksta_id, str(e))
    return redirect(url_for("viens_pieraksts", pieraksta_id=pieraksta_id))


@app.get("/pieteikties")
def pieteikties():
    """1. solis: izvēlas pakalpojumu, meistaru un datumu, tad redz brīvos laikus."""
    return radit_formu(request.args)


@app.post("/pieteikties")
def saglabat():
    """2. solis: saglabā izvēlēto laiku."""
    f = request.form
    try:
        jaunais = dati.izveidot_pierakstu(
            f.get("meistars"), f.get("pakalpojums"), f.get("datums"), f.get("laiks"), f.get("klients"))
    except dati.DatuKluda as e:
        return radit_formu(f, str(e))
    return redirect(url_for("viens_pieraksts", pieraksta_id=jaunais, jauns=1))


def radit_formu(ievade, kluda=None):
    """Parāda formu ar jau ievadīto. Brīvos laikus rāda, kad visas trīs izvēles ir derīgas."""
    laiki = diena = None
    if ievade.get("datums"):
        try:
            pakalpojums = dati.atrast_pakalpojumu(ievade.get("pakalpojums"))
            meistars = dati.atrast_meistaru(ievade.get("meistars"))
            dati.parbaudit_prasmi(meistars, pakalpojums)
            diena = dati.parbaudit_datumu(ievade["datums"])
            dati.parbaudit_pieraksta_dienu(diena)
            laiki = dati.brivie_laiki(meistars, diena, pakalpojums["ilgums_min"])
        except dati.DatuKluda as e:
            kluda = kluda or str(e)
    sodien = dati.tagad().date()
    return render_template(
        "forma.html", ievade=ievade, kluda=kluda, laiki=laiki, diena=diena,
        meistari=dati.meistari(), pakalpojumi=dati.pakalpojumi(),
        pirma_diena=sodien, pedeja_diena=sodien + timedelta(days=dati.MAX_DIENAS),
    ), 400 if kluda else 200


# ---------- Kļūdas ----------

@app.errorhandler(404)
def nav_atrasts(_):
    return render_template("kluda.html", teksts="Šāda lapa nav atrasta."), 404


@app.errorhandler(psycopg.OperationalError)
def nav_datubazes(e):
    app.logger.error("Datubāzes kļūda: %s", e)
    return render_template("kluda.html", teksts="Datubāze šobrīd neatbild. Pēc brīža mēģini vēlreiz."), 503


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
