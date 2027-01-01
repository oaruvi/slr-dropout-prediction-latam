# Machine learning for student dropout prediction in Latin American higher education: data and materials of a systematic review

This repository contains the search strategies, selection records, coded dataset and analysis scripts of the systematic review:

> Ruiz-Vivanco, O.; González-Eras, A.; Sierra, B. Machine Learning for Student Dropout Prediction in Latin American Higher Education: A Systematic Review of Data, Models, Evaluation, and Reporting Practices. *Applied Sciences* (under review).

- **Protocol registration (OSF Registries):** https://doi.org/10.17605/OSF.IO/UN5JS
- **Archived release (Zenodo):** https://doi.org/10.5281/zenodo.24484426
- **Article:** `[DOI to be added on publication]`

The review followed PRISMA 2020. Scopus, Web of Science, IEEE Xplore and the ACM Digital Library were searched on 15 March 2026 for studies published from 2020 onwards; 63 studies were included.

**Version 2.0.0** corresponds to the revised article. Version 1.1.0 contained the 74 studies of the first submission. `CHANGELOG.md` lists the differences.

## Contents

```text
├── 01_Protocol/
│   ├── eligibility_criteria.csv            Inclusion (I1–I5) and exclusion (E1–E4) criteria
│   ├── screening_instructions.pdf          Instructions and exclusion codes used in screening
│   ├── extraction_instructions.pdf         Extraction instructions and full data dictionary
│   ├── PRISMA_2020_checklist_and_sensitivity.pdf   Supplementary Materials: PRISMA 2020 checklist and sensitivity tables
│   └── deviations_added_at_revision.md     Deviations from the protocol added during the revision
├── 02_Search_Strategies/                   Search string, fields, date and yield for each database
├── 03_Study_Selection/
│   ├── prisma_flow.csv                     Numbers at each stage of the flow diagram
│   ├── initial_records.csv                 Records identified (n = 1,095)
│   ├── duplicates.csv                      Duplicate records removed (n = 214)
│   ├── title_abstract_screening.csv        Records screened on title and abstract (n = 881)
│   ├── full_text_screening.csv             Reports assessed for eligibility (n = 317)
│   └── excluded_reports.csv                Reports excluded at full text, with reasons (n = 254)
├── 04_Coded_Dataset/
│   ├── coded_dataset.csv                   One row per included study (n = 63); Table S3
│   ├── problem_definition.csv              Definition of dropout and prediction moment, with page numbers; Table S5
│   ├── reported_performance.csv            Performance of the best model and proportion of dropouts, with page numbers; Table S6
│   ├── changes_from_v1.1.0.csv             Codes corrected at revision: previous and current value
│   ├── data_dictionary.csv                 Definition and observed values of every column of the three files
│   └── included_studies.bib                References of the included studies (key = Study ID)
└── 05_Analysis/
    ├── reproduce_results.py                Recomputes the reported frequencies and summaries
    ├── make_figures.py                     Draws Figures 1–3
    ├── outputs/                            Tables produced by the scripts
    ├── figures/                            Figures produced by the scripts (PNG, 600 dpi)
    └── keyword_screening/                  Term lists and script of the keyword-assisted coding
```

## Reproducing the results

`reproduce_results.py` needs only Python 3.9 or later. `make_figures.py` also needs the packages in `requirements.txt`.

```bash
pip install -r requirements.txt
python 05_Analysis/reproduce_results.py
python 05_Analysis/make_figures.py
```

| Output | Content | In the article |
|---|---|---|
| `outputs/frequencies.csv` | Number and percentage of studies in every category of every coded variable | Sections 3.1–3.11, Tables 5–10 and 13 |
| `outputs/by_period.csv` | Indicators for 2020–2022 and 2023–2026 | Figure 2 and comparisons by period |
| `outputs/dropout_share.csv` | Proportion of dropouts in the datasets and treatment of class imbalance | Table 8 |
| `outputs/performance_summary.csv` | Median, quartiles and range of the reported performance | Table 11 |
| `outputs/by_country.csv` | Characteristics of the studies by country of the dataset | Table 15 |
| `outputs/sensitivity_recomputed.csv` | Indicators for the main analysis and sensitivity analyses S1–S3 | Section 3.12, Table S4 |
| `figures/fig1_prisma.png` | PRISMA 2020 flow diagram | Figure 1 |
| `figures/fig2_practices_period.png` | Reporting practices by period | Figure 2 |
| `figures/fig3_year_country.png` | Studies by year and by country of the dataset | Figure 3 |

## The coded dataset

Each row of `coded_dataset.csv` is one included study, identified by a Study ID such as `ART13_SCP` (the suffix gives the database of origin). The same ID is the BibTeX key in `included_studies.bib`. The columns cover the data source, best-performing model, metrics, validation, calibration, class-imbalance treatment, explanation methods, fairness, deployment, and governance and reproducibility reporting. `data_dictionary.csv` defines each column and maps it to the entities of the registered protocol. `problem_definition.csv` and `reported_performance.csv` use the same Study IDs.

