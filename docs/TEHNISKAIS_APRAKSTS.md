# Tehniskais apraksts

Lietotne „Pieraksts pie meistara” glabā frizētavas pierakstus. Cilvēks tos redz lapā,
bet Claude tos nolasa caur MCP serveri. Abi izmanto vienu datubāzi un vienas un tās pašas funkcijas.

| Kas | Kur |
|---|---|
| Lapa | https://frizetava-pieraksti.onrender.com |
| MCP serveris | https://frizetava-pieraksti.onrender.com/mcp |
| Kods | https://github.com/gints-l/mi-noslegums-pieraksts |

## Uzbūve

```mermaid
flowchart LR
    K[Klients pārlūkā] -->|https| S
    C[Claude] -->|https, /mcp| S
    subgraph Render
        S[serveris.py] --> A[app.py<br>lapa]
        S --> M[mcp_serveris.py<br>trīs rīki]
        A --> D[dati.py<br>noteikumi un SQL]
        M --> D
    end
    D -->|DATABASE_URL| N[(Neon<br>PostgreSQL)]
```

| Daļa | Tehnoloģija | Ko dara |
|---|---|---|
| `serveris.py` | Uvicorn | Adresi `/mcp` nodod MCP serverim, pārējās – lapai |
| `app.py`, `templates/`, `static/` | Flask, HTML, CSS | Parāda lapas un pieņem formas |
| `mcp_serveris.py` | MCP Python SDK 2 | Trīs rīki, kas datus tikai lasa |
| `dati.py` | Psycopg 3 | Visi SQL vaicājumi, brīvo laiku aprēķins un ievades pārbaude |
| `formats.py` | Python | Cenu un datumu pieraksts latviski |
| Datubāze | PostgreSQL (Neon) | Glabā datus un neļauj rezervēt laiku divreiz |

## Datubāze

```mermaid
erDiagram
    meistari ||--o{ pieraksti : "pieņem"
    pakalpojumi ||--o{ pieraksti : "tiek pieteikts"
    meistari ||--o{ meistaru_pakalpojumi : "prot"
    pakalpojumi ||--o{ meistaru_pakalpojumi : "to veic"
```

| Tabula | Kolonnas |
|---|---|
| `meistari` | `id`, `vards`, `specializacija`, `darba_sakums`, `darba_beigas` |
| `pakalpojumi` | `id`, `nosaukums`, `ilgums_min`, `cena_centi` |
| `meistaru_pakalpojumi` | `meistara_id`, `pakalpojuma_id` |
| `pieraksti` | `id`, `meistara_id`, `pakalpojuma_id`, `klients`, `sakums`, `beigas`, `cena_centi`, `statuss` |

Sākuma datos ir 4 meistari, 7 pakalpojumi un 18 pieraksti. Visi dati ir izdomāti.

**Kā tabulas ir saistītas.** Katrs pieraksts norāda uz vienu meistaru un vienu pakalpojumu.
Viens meistars veic vairākus pakalpojumus, un vienu pakalpojumu var veikt vairāki meistari,
tāpēc šo saistību glabā atsevišķa tabula `meistaru_pakalpojumi`.

**Dzēšana.** Meistaru vai pakalpojumu, uz kuru norāda kāds pieraksts, datubāze neļauj izdzēst (`REFERENCES`).
Pierakstus nedzēš: atceļot mainās statuss uz `atcelts`, un laiks atkal ir brīvs.

**Nauda un laiks.** Cenas glabā centos, lai nebūtu noapaļošanas kļūdu. Pieraksts saglabā cenu pieteikšanās brīdī,
tāpēc vēlāka cenas maiņa to neietekmē. Laiki ir Latvijas laiks.

### Aizsardzība pret dubultu rezervāciju

1. `dati.py` pirms saglabāšanas pārbauda, vai laiks ir brīvs, un parāda saprotamu paziņojumu.
2. Datubāzes ierobežojums `nav_dubultas_rezervacijas` neļauj vienam meistaram saglabāt divus aktīvus pierakstus,
   kuru laiki pārklājas.

Otrais solis vajadzīgs gadījumam, kad divi klienti nospiež pogu vienlaikus un abi pirmo pārbaudi jau ir izgājuši.

## Ievades pārbaude

Serveris noraida ievadi ar kodu 400 un paskaidrojumu, ja:

- datums nav pareizs, ir pagājis vai ir vairāk nekā 60 dienas uz priekšu;
- izvēlēta svētdiena;
- laiks ir aizņemts, pagājis, ārpus darba laika vai nesākas pilnā stundā vai pusstundā;
- meistars neveic izvēlēto pakalpojumu;
- vārds ir īsāks par 2 vai garāks par 40 rakstzīmēm vai tajā nav burtu;
- izvēlēts neesošs meistars vai pakalpojums.

