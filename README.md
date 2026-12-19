# MFIN7036 Course Project — Climate Risk Attention and Fund Excess Returns

**Status:** Midterm milestone — Chinese-market pilot working; English-text extension in progress.

This repository is the working repo for our MFIN7036 group project and blog. The first
blog post, [`blog/ClimateAlpha_01_mapping-climate-risk-from-annual-reports-to-fund-portfolios.md`](blog/ClimateAlpha_01_mapping-climate-risk-from-annual-reports-to-fund-portfolios.md),
documents the text-identification and panel-cleaning stage on the Chinese pilot. The
second blog post draft, [`blog/ClimateAlpha_02_inference-weights-and-english-migration.md`](blog/ClimateAlpha_02_inference-weights-and-english-migration.md),
covers econometric inference, holdings-weight diagnostics, and the upcoming migration to
**English-language text** for the final course project. See [`docs/PROJECT_PLAN.md`](docs/PROJECT_PLAN.md)
for the group's internal milestones and split plan.

The data used in the analysis are published by Yang and An (2026) at
`https://github.com/60777flowers/Chinese-Market-Climate-Risk-Attention---Data`; that
repository contains the four fund-level climate-attention workbooks and an
`analysis_data/` folder with the firm scores, fund-year panel, holdings, dictionary,
and one sample annual report. The analysis script in `analysis/blog_analysis.py`
reads that data bundle and regenerates the blog's tables and figures.

## Repository layout

```text
.
├── README.md
├── requirements.txt
├── .gitignore
├── blog/
│   ├── ClimateAlpha_01_mapping-climate-risk-from-annual-reports-to-fund-portfolios.md
│   ├── ClimateAlpha_02_inference-weights-and-english-migration.md   # Jan 17 draft
│   └── images/                 # blog figures (course blog naming)
├── analysis/
│   ├── blog_analysis.py        # climate-risk identification and fund analysis
│   └── output/                 # generated CSVs/JSON
├── docs/
│   ├── PROJECT_PLAN.md         # internal collaboration & milestone plan
│   └── index.html              # placeholder for the static project site
└── draft/                      # starting materials and references
    ├── 28069.pdf
    ├── 数据汇总.zip
    ├── 带控制变量的回归数据.xlsx
    ├── Fund_EVL_MainInfo.xlsx
    ├── 面板数据回归_带控制变量.ipynb
    ├── 异质性检验-面板数据回归_带控制变量.ipynb
    ├── 异质性检验补充实验-主动份额.ipynb
    ├── tools/
    │   └── annualreport_tools/ # Chinese annual-report crawler / TXT / keyword-count scripts
    └── reference/
        ├── README.md
        └── sautner2023/        # selected Sautner et al. (2023) English exposure code + bigrams
```

## Project idea

The paper measures fund managers' attention to climate risk from corporate annual reports:

1. Identify climate-risk language (acute physical / chronic physical / transition risks)
   with a dictionary built from seed words + Word2Vec.
2. Measure firm-level climate-risk exposure from annual-report text.
3. Aggregate firm-level exposure to the fund level using portfolio holdings weights.
4. Regress fund excess returns (Carhart four-factor alpha) on climate risk attention with fund and year fixed effects.
5. Run robustness checks (Fama-French three-factor alpha, additional controls, instrumental variables), a Brinson performance-attribution mechanism test, and heterogeneity analysis (structured vs. non-structured funds).

Our course project keeps the same economic question and empirical design but will use English text data for the final version.

## What the blog analysis does

`python analysis/blog_analysis.py` reads the data bundle from the public data repository
and produces the blog's tables and figures:

- **Sample:** 2,799 fund-year observations across 437 funds after requiring a Carhart
  alpha and complete controls and merging fund-level attention.
- **Baseline regressions:** two-way fixed effects with default and fund-clustered
  standard errors; coefficients and t-statistics in
  `analysis/output/fund_attention_results.csv`.
- **Holdings diagnostic:** an equal-weighted top-ten portfolio score as an alternative
  aggregation, in `analysis/output/holdings_measure_results.csv`.
- **Text identification:** the dictionary-loading and scoring function in the blog's
  code snippet, run on the sample annual report in the data bundle.

The data bundle also includes raw controls and the four fund-level attention workbooks.
Fund-level attention is provided as a share of words; firm-level scores are percentages
of words.

