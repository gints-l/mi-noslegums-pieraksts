# Uzvedņu žurnāls

MI aģents: Claude Code. Par pamatu ņemta iepriekšējās nodarbības projekta (kafejnīca „Pupiņa”)
uzbūve: Flask, datu pārbaude serverī un testu pieeja.

## 1. posms. Pieteikums (17.12.2026.)

**Uzvedne:** „apgūstu kursu MI programmatūras izstrādē. esmu izvēlējies tēmu "Pieraksts pie meistara" [..]
pievienoju failus no citas nodarbības, varbūt noder struktūras uzbūvei. pievienoju arī Nosleguma darba prasibu dokumentu.”

**Rezultāts:** T1 melnraksts un darba plāns.

**Uzvedne:** „paliekam pie frieziera. ejam soli pa solim”

**Rezultāts:** nozare izvēlēta, pārbaudīti Neon un Render bezmaksas plānu noteikumi.

## 2. posms. Lapa un dati (17.12.2026.)

**Uzvedne:** „T1 nosūtīts un apstiprināts, varam turpināt”

**Rezultāts:** datubāze, lapa, ievades pārbaude un 12 testi.

**Uzvedne:** „Izmēģinaju lapu un šķiet nepareizi tas, ka varu izvēlēties vīriešu matu griešanu piemērem
pie Elīnas vai Annas, kas nodarbojas ar krāsošanu un sieviešu griezumiem.”

**Rezultāts:** izlabota 3. kļūda (skat. zemāk).

## 3. posms. Publicēšana (17.12.2026.)

Lapa publicēta Render, dati glabājas Neon. Pēc servera pārstartēšanas pieraksts saglabājās.

**Uzvedne:** „pievienoju screenshotun no telefona. var redzēt, ka lauks "datums" bīdās virsū laukam "meistars"”

**Rezultāts:** izlabota 4. kļūda (skat. zemāk).

## 4. posms. MCP serveris (17.12.2026.)

Aģents izveidoja trīs rīkus pēc T1 tabulas. Savienotāju Claude pievienoju un piecus jautājumus uzdevu pats.

**Uzvedne:** „MCP strādā. pārbaudi docs\\ekranuznemumi, vai visas piecas atbildes sakrita ar lapu”

**Rezultāts:** visas piecas atbildes sakrīt. Pēc jauna pieraksta lapā Claude vairs nerādīja laikus 9:00 un 9:30.

## 5. posms. Apraksti (17.12.2026.)

**Uzvedne:** „turpinām”

**Rezultāts:** tehniskais apraksts un lietotāja pamācība mapē `docs`.

**Uzvedne:** „ja lapa ir publiska un taja var redzet klientu vārdus, manuprāt tas nav pareizi. klientu vārdus
vajadzētu redzet tikai pašiem frizieriem, ielogojoties ar paroli. pierakstu lapā klientu vārdiem nevajag būt.”

**Rezultāts:** izlabota 5. kļūda (skat. zemāk).

**Uzvedne:** „prasītos vēl pielabot, lai pieraksti skatā klientiem nerāda atceltos pierakstus,
bet lai tos rāda frizieru skatā.”

**Rezultāts:** atceltos pierakstus sarakstā redz tikai frizieri; pievienots tests.

## 6. posms. Noslēgums (17.12.2026.)

**Uzvedne:** „pie pieteikšanās klients norāda epastu. uz epastu tiek nosūtīta info ar pieteikšanos un arī
pieraksta atcelšanas links. + dienu pirms pieraksta klientam tiek nosūtīta atgādinājuma ziņa epastā”

**Rezultāts:** aģents izvērtēja sarežģītību. Nolēmu šajā darbā to neiekļaut un aprakstīt kā nākamo attīstības soli.

**Uzvedne:** „jā” (aģenta piedāvātajam 10 slaidu plānam PowerPoint formātā)

**Rezultāts:** prezentācija `docs/PREZENTACIJA.pptx`. Nolēmu to publicēt bez runātāja piezīmēm.

**Uzvedne:** „vēl pamanīju telefonā, ka ilgums (piemēram 30min) ir ļoti tuvu cenai (piemēram 15Eur). šo vajadžetu novērst”

**Rezultāts:** izlabota 6. kļūda (skat. zemāk).

## MI kļūdas

| Nr. | Kas bija nepareizi | Kā pamanīja | Kā izlaboja |
|---|---|---|---|
| 1 | Tests gaidīja tieši 18 pierakstus, bet pārējie testi pa to laiku pievienoja savus (22) | Aģents palaida testus, un viens neizdevās | Tests tagad skaita tikai sākuma datu dienas |
| 2 | Sarakstā bija nepareiza latviešu valoda: „Laura pie meistara Anna” | Aģents apskatīja lapas ekrānattēlu | Teksts mainīts uz „Klients: Laura, meistars: Anna” |
| 3 | Vīriešu matu griešanu varēja pieteikt pie Annas vai Elīnas, kas to nedara | Pats izmēģināju lapu un izveidoju šādu pierakstu | Jauna tabula `meistaru_pakalpojumi`, pārbaude serverī, meistaru atlase formā un divi testi |
| 4 | iPhone Safari datuma lauks bīdījās virsū laukam „Meistars” | Pats atvēru publicēto lapu telefonā (aģents bija pārbaudījis tikai ar Edge) | CSS: atļauts mazāks lauka platums, telefonā datums ir savā rindā |
| 5 | Publiskajā lapā jebkurš redzēja klientu vārdus un varēja atcelt svešu pierakstu | Pats, pārdomājot datu drošību | Frizieru parole: vārdus un atcelšanu serveris atļauj tikai pēc pieslēgšanās; trīs jauni testi |
| 6 | Telefonā pakalpojuma ilgums un cena saplūda: „30 min15,00 €” | Pats atvēru pakalpojumu lapu telefonā | CSS: atstarpe starp kolonnām, ļoti šaurā ekrānā mazāki burti |
