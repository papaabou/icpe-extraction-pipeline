import json
import re
from pathlib import Path
from mcp.server.fastmcp import FastMCP

DOSSIER = Path(__file__).parent / "data"
SITES = {"cve": "reference_cve.json", "versalis": "reference_versalis.json"}

mcp = FastMCP("icpe-dunkerque")


def charger_pages():
    texte = (DOSSIER / "texte" / "cve_arrete_2026.txt").read_text(encoding="utf-8")
    morceaux = re.split(r"=== PAGE (\d+) ===", texte)
    return {int(morceaux[i]): morceaux[i + 1] for i in range(1, len(morceaux), 2)}


@mcp.tool()
def rubriques_officielles(site: str) -> list:
    """Rubriques ICPE déclarées dans l'API Géorisques pour un site de Dunkerque.
    site : 'cve' (centre de valorisation énergétique) ou 'versalis'."""
    fichier = SITES.get(site.lower())
    if fichier is None:
        return [f"Site inconnu. Sites disponibles : {', '.join(SITES)}"]
    return json.loads((DOSSIER / fichier).read_text(encoding="utf-8-sig"))


@mcp.tool()
def rechercher_dans_arrete(mot_cle: str) -> list:
    """Cherche un mot dans le texte OCR de l'arrêté préfectoral du CVE de Dunkerque (22/10/2026).
    Renvoie chaque ligne trouvée avec son numéro de page."""
    resultats = []
    for page, contenu in charger_pages().items():
        for ligne in contenu.splitlines():
            if mot_cle.lower() in ligne.lower():
                resultats.append({"page": page, "ligne": ligne.strip()})
    return resultats[:30] or [f"Aucun résultat pour « {mot_cle} »"]


@mcp.tool()
def lire_page(numero: int) -> str:
    """Renvoie le texte OCR complet d'une page de l'arrêté du CVE de Dunkerque (1 à 71)."""
    return charger_pages().get(numero, "Page inexistante.")


if __name__ == "__main__":
    mcp.run()