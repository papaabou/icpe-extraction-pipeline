import re
import json
from pathlib import Path

texte = Path("data/texte/cve_arrete_2026.txt").read_text(encoding="utf-8")
debut = texte.find("NATURE DES INSTALLATIONS")
fin = texte.find("Réglementation IED")
section = texte[debut:fin]

NOMBRE = r"\b\d+(?:[ \u00a0]\d{3})*(?:,\d+)?"
UNITE = r"t/h|t/j|t/an|kW|MW|m[²³°*?ê”23]|t\b"
motif = re.compile(rf"({NOMBRE})\s*({UNITE})")
MOTS_SEUIL = ("supérieur", "inférieur", "égal")


def normaliser(valeur, unite):
    if unite.startswith("m"):
        unite = "m"
    if unite == "kW":
        valeur, unite = valeur / 1000, "MW"
    return valeur, unite


trouves = []
for m in motif.finditer(section):
    avant = section[max(0, m.start() - 40):m.start()].lower()
    if any(mot in avant for mot in MOTS_SEUIL):
        continue
    valeur = float(m.group(1).replace(" ", "").replace("\u00a0", "").replace(",", "."))
    trouves.append(normaliser(valeur, m.group(2)))

reference = json.loads(Path("data/reference_cve.json").read_text(encoding="utf-8-sig"))

total, ok = 0, 0
for r in reference:
    if r["quantiteTotale"] is None:
        continue
    total += 1
    v, u = normaliser(float(r["quantiteTotale"]), r["unite"])
    present = any(abs(v - tv) < 0.01 and u == tu for tv, tu in trouves)
    ok += present
    print(f"{r['numeroRubrique']} | {v:>10} {u:4} | {'TROUVÉ' if present else 'MANQUANT'}")

print(f"\nRappel : {ok}/{total} = {ok / total:.0%}")