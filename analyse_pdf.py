import pymupdf
from pathlib import Path

DOSSIER = Path("data/pdf")

for chemin in sorted(DOSSIER.glob("*.pdf")):
    doc = pymupdf.open(chemin)
    nb_pages = len(doc)
    total_caracteres = 0
    pages_avec_image = 0

    for page in doc:
        texte = page.get_text()
        total_caracteres += len(texte.strip())
        if page.get_images():
            pages_avec_image += 1

    moyenne = total_caracteres / nb_pages
    part_images = pages_avec_image / nb_pages

    if part_images < 0.5:
        type_pdf = "natif"
    elif moyenne > 200:
        type_pdf = "scan avec couche OCR"
    else:
        type_pdf = "scan sans texte"

    print(f"{chemin.name:32} | {nb_pages:3} pages | {moyenne:6.0f} car/page | {type_pdf}")