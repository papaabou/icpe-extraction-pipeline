import os
import time
import pymupdf
import pytesseract
from PIL import Image
from pathlib import Path

pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
os.environ["TESSDATA_PREFIX"] = str(Path("tessdata").resolve())

DOSSIER_PDF = Path("data/pdf")
DOSSIER_TEXTE = Path("data/texte")
DOSSIER_TEXTE.mkdir(exist_ok=True)

def ocr_pdf(chemin_pdf):
    sortie = DOSSIER_TEXTE / (chemin_pdf.stem + ".txt")
    if sortie.exists():
        print(f"{chemin_pdf.name} : déjà fait, je passe")
        return

    doc = pymupdf.open(chemin_pdf)
    debut = time.time()
    pages = []

    for num, page in enumerate(doc, start=1):
        pix = page.get_pixmap(dpi=300)
        image = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
        texte = pytesseract.image_to_string(image, lang="fra")
        pages.append(f"=== PAGE {num} ===\n{texte}")
        print(f"  page {num}/{len(doc)}")

    sortie.write_text("\n".join(pages), encoding="utf-8")
    print(f"{chemin_pdf.name} : {len(doc)} pages en {time.time() - debut:.0f} s")

ocr_pdf(DOSSIER_PDF / "cve_arrete_2026.pdf")