# MFIN7036 Course Project — Climate Risk Attention and Fund Excess Returns

**Status:** Midterm milestone — Chinese-market replication working; English-text extension in progress.  
**Repo policy:** files in `draft/` are legacy starting materials kept for the midterm checkpoint; the project will be reorganized/refactored for the final submission.

This repository is the working repo for our MFIN7036 group project and blog. It currently contains the starting point: a replication of the Chinese-market results from Yang & An (2026), *The Impact of Climate Risk Attention on Excess Returns of Actively Managed Funds*. For the final course project we will rebuild the text-based climate-risk measure on **English-language text**, as required by the course, and complete the blog posts, report, slides, and reproducible code.

Our first midterm blog post is drafted in [`blog/`](blog/ClimateAlpha_01_reading-climate-risk-in-chinese-annual-reports.md) (figures in `blog/images/`), and the replication it discusses can be rerun with `python replication/reproduce_blog.py`. The Markdown file and images are ready to copy into the course blog's `content/` folder for Pelican preview and email submission.

## Repository layout

```text
.
├── README.md
├── requirements.txt
├── .gitignore
├── docs/
│   └── index.html              # placeholder for the static project site
├── blog/
│   ├── ClimateAlpha_01_reading-climate-risk-in-chinese-annual-reports.md
│   └── images/                 # blog figures (course blog naming)
├── replication/
│   ├── reproduce_blog.py       # one-command reproduction of blog tables/figures
│   └── output/                 # generated CSVs/JSON (safe to delete)
└── draft/                      # legacy starting materials and references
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
        └── sautner2023/        # selected Sautner et al. (2023) English replication code + bigrams
```

## Project idea

The paper measures fund managers' attention to climate risk from corporate annual reports:

1. Build a climate-risk dictionary (acute physical / chronic physical / transition risks) with seed words + Word2Vec.
2. Measure firm-level climate risk exposure from annual-report text.
3. Aggregate firm-level exposure to the fund level using portfolio holdings weights.
4. Regress fund excess returns (Carhart four-factor alpha) on climate risk attention with fund and year fixed effects.
5. Run robustness checks (Fama-French three-factor alpha, additional controls, instrumental variables), a Brinson performance-attribution mechanism test, and heterogeneity analysis (structured vs. non-structured funds).

Our course project keeps the same economic question and empirical design but will use English text data for the final version.

## Current reproduction status (Chinese-market sample)

The main empirical tables can be reproduced from the processed data in `draft/`:

| Paper component | Status with current files | Notes |
|---|---|---|
| Table 3 baseline panel FE | Reproduced closely | Overall 2.709 (t=2.74), Acute 24.538 (3.33), Chronic 7.662 (0.77), Transition 2.719 (2.55); paper: 2.734, 24.675, 7.678, 2.746 |
| Table 4 Panel A (FF3 alpha) | Reproduced | 2.367, 37.512, 2.715, 2.211; N=2801 |
| Table 4 Panel B (more controls) | Reproduced closely | 2.677, 24.797, 7.442, 2.682; paper: 2.701, 24.901, 7.480, 2.709 |
| Table 4 Panel C (IV) | Needs small code addition | Existing notebook uses lagged CCE as an extra regressor, not 2SLS. A 2SLS implementation using the lag as instrument gives similar, insignificant coefficients. |
| Table 7 structured-fund heterogeneity | Reproduced exactly to reported decimals | Requires `draft/带控制变量的回归数据.xlsx` (the version with the `Structrued` dummy). |
| Table 1 keyword frequencies | Data present | Frequencies match all-year (2002–2023) totals in the word-frequency files. |
| Table 6 Brinson attribution | Not reproducible from current files | Missing top-10 holdings weights, stock returns, industry classification, and benchmark sector weights/returns; no Brinson code is present. |
| Section 3.2.1 Word2Vec dictionary construction | Not reproducible from current files | Final dictionary and firm/fund-level measures are present, but raw annual reports, training corpus, seed words, Word2Vec model, and construction code are not. |
| Figure 1 industry time series | Not reproducible from current files | Missing industry classification data. |

Known data/format issues in the legacy draft:

- `Fund_Disclosure_Rate_*.xlsx` files contain duplicate year columns: the first set of year columns is empty and the populated data are in the second set. Deduplicate columns before merging.
- Notebook paths reference `../New_Fund_Result/Fund_Disclosure_Rate_整体情况.xlsx` etc.; the zip contains English filenames under `气候风险披露数据/`.
- The heterogeneity notebook needs the regression data with the dummy columns (`draft/带控制变量的回归数据.xlsx`), not the reduced 8-column version inside the zip.
- Sample size is 437 funds / 2,799 fund-year observations with the current data version, versus 435 / 2,801 in the paper.
- The paper's Table 2 PERF row appears to use a 0–100 performance rank, while the `AlphaRnk` column in the regression data contains Jensen-alpha values; Table 3/4/7 reproduce with the latter.

## Legacy draft contents (`draft/`)

| File | Description |
|---|---|
| `draft/28069.pdf` | Published paper used as the starting point |
| `draft/数据汇总.zip` | Processed data archive: Carhart factors, controls, holdings, alphas, climate-risk disclosure data (firm and fund level), dictionary, and reference notebooks |
| `draft/带控制变量的回归数据.xlsx` | Regression panel with controls and fund-type dummy variables |
| `draft/Fund_EVL_MainInfo.xlsx` | Fund master list |
| `draft/面板数据回归_带控制变量.ipynb` | Baseline panel regression notebook |
| `draft/异质性检验-面板数据回归_带控制变量.ipynb` | Heterogeneity (structured vs. non-structured funds) notebook |
| `draft/异质性检验补充实验-主动份额.ipynb` | Supplementary active-share experiment (missing two input files; not in the paper tables) |
| `draft/tools/annualreport_tools/` | Chinese annual-report crawler, PDF-to-TXT converter, and `jieba` keyword-count scripts (reference for the text pipeline) |
| `draft/reference/sautner2023/` | Selected Sautner et al. (2023) English climate-exposure replication code, README, bigram lists, and small pseudo-data examples |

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
| Midterm blog post (#1) | 2026-12-22 23:59 (three days after the midterm on 2026-12-19) | Reflective post on reproducing the Chinese-market results, with code snippets and at least 700 words |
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