## Repository contents of `draft/`

| File | Description |
|---|---|
| `draft/28069.pdf` | Published paper used as the reference point |
| `draft/数据汇总.zip` | Processed data archive: Carhart factors, controls, holdings, alphas, climate-risk disclosure data (firm and fund level), dictionary, and reference notebooks |
| `draft/带控制变量的回归数据.xlsx` | Regression panel with controls and fund-type dummy variables |
| `draft/Fund_EVL_MainInfo.xlsx` | Fund master list |
| `draft/面板数据回归_带控制变量.ipynb` | Baseline panel regression notebook |
| `draft/异质性检验-面板数据回归_带控制变量.ipynb` | Heterogeneity (structured vs. non-structured funds) notebook |
| `draft/异质性检验补充实验-主动份额.ipynb` | Supplementary active-share experiment (missing two input files; not in the paper tables) |
| `draft/tools/annualreport_tools/` | Chinese annual-report crawler, PDF-to-TXT converter, and `jieba` keyword-count scripts (reference for the text pipeline) |
| `draft/reference/sautner2023/` | Selected Sautner et al. (2023) English climate-exposure reference code, README, bigram lists, and small pseudo-data examples |

## Environment

Tested with Python 3.14. Install dependencies from the repository root with:

```powershell
python -m pip install -r requirements.txt
```

The scripts installed by pip are under `%APPDATA%\Python\Python314\Scripts`, which may not be on `PATH`. If `pelican` or `jupyter` is not recognized, use `python -m pelican` / `python -m jupyter` or add that folder to `PATH`.

## Plan and deadlines

Course deadlines below are tentative and follow the lecture notes:

| Milestone | Target | Deliverable |
|---|---|---|
| Midterm blog post (#1) | 2026-12-22 23:59 (three days after the midterm on 2026-12-19) | Reflective post on the measurement code and first results, with code snippets and at least 700 words |
| English-data phase | After midterm | Collect and validate English-language corporate text, build the English climate-risk dictionary/measure, and rerun the panel analysis |
| Final blog post (#2) | 2027-01-17 23:59 (three days before project due date) | Reflective post on the English-text extension and lessons learned |
| Final project submission | 2027-01-20 23:59 (seven days after the last class on 2027-01-13) | Report PDF, slides PDF, “who did what” PDF, `.py` code, notebooks/data, in `group-name.zip` |

## Suggested workstreams

| Workstream | Main responsibilities |
|---|---|
| 1. Text data & dictionary | Collect English corporate reports/transcripts, build the English climate-risk dictionary (seed words + embeddings), compute firm-year climate-risk exposure |
| 2. Fund data & panel | Fund holdings/weights, fund returns, factor models, control variables, merge text measures to fund-year panel |
| 3. Econometrics & robustness | Baseline two-way FE, alternative alphas, controls, IV, heterogeneity, Brinson attribution if data are available |
| 4. Reproducibility & visuals | Clean scripts/notebooks, reproducible figures, documentation, blog code snippets, local Pelican preview |
| 5. Project lead / writing | Coordination, report, slides, “who did what”, deadlines, final integration and submission |

Roles are to be assigned within the group. The course requires groups of 4–5 students. If GitHub is used for the group project, code and data should live in the group leader's repo, with write access given to contributing members.

## Blog and course requirements (summary)

- At least two blog posts per group; each at least 700 words (code excluded), with figures/visualizations and short, self-contained, reproducible code snippets.
- Posts should be reflective and significantly different from the group report and presentation slides.
- The course blog uses Pelican with the Elegant theme. Posts are Markdown files in `content/`, named `group-name_XX_blog-post-title.md`; images are `group-name_XX_image-description.jpg/.png` and referenced with `{static}/images/...`.
- Markdown metadata example:

```markdown
---
Title: Blog Post Title
Date: 2026-12-22 17:00
Category: Reflective Report
Tags: Group GroupName
---
```

- Local preview (from the course blog repository root): `pelican content -t themes/elegant-5.4.0 --autoreload --listen`, then open `http://127.0.0.1:8000`.
- The course project must use **English-language text only**; the Chinese-market material here is the starting point for the midterm milestone.
- Do not upload HKU course materials (lecture notes, slides, exams, etc.) to this repository or any website.
