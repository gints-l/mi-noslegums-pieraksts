// Meistaru sarakstā atstāj tikai tos, kuri veic izvēlēto pakalpojumu.
// Tā ir tikai ērtība: to pašu vēlreiz pārbauda serveris.
const pakalpojums = document.querySelector("select[name=pakalpojums]");
const meistars = document.querySelector("select[name=meistars]");

function atlasitMeistarus() {
  for (const izvele of meistars.options) {
    if (!izvele.value) continue;
    const prot = izvele.dataset.pakalpojumi.split(" ");
    const neder = pakalpojums.value !== "" && !prot.includes(pakalpojums.value);
    izvele.hidden = izvele.disabled = neder;
    if (neder && izvele.selected) meistars.value = "";
  }
}

pakalpojums.addEventListener("change", atlasitMeistarus);
atlasitMeistarus();