## MCP rīki

| Rīks | Ievade | Ko atgriež |
|---|---|---|
| `brivie_laiki` | `datums`, pēc izvēles `meistars` un `pakalpojums` | Brīvie sākuma laiki katram meistaram |
| `meklet_pakalpojumus` | pēc izvēles `teksts` | Nosaukums, cena, ilgums un meistari |
| `dienas_noslodze` | `datums` | Aktīvo pierakstu skaits un aizņemtās minūtes katram meistaram |

- Claude izvēlas rīku pēc nosaukuma un apraksta. Aprakstā ir teikts, kad rīku lietot un kad ne.
- Ja nekas nav atrasts, rīks atgriež `"atrasts": false` un paskaidrojumu laukā `zinojums`.
- Katrā atbildē ir šodienas datums pēc Latvijas laika.
- Klientu vārdus rīki neatgriež.

### Kas notiek, kad Claude saņem jautājumu

1. Claude pēc rīku aprakstiem izvēlas vajadzīgo rīku, piemēram, `brivie_laiki`.
2. Claude nosūta uz `/mcp` rīka nosaukumu un vērtības: datumu, meistaru un pakalpojumu.
3. Rīks izsauc funkciju no `dati.py`, un tā nolasa datus no Neon.
4. Rīks atdod datus JSON formātā.
5. Claude no tiem izveido atbildi.

## Palaišana

Savā datorā: skat. [README.md](../README.md). Vajadzīgs Python un `.env` fails ar datubāzes adresi.

Tabulas izveido `izveidot_db.py`. To var palaist atkārtoti: tas pievieno tikai trūkstošās tabulas
un esošos datus nemaina.

## Izvietošana

1. Kods atrodas GitHub zarā `main`. Pēc katra `git push` Render publicē jauno versiju.
2. Render izpilda `pip install -r requirements.txt` un palaiž `python serveris.py`.
3. Datubāzes adrese ir Render vides mainīgajā `DATABASE_URL`, frizieru parole – mainīgajā `FRIZIERU_PAROLE`.
4. Render un Neon darbojas Frankfurtē, lai vaicājumi būtu ātri.

## Drošība

- Klientu vārdus redz un pierakstus atceļ tikai frizieris, kas pieslēdzies ar paroli.
  Pārējiem serveris vārdus nemaz nenosūta, un meklēšana pēc vārda nedarbojas.
- Atceltos pierakstus sarakstā redz tikai frizieris.
- Pēc pieslēgšanās pārlūks saņem parakstītu sīkdatni. Atslēga katrā palaišanas reizē ir jauna,
  tāpēc pēc servera pārstartēšanas jāpieslēdzas vēlreiz.
- Datubāzes adrese un frizieru parole ir tikai failā `.env` un Render iestatījumos. Failu `.env` Git neņem vērā (`.gitignore`).
- Lietotāja ievadi SQL vaicājumos nodod kā parametrus, nevis pievieno vaicājuma tekstam.
- Lapā ievadīto tekstu rāda kā tekstu, nevis izpilda kā HTML.
- MCP rīki datus tikai lasa, tāpēc Claude tos nevar mainīt vai izdzēst.

## Testi

`testi.py` satur 22 testus: lapas, ievades pārbaudi, dubultu rezervāciju, atcelšanu, klientu vārdu aizsardzību un MCP rīkus.
Testi strādā pagaidu shēmā un īstos datus nemaina.

MCP servera pārbaudes attēli ir mapē [ekranuznemumi](ekranuznemumi).

## Ierobežojumi

- Visiem frizieriem ir viena kopīga parole, tāpēc nevar redzēt, kurš no viņiem pierakstu atcēla.
- Nepareizu paroles mēģinājumu skaits nav ierobežots, tāpēc parolei jābūt garai un nejaušai.
- Pieteikties var jebkurš bez konta, un klients pats savu pierakstu atcelt nevar.
- Bezmaksas serveris aizmieg pēc 15 minūtēm bez apmeklējumiem un mostas apmēram minūti.
- Visiem meistariem brīva ir tikai svētdiena. Svētku dienas, atvaļinājumi un pārtraukumi nav paredzēti.
- Meistarus, pakalpojumus un cenas lapā mainīt nevar, tikai datubāzē.
- Pierakstu nevar pārcelt: tas jāatceļ un jāizveido jauns.
- Atgādinājumus klientiem lietotne nesūta.