Five points matter when reusing the data:

1. **The codes describe what the studies report.** "None reported" or "Not reported" means the article does not describe the practice, not that the practice was absent.
2. **Not every column was verified to the same standard.** The column `verified_against_full_text` of the data dictionary marks the columns that were checked against the full texts by a second reviewer. Sample size (with its unit) and the leading predictor dimension were verified against the full texts by the first author; publication type, year and title come from the verified bibliographic records.
3. **Country refers to the dataset**, not to the authors' affiliation.
4. **Some variables were added or checked again during the revision.** A generative AI tool (Claude Opus 5.6, Anthropic) located the passages and proposed codes and values. The second reviewer reviewed the added items, differences were resolved against the full text, and the first author approved the final values. These items were not registered and were not extracted independently in duplicate. The column `checked_again_at_revision` of the data dictionary identifies them.
5. **The performance values should not be pooled or used to rank models.** The studies define dropout in different ways, predict it at different moments and validate their models differently. Some values need care: ART143_SCP reports only training accuracy and is left out of the summary; ART205_SCP uses synthetic records; the F1-score and recall of ART3_SCP, ART147_SCP and ART352_WOS refer to the students who stay; and the F1-scores of ART13_SCP and ART376_WOS are not consistent with the other values reported.

## Study selection files

The files in `03_Study_Selection/` hold the bibliographic fields of the records at each stage (title, authors, venue, year, database, document type, DOI) as exported from the databases. Abstracts, keywords and affiliations were removed.

`excluded_reports.csv` lists the 254 reports excluded after full-text assessment: 161 at full-text screening, 82 in the eligibility audit and reviews made before submission, and 11 in the eligibility check made during the revision (column `Stage`). The 495 records excluded on title and abstract and the 69 reports that could not be retrieved are not listed in a separate file; together they are the records of `title_abstract_screening.csv` that do not appear in `full_text_screening.csv`.

## Keyword-assisted coding

Reporting practices were coded with the help of keyword searches of the full texts. `keyword_screening/keyword_terms.json` contains the term lists (regular expressions in English, Spanish and Portuguese) of the three passes, and `keyword_flags.py` applies them to a folder of plain-text files. In this step, a match only located a candidate passage; every code was assigned by a reviewer after reading the passage and verified by a second reviewer. Point 4 above describes the procedure used at revision.

The full texts are not distributed, for copyright reasons. `outputs/keyword_match_counts.csv` gives the number of matches of each term list in each of the 74 studies included at submission; the column `included_in_final_review` marks the 63 that remain. `outputs/keyword_indicators_broader_criterion.csv` holds the comparison reported in place of the fourth registered sensitivity analysis; it counts mentions in the text, not verified practices. The regular expressions and minimum number of matches of each indicator are in `keyword_screening/indicator_definitions.json`; this comparison was made before submission and was not repeated, so the broader corpus is the 74 studies then included plus the 38 excluded reports whose target was academic risk or performance.

## Deviations from the registered protocol

- The registration reports 99 included studies. Verification of the extracted data against the full texts, a check of the educational level and prediction target of each study, and a last review of eligibility left 74 at submission. During the revision, the full texts were read again to extract the definition of dropout and the performance values, and eleven more studies were excluded: seven did not predict dropout, two did not analyze undergraduate degree cohorts and two did not report the performance of a predictive model. In total, 38 reports were removed and two restored after the registration, which leaves 63. All are listed in `03_Study_Selection/excluded_reports.csv`.
- The definition of dropout, the prediction moment, the proportion of dropouts and the performance values were added in response to peer review and are exploratory. `01_Protocol/deviations_added_at_revision.md` gives the details.
- The registered criteria name journal articles and full-length conference papers. One peer-reviewed book chapter (ART64_SCP) that met all other criteria was retained; this is a deviation from the registered wording, and sensitivity analysis S2 excludes it. Studies whose only Latin American data served to validate externally a model trained on data from another region were excluded (ART56_SCP).
- The fourth registered sensitivity analysis (broader reading of the prediction-target criterion) could not be carried out with verified codes and was replaced by a comparison of automated keyword indicators.

## Licenses

- Code (`*.py`): MIT License, see `LICENSE`.
- Data and documents (CSV, JSON, PDF, TXT): Creative Commons Attribution 4.0 International (CC BY 4.0), https://creativecommons.org/licenses/by/4.0/. Bibliographic records originate from Scopus, Web of Science, IEEE Xplore and the ACM Digital Library.

## How to cite

Please cite the article and, for the data, the archived release (see `CITATION.cff`).

## Funding and contact

This work was supported by Universidad Técnica Particular de Loja (UTPL), Ecuador. Questions can be sent through the issue tracker of this repository or to the corresponding author named in the article.
