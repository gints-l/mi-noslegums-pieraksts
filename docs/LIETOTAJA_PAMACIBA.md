# Lietotāja pamācība

Lapa: https://frizetava-pieraksti.onrender.com

Lapa strādā datorā un telefonā. Lai pieteiktos, konts nav vajadzīgs.
Ja lapu kādu laiku neviens nav lietojis, pirmā atvēršana var ilgt apmēram minūti.

> Klientu vārdus redz tikai frizieri. Tomēr šis ir mācību darbs, tāpēc raksti tikai izdomātus vārdus.

## Pieteikties pie meistara

1. Nospied **Pieteikties**.
2. Izvēlies pakalpojumu. Sarakstā blakus redzams ilgums un cena.
3. Izvēlies meistaru. Sarakstā ir tikai tie, kas šo pakalpojumu veic.
4. Izvēlies datumu un nospied **Rādīt brīvos laikus**.
5. Izvēlies laiku un ieraksti vārdu.
6. Nospied **Saglabāt pierakstu**.

Atvērsies tavs pieraksts ar paziņojumu „Pieraksts ir saglabāts.” Ievēro tā numuru.

Pieteikties var no šodienas līdz 60 dienām uz priekšu. Svētdienās frizētava ir slēgta.

## Atrast pierakstu

1. Nospied **Pieraksti**. Redzami visi pieraksti no šodienas uz priekšu.
2. Ja vajag, izvēlies datumu vai meistaru vai ieraksti pakalpojumu.
3. Nospied **Atlasīt**. Lai atkal redzētu visus, nospied **Notīrīt**.
4. Nospied uz pieraksta, lai redzētu visu informāciju.

Ja izvēlēts datums, virs saraksta redzams, cik noslogots tajā dienā ir katrs meistars.

Klientu vārdi un atceltie pieraksti sarakstā nav redzami.
Ja vēlies savu pierakstu atcelt, sazinies ar frizētavu.

## Frizieriem: klientu vārdi un atcelšana

1. Nospied **Frizieriem**, ieraksti paroli un nospied **Pieslēgties**.
2. Tagad redzami klientu vārdi un atceltie pieraksti. Pēc vārda var arī meklēt.
3. Lai pierakstu atceltu, atver to un nospied **Atcelt pierakstu**. Tas notiek uzreiz, bez papildu jautājuma.
4. Kad darbs pabeigts, nospied **Iziet**.

Laiks atkal ir brīvs citiem. Atceltu pierakstu atjaunot nevar, bet var pieteikties no jauna.
Ja pieraksta laiks jau ir sācies, to atcelt nevar.

## Uzzināt cenas un darba laiku

Nospied **Pakalpojumi**. Tur ir cenas, ilgums, meistari un viņu darba laiks.

## Jautāt Claude

### Pievienot savienotāju (vienreiz)

1. Atver [claude.ai](https://claude.ai) un ieej savā kontā.
2. Atver **Settings → Connectors → Add custom connector**.
3. Nosaukums: `Frizētava`.
4. Adrese: `https://frizetava-pieraksti.onrender.com/mcp`
5. Pieteikšanās laukus atstāj tukšus un saglabā.
6. Jaunā sarunā pārbaudi, vai savienotājs ir ieslēgts.

Bezmaksas kontā var pievienot vienu pielāgotu savienotāju.

### Ko var jautāt

- Kādi laiki 22.12.2026. ir brīvi pie Annas sieviešu matu griešanai?
- Cik maksā matu krāsošana, un kurš to dara?
- Cik pierakstu ir 21.12.2026., un kurš meistars ir visnoslogotākais?

Claude datus tikai nolasa. Klientu vārdus tas neredz. Pieteikties var tikai lapā.

## Ja kaut kas neizdodas

| Ko redzi | Ko darīt |
|---|---|
| Lapa ilgi neatveras | Pagaidi minūti: serveris mostas. Tad pārlādē lapu |
| „Šis laiks nav brīvs” vai „Šo laiku tikko aizņēma cits klients” | Izvēlies citu laiku no saraksta |
| „Šajā dienā brīvu laiku nav” | Izvēlies citu dienu vai meistaru |
| „Svētdienās frizētava ir slēgta” | Izvēlies citu dienu |
| „… neveic pakalpojumu …” | Izvēlies kādu no paziņojumā minētajiem meistariem |
| „Vārdam jābūt no 2 līdz 40 rakstzīmēm garam” | Ieraksti garāku vai īsāku vārdu |
| „Parole nav pareiza” | Pārbaudi paroli un mēģini vēlreiz |
| Frizierim pēkšņi vairs nav redzami klientu vārdi | Serveris ir pārstartējies. Pieslēdzies vēlreiz |
| „Datubāze šobrīd neatbild” | Pēc brīža mēģini vēlreiz |
| Claude nevar sasniegt savienotāju | Atver lapu pārlūkā, pagaidi, līdz tā ielādējas, un jautā vēlreiz |
| Claude atbild, neizmantojot frizētavas datus | Pārbaudi, vai savienotājs sarunā ir ieslēgts, un jautājumā piemini frizētavu |
