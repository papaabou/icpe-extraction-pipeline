# Pipeline d'extraction de données ICPE

Prototype de pipeline qui collecte les documents publics des installations classées (ICPE), les lit par OCR et en extrait les quantités autorisées, puis mesure la qualité de l'extraction.

## Contexte

Pour étudier des symbioses industrielles (échanges de chaleur, de matières), il faut connaître les capacités de chaque site : puissances, tonnages, volumes. Une partie est disponible dans l'API Géorisques, mais beaucoup d'informations ne figurent que dans les arrêtés préfectoraux, souvent scannés.

Terrain d'essai : la zone industrialo-portuaire de Dunkerque (code INSEE 59183), avec deux sites :
- **CVE CUD Dunkerque** : centre de valorisation énergétique des déchets
- **Versalis France (Dunes)** : site chimique Seveso seuil haut

## Pipeline

```
API Géorisques → PDF → diagnostic natif/scan → OCR Tesseract → texte → extraction regex → comparaison avec la référence API
```

| Script | Rôle |
|---|---|
| `analyse_pdf.py` | Compte caractères et images par page pour classer chaque PDF (natif, scan avec ou sans couche texte) |
| `ocr_pdf.py` | OCR Tesseract (français, 300 DPI), sauvegarde du texte avec numéros de page, cache pour ne pas refaire l'OCR |
| `extraction.py` | Extraction des couples nombre + unité par regex dans le tableau des rubriques, filtrage des seuils réglementaires, calcul du rappel |

## Résultats

**Diagnostic des 7 PDF** : 2 rapports d'inspection natifs, 5 arrêtés scannés sans couche texte. Un test manuel (sélection à la souris) laissait penser le contraire : la mesure par script a corrigé cette impression.

**OCR** : arrêté CVE 2026, 71 pages en 263 s (3,7 s/page). Texte courant très bien reconnu ; erreurs concentrées sur les en-têtes et les exposants (m³ lu `m°`, `m*`, `m?`).

**Extraction** : **rappel de 7/8 (88 %)** sur les quantités de la référence API.
La valeur manquée (rubrique 2714, 6 830 m³) cumule deux difficultés : une unité dont l'exposant a été perdu par l'OCR, et une valeur de référence qui est la somme de deux sous-totaux.

**Donnée absente de l'API** : l'arrêté indique une puissance thermique nominale du four de 29,3 MW, information utile pour une étude de valorisation de chaleur.
## Utilisation par un agent IA (MCP)

Le pipeline est exposé comme serveur MCP (`serveur_mcp.py`, bibliothèque `mcp` en version 1), avec trois outils :

| Outil | Rôle |
|---|---|
| `rubriques_officielles` | rubriques déclarées dans l'API Géorisques pour un site |
| `rechercher_dans_arrete` | recherche d'un mot dans le texte OCR, avec le numéro de page |
| `lire_page` | texte complet d'une page de l'arrêté |

Exemple dans VS Code (Copilot, mode Agent, configuration `.vscode/mcp.json`) :
« Quelle est la puissance thermique du four du CVE de Dunkerque ? Donne la page source. »
Réponse de l'agent : 29,3 MW, page 58 de l'arrêté du 22 octobre 2026. Cette donnée n'apparaît pas dans l'API.

## Limites et pistes

- Le tableau des rubriques est « aplati » par l'OCR : associer chaque quantité à sa rubrique reste à faire
- Après OCR, m² et m³ ne sont plus distinguables
- Le filtre des seuils peut écarter une bonne valeur proche d'un seuil
- Pistes : comparer plusieurs résolutions et moteurs OCR, détecter la structure des tableaux, tester une extraction par NLP ou LLM, stocker les résultats en base SQL

## Reproduire

```bash
python telecharger.py   # télécharge les PDF et les références depuis l'API Géorisques
python analyse_pdf.py   # diagnostic natif / scan
python ocr_pdf.py       # OCR de l'arrêté CVE 2026 (environ 4 min)
python extraction.py    # extraction et calcul du rappel
```

Les sites sont identifiés par leur code AIOT (CVE CUD : 0007003941, Versalis Dunes : 0007000794), car une même entreprise peut exploiter plusieurs sites sur une commune.

## Installation

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Tesseract 5 doit être installé, avec le modèle français `fra.traineddata` dans un dossier `tessdata/` à la racine du projet.