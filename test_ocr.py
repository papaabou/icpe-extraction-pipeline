import os
import time
import pymupdf
import pytesseract
from PIL import Image
from pathlib import Path

pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

os.environ["TESSDATA_PREFIX"] = str(Path("tessdata").resolve())

doc = pymupdf.open("data/pdf/cve_arrete_2026.pdf")

for num in range(3):
    page = doc[num]
    debut = time.time()

    pix = page.get_pixmap(dpi=300)
    image = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
    texte = pytesseract.image_to_string(image, lang="fra")

    duree = time.time() - debut
    print(f"=== Page {num + 1} : {len(texte)} caractères en {duree:.1f} s ===")
    print(texte[:400])
    print()