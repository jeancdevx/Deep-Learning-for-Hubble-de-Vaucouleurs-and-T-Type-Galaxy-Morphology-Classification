# Deep Learning for Hubble–de Vaucouleurs and T-Type Galaxy Morphology Classification: A Systematic Review and Meta-Analysis

[![PRISMA 2020](https://img.shields.io/badge/Protocol-PRISMA%202020-1B5E20.svg)](https://www.prisma-statement.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-0369A1.svg)](LICENSE)

Replication package and open data repository accompanying the systematic review and meta-analysis submitted to *Image and Vision Computing* (Elsevier).

## Authors
- **Jeancarlo Morales Robles** (Corresponding Author) — ORCID: [0009-0006-8220-2395](https://orcid.org/0009-0006-8220-2395) (`jmoralesr14@upao.edu.pe`)
- **Axel Erico Leon Garcia** — ORCID: [0009-0006-0916-4871](https://orcid.org/0009-0006-0916-4871) (`aleong7@upao.edu.pe`)
- **Walter Manuel Cueva Chávez** — ORCID: [0000-0001-9660-6354](https://orcid.org/0000-0001-9660-6354) (`wcuevac@upao.edu.pe`)

*School of Systems Engineering and Artificial Intelligence, Universidad Privada Antenor Orrego, Trujillo, Peru.*

## Key PRISMA 2020 & Meta-Analysis Findings
- **Search Scope (2017–2026):** Web of Science ($n = 55$), NASA ADS Refereed ($n = 68$), IEEE Xplore ($n = 1$), OpenAlex ($n = 70$) $\rightarrow$ **194 identified** $\rightarrow$ **79 duplicates removed** $\rightarrow$ **115 unique screened** $\rightarrow$ **21 sought** (3 paywalled EC1) $\rightarrow$ **18 full-text PDFs audited** $\rightarrow$ **12 included primary studies** (10 Q1, 2 Q2) $\rightarrow$ **7 paired benchmarks** in quantitative meta-analysis.
- **Pooled Random-Effects Gain (DerSimonian–Laird, $k = 7$):** **+3.24 percentage points** (95% CI [+0.95, +5.52] pp, $Z = 2.78$, $p = 0.0055$; $Q = 567.58$, $\tau^2 = 8.641$, $I^2 = 98.9\%$, 95% PI [-4.89, +11.36] pp).
- **Subgroup Moderation:** Learning paradigm ($Q_{\text{between}} = 499.48$, $p < 0.0001$: Hierarchical/Hybrid +7.00 pp vs. Supervised CNN +2.32 pp vs. SSL/DML +1.39 pp) and taxonomic granularity ($Q_{\text{between}} = 45.93$, $p < 0.0001$).
- **Sensitivity & Publication Bias:** Leave-one-out stable (+1.99 to +3.72 pp, all $p \le 0.0234$); explicit-SD-only ($k = 2$) +1.68 pp ($p < 0.0001$); Egger's regression intercept $= 0.622$ ($p = 0.9295$).
- **Methodological Quality (QA1–QA8):** Mean score **6.08 / 8.0** (5 High, 7 Moderate, 0 Low), exposing deficits in open code (16.7%), multi-seed/k-fold SD reporting (25.0%), and full computational cost (8.3%).

## Repository Structure
```text
├── data/
│   ├── Prisma_2020_RSL_Galaxias_Hubble_deVaucouleurs_TType_FINAL.xlsx  # Complete 10-sheet PRISMA 2020 audit workbook
│   ├── references.bib                                                  # Verified BibTeX (12 primary + 10 core refs)
│   └── *.ris / export-ris.txt                                          # Raw database bibliographic exports
├── scripts/
│   └── meta_analysis.py                                                # Reproducible DL meta-analysis & subgroup script
├── figures/
│   ├── Figure_1_PRISMA_2020_Flow_Diagram.{pdf,png}
│   ├── Figure_2_Forest_Plot.{pdf,png}
│   ├── Figure_3_Subgroup_MetaAnalysis.{pdf,png}
│   ├── Figure_4_Funnel_Plot_and_QA.{pdf,png}
│   └── Graphical_Abstract.{pdf,png}
├── supplementary/
│   ├── highlights.txt / highlights.docx
│   ├── Cover_Letter.docx
│   └── Declaration_of_Competing_Interests.docx
├── CITATION.cff
├── LICENSE
└── requirements.txt
```

## Quick Reproduction
```bash
pip install -r requirements.txt
python scripts/meta_analysis.py
```

## Permanent Archives & Registration
- **Zenodo Archival Dataset (v1.0.0):** https://doi.org/10.5281/zenodo.25201723 (Concept DOI: https://doi.org/10.5281/zenodo.25201722)
- **OSF Retrospective Registration:** https://doi.org/10.17605/OSF.IO/H3MKG

