# Pieraksts pie frizētavas meistara

Tīmekļa lietotne, kurā klients redz brīvos laikus un piesakās pie meistara.
Divi klienti nevar rezervēt vienu un to pašu laiku. Visi dati ir izdomāti.

Izmantots: Python, Flask un PostgreSQL (Neon).

- Lapa: https://frizetava-pieraksti.onrender.com
- [Tehniskais apraksts](docs/TEHNISKAIS_APRAKSTS.md)
- [Lietotāja pamācība](docs/LIETOTAJA_PAMACIBA.md)
- [Prezentācija](docs/PREZENTACIJA.pptx)

## Palaišana savā datorā (Windows PowerShell)

Vajadzīgs Python 3.11 vai jaunāks un PostgreSQL datubāze, piemēram, bezmaksas [Neon](https://neon.com).

1. Izveido vidi un uzstādi bibliotēkas:

   ```powershell
   python -m venv .venv
   .venv\Scripts\python.exe -m pip install -r requirements.txt
   ```

2. Nokopē `.env.example` ar nosaukumu `.env` un ieraksti tajā savu datubāzes adresi un frizieru paroli:

   ```powershell
   Copy-Item .env.example .env
   ```

3. Vienreiz izveido tabulas un sākuma datus:

   ```powershell
   .venv\Scripts\python.exe izveidot_db.py
   ```

4. Palaid lapu un atver http://127.0.0.1:5000:

   ```powershell
   .venv\Scripts\python.exe app.py
   ```

## Publicēšana (Render)

| Lauks | Vērtība |
|---|---|
| Language | Python 3 |
| Region | Frankfurt |
| Build Command | `pip install -r requirements.txt` |
| Start Command | `python serveris.py` |
| Environment Variable | `DATABASE_URL` = datubāzes adrese |
| Environment Variable | `FRIZIERU_PAROLE` = parole, ar kuru redz klientu vārdus |

Bezmaksas serveris aizmieg pēc 15 minūtēm bez apmeklējumiem un mostas apmēram minūti.
Dati glabājas Neon, tāpēc pēc pārstartēšanas tie nepazūd.

## MCP serveris

Adrese: https://frizetava-pieraksti.onrender.com/mcp (bez pieteikšanās, rīki datus tikai lasa).

| Rīks | Ko atgriež |
|---|---|
| `brivie_laiki` | Brīvie laiki dienā, arī pēc meistara un pakalpojuma |
| `meklet_pakalpojumus` | Pakalpojumi ar cenu, ilgumu un meistariem |
| `dienas_noslodze` | Pierakstu skaits un aizņemtais laiks katram meistaram |

Lai to palaistu savā datorā, lieto `python serveris.py`; adrese ir http://127.0.0.1:8000/mcp.

## Testi

```powershell
.venv\Scripts\python.exe testi.py
```

Testi izmanto atsevišķu pagaidu shēmu, tāpēc īstos pierakstus nemaina.

## Faili

| Fails | Ko dara |
|---|---|
| `app.py` | Lapas adreses: saņem pieprasījumu un parāda lapu |
| `mcp_serveris.py` | Trīs MCP rīki, ar kuriem Claude nolasa datus |
| `formats.py` | Cenu un datumu pieraksts latviski |
| `serveris.py` | Palaiž lapu un MCP serveri internetā |
| `dati.py` | SQL vaicājumi, brīvo laiku aprēķins un ievades pārbaude |
| `shema.sql` | Tabulas un aizsardzība pret dubultu rezervāciju |
| `sakuma_dati.sql` | Izdomāti sākuma dati |
| `meistaru_pakalpojumi.sql` | Kurš meistars kuru pakalpojumu veic |
| `izveidot_db.py` | Izveido trūkstošās tabulas un ieraksta sākuma datus |
| `templates/`, `static/` | Lapu HTML un izskats |
| `testi.py` | Automātiskie testi |
| `uzvednes.md` | Uzvedņu žurnāls |
