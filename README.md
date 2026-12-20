# Geographic access to hospital care and maternal and newborn health in Kyrgyzstan

**Archived version:** Zenodo, https://doi.org/10.5281/zenodo.25426443 (v1.0.0). Cite all versions with https://doi.org/10.5281/zenodo.25426442.

Code and data for the article *Geographic Access to Hospital Care and Maternal and Newborn Health in Kyrgyzstan: An Open-Data Analysis with Equity-Aware Facility Location* by Kiyalbek kyzy Jasmina, Nazima Amatova, Aiganysh Abdukaarova, Risolat Madaminova and Mekia Shigute Gaso (Computer Science Department, Faculty of Engineering and Informatics, Ala-Too International University, Bishkek).

## Contents

| Path | What it is |
|---|---|
| `Maternal_Newborn_Accessibility_Kyrgyzstan.ipynb` | Executable notebook. Every table and figure of the article and the Supplementary Materials is produced by its code cells. |
| `data/`, `results/` | Raw and processed data (OSM main roads for the road graph, terrain for the winter scenario, hospital sites, WorldPop grid, statistics) and the pre-computed audit tables (`results/t1_*.csv`, `results/rev_hospital_cleaning.csv`), unpacked so that every file of Appendix Table A1 can be opened directly. |
| `Article_data.zip` | Raw and processed data (`data/raw`, `data/processed`: OSM main roads for the road graph, ETOPO1 terrain for the winter scenario, hospital sites, WorldPop grid, statistics) and the pre-computed audit tables (`results/t1_*.csv`, `results/rev_hospital_cleaning.csv`). The same files packed in one archive; the notebook unpacks it only if `data/` is missing. |
| `code/prepare_hospital_sites.py`, `code/access.py` | Builds the 171 hospital sites from OpenStreetMap objects (removes primary-care and non-inpatient objects, merges points within 500 m, removes 12 sites outside Kyrgyzstan, adds the Kazarman hospital) and refreshes the district access metrics. |
| `code/osrm_query.js` | How the OSRM validation sample was queried (router.project-osrm.org, 16 December 2026). |
| `requirements.txt` | Python packages. |
| `manuscript/` | LaTeX source (MDPI template with `Definitions/`), figures, the article PDF and the Supplementary Materials. |
| `.zenodo.json`, `LICENSE` | Archive metadata and licence. |

## How to run

```bash
git clone https://github.com/kiyalbekkyzy/mnch-access-kyrgyzstan
cd mnch-access-kyrgyzstan
pip install -r requirements.txt
jupyter lab Maternal_Newborn_Accessibility_Kyrgyzstan.ipynb   # run all cells; about 30 minutes on 2 CPU cores
```

The notebook writes tables to `results/` and figures to `figures/`. Random seeds are fixed (42 for models, bootstrap, permutations and Monte-Carlo draws). The Equity-CVaR model for p = 10 and the pure-CVaR ablation stop at a 300-second time limit, so their runtimes and gaps can differ slightly between machines; all other numbers are reproduced exactly.

A fresh clone was executed end to end with `jupyter execute` (Python 3.13) without errors before the release.

## Data sources

WHO Global Health Observatory; World Bank World Development Indicators; National Statistical Committee of the Kyrgyz Republic (stat.gov.kg); DHS Program (Kyrgyz Republic DHS 2012); WorldPop R2025A; OpenStreetMap (Geofabrik extract of 22 November 2026, © OpenStreetMap contributors, ODbL); Mandatory Health Insurance Fund list of contracted providers (foms.kg, 2023); ETOPO1 10 arc-minute grid (Fatiando a Terra); geoBoundaries; Natural Earth; GeoNames; OSRM. All are open; please cite the original sources.

## Contact

Corresponding author: Mekia Gaso, gaso.mekiashigute@alatoo.edu.kg

## Licence

Code: MIT licence. The data files keep the licences of their original sources (OpenStreetMap data: ODbL).
