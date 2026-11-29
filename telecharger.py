import json
import requests
from pathlib import Path

API = "https://www.georisques.gouv.fr/api/v1/installations_classees"
DOSSIER_PDF = Path("data/pdf")
DOSSIER_PDF.mkdir(parents=True, exist_ok=True)

CVE = "0007003941"
VERSALIS = "0007000794"

DOCUMENTS = [
    (CVE, "inspection", "2026-05-25", "cve_inspection_2026.pdf"),
    (CVE, "document", "2026-10-22", "cve_arrete_2026.pdf"),
    (CVE, "document", "2017-08-21", "cve_arrete_2017.pdf"),
    (VERSALIS, "inspection", "2026-07-28", "versalis_inspection_2026.pdf"),
    (VERSALIS, "document", "2013-06-06", "versalis_arrete_2013.pdf"),
    (VERSALIS, "document", "2019-05-28", "versalis_arrete_2019.pdf"),
    (VERSALIS, "document", "2022-12-08", "versalis_arrete_2022.pdf"),
]

reponse = requests.get(API, params={"code_insee": "59183", "page_size": 200}, timeout=60)
reponse.raise_for_status()
sites = reponse.json()["data"]


def trouver_site(code_aiot):
    return next(s for s in sites if s["codeAIOT"] == code_aiot)


def trouver_url(site, type_doc, date):
    if type_doc == "inspection":
        for i in site["inspections"]:
            if i["dateInspection"] == date:
                return i["fichierInspection"]["urlFichier"]
    else:
        for d in site["documentsHorsInspection"]:
            if d["dateFichier"] == date:
                return d["urlFichier"]
    raise ValueError(f"Document introuvable : {site['raisonSociale']} {date}")


for code_aiot, type_doc, date, fichier in DOCUMENTS:
    sortie = DOSSIER_PDF / fichier
    if sortie.exists():
        print(f"{fichier} : déjà présent")
        continue
    url = trouver_url(trouver_site(code_aiot), type_doc, date)
    sortie.write_bytes(requests.get(url, timeout=120).content)
    print(f"{fichier} : téléchargé")

for code_aiot, fichier in [(CVE, "reference_cve.json"), (VERSALIS, "reference_versalis.json")]:
    site = trouver_site(code_aiot)
    Path("data", fichier).write_text(json.dumps(site["rubriques"], ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"{fichier} : écrit ({len(site['rubriques'])} rubriques, {site['raisonSociale']})")