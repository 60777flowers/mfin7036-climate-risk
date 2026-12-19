---
Title: Inference, Holdings Weights, and Migrating Climate Risk to English Filings
Date: 2027-01-17 17:00
Category: Reflective Report
Tags: Group ClimateAlpha
Status: draft
---

By Group "ClimateAlpha"

*This is our second blog post for the MFIN7036 project (working draft — remove `Status: draft` before final submission). In our first post we built the text-scoring code and cleaned the fund-year climate-attention panel from the Chinese pilot. Here we test what happens when that signal enters a Carhart-alpha regression, examine how standard-error clustering and holdings weights reshape the conclusion, and document how those lessons guided our migration to English-language corporate text.*

## Attention and Carhart alpha

Taking the cleaned 2,799-observation panel after merging attention from our first post (2,805 observations before the merge), we estimate a two-way fixed-effects model:

- dependent variable: annual Carhart four-factor alpha, in percentage points;
- explanatory variable: fund-level attention to one risk category, as a share of words;
- controls: log fund size and a historical-performance proxy;
- fixed effects: fund and year.

Table 1 reports our estimates alongside the values in Yang and An (2026), together with both default and fund-clustered t-statistics. The full sample is 2,799 fund-year observations across 437 funds. The pattern is the one the literature describes: acute physical attention carries the strongest positive coefficient (24.54), transition attention is positive but smaller (2.72), and chronic physical attention is indistinguishable from zero (7.66, t = 0.77).

| Risk type | Our coef. | Default t | Clustered t | Yang & An (2026) coef. | Their t |
|---|---:|---:|---:|---:|---:|
| Overall | 2.709 | 2.74*** | 1.76* | 2.734 | 2.77 |
| Acute physical | 24.538 | 3.33*** | 3.03*** | 24.675 | 3.34 |
| Chronic physical | 7.662 | 0.77 | 0.69 | 7.678 | 0.77 |
| Transition | 2.719 | 2.55** | 1.61 | 2.746 | 2.58 |

*Table 1. Two-way fixed-effects estimates with log size and the historical-performance proxy as controls. Our N = 2,799 reflects two fund-years without a matched attention observation; the published sample in Yang & An (2026) is N = 2,801. Significance for our t-statistics: \* p < 0.10, \*\* p < 0.05, \*\*\* p < 0.01.*

The regression snippet below is self-contained and runs directly from the public data bundle by reading the acute-risk workbook into long format (the full multi-workbook loader is in `load_attention` inside `analysis/blog_analysis.py`):

```python
import pandas as pd
from linearmodels.panel import PanelOLS

raw = pd.read_excel("Fund_Disclosure_Rate_acute.xlsx")
cols = {y: max([c for c in raw.columns if str(c) == str(y)], key=lambda c: raw[c].notna().sum())
        for y in range(2013, 2024)}
attention = (raw[["Code", *cols.values()]].rename(columns={v: k for k, v in cols.items()})
             .melt(id_vars="Code", var_name="Year", value_name="CCE"))
attention["CCE"] = pd.to_numeric(attention["CCE"], errors="coerce")

panel = pd.read_csv("analysis_data/fund_year_panel.csv", dtype={"Code": str})
sample = panel.merge(attention.dropna(subset=["CCE"]), on=["Code", "Year"]).set_index(["Code", "Year"])
fit = PanelOLS(sample["Carhart_Alpha"], sample[["CCE", "Size", "AlphaRnk"]],
               entity_effects=True, time_effects=True).fit(cov_type="clustered", cluster_entity=True)
print(round(fit.params["CCE"], 2), round(fit.tstats["CCE"], 2))   # 24.54  3.03
```

## Inference is part of the result

The default `PanelOLS` covariance assumes independent errors. With 437 funds and up to 11 annual observations per fund, a fund's unobserved manager skill, style, and market exposure persist, so residuals are likely correlated within a fund. We therefore cluster the standard errors by fund. This check changes how confidently we can tell the story.

The acute result survives: its t-statistic falls from 3.33 to 3.03 (p = 0.002). Overall attention falls from t = 2.74 to 1.76 (p = 0.078), transition attention from 2.55 to 1.61 (p = 0.107), and chronic attention from 0.77 to 0.69 (p = 0.492). In economic terms, a one-standard-deviation increase in acute attention—0.58 percentage points—is associated with about 0.14 percentage points of higher annual Carhart alpha, and the clustered 95% confidence interval excludes zero. For overall and transition attention, the confidence intervals include zero once the standard errors are clustered. Figure 1 shows both the economic magnitude and the change in precision.

![Economic magnitude and inference sensitivity]({static}/images/ClimateAlpha_02_inference.png)

*Figure 1. Left: implied change in annual Carhart alpha for a one-standard-deviation increase in attention, with fund-clustered 95% confidence intervals. Right: t-statistics under the default and fund-clustered standard errors.*

We do not read this as a rejection of the earlier finding. A headline result can depend on a covariance choice that does not appear in the table, and reporting both sets of standard errors makes that dependence visible. For our English-language final project we pre-commit to the inference we believe is appropriate and report the alternative alongside it.

## Can we rebuild the fund-level measure from holdings?

The fund-level attention variable is not directly observed: it is a holdings-weighted average of the firm-level scores. The public bundle gives us the top-ten stock identifiers for each fund-year and the firm-year scores, so we can construct an alternative fund-level measure directly from holdings. As a diagnostic, we took the holdings-based route—for each fund-year, look up the ten stocks' firm scores and average them with equal weights—and compared the result with the fund-level attention file.

![Fund-level attention vs. a holdings-based reconstruction]({static}/images/ClimateAlpha_02_aggregation-check.png)

*Figure 2. Fund-level attention versus an equal-weighted reconstruction from the top-ten holdings and firm-level scores. The dashed line is the 45-degree line.*

The two measures are positively related (Pearson correlation 0.63 across 5,612 fund-years), but the equal-weighted reconstruction is systematically higher—it produces a cloud that lies mostly above the 45-degree line—because the equal-weighted average overweights small positions relative to the value-weighted fund measure. This is not an alternative measure we would put in a regression; it is evidence that the aggregation weights matter. (A regression using the equal-weighted measure gives a positive overall coefficient of 2.08, t = 3.12 with fund-clustered standard errors, so the direction of the economic relationship survives, but the level does not.) The comparison makes a clear design point for the English phase: store the holdings weights, the stock-to-firm mapping, and the firm-year score together, and write the aggregation code at the same time as the measure.

## Migrating to English corporate text (January iteration — TO BE COMPLETED)

<!--
TODO before 2027-01-17 submission (~450–550 words + 1 figure or short English NLP snippet):
1. Corpus & NLP method comparison: document how we built the English firm-level climate exposure (e.g., 10-K / earnings-call transcripts + Sautner et al. 2023 bigrams vs. dictionary/embedding alternative) and what differed from the Chinese jieba pipeline.
2. Avoiding data leakage & look-ahead bias: explain filing-date vs. fiscal-year alignment, lagging text signals relative to fund return windows, and keeping holdings weights point-in-time.
3. Fallback & lessons learned: note any coverage/ticker-mapping drop-offs and how we handled them, while explicitly leaving the full English regression tables, Brinson attribution (Brinson, Hood, & Beebower, 1986), and structured-vs-non-structured heterogeneity analysis for the Final Report.
4. Remove `Status: draft` from the YAML frontmatter and verify Pelican rendering.
-->

The English phase changes the corpus and the text layer, not the economic question. Guided by the two lessons from the Chinese pilot—preserve raw holdings weights alongside firm-level scores, and treat covariance inference as part of the headline result—we rebuild firm-level climate exposure from English-language corporate text in the spirit of Sautner et al. (2023) and Li et al. (2024). The repository already includes selected Sautner et al. bigram lists and reference code under `draft/reference/sautner2023/`.

*[Placeholder: insert English NLP method comparison, look-ahead bias safeguards, fallback handling, and 1 exploratory diagnostic figure/code snippet once the January English pipeline completes. Keep full regression results, Brinson performance attribution (Brinson, Hood, & Beebower, 1986), and fund-type heterogeneity for the final project report.]*

## References

Brinson, G. P., Hood, L. R., & Beebower, G. L. (1986). Determinants of portfolio performance. *Financial Analysts Journal, 42*(4), 39–44. https://doi.org/10.2469/faj.v42.n4.39

Carhart, M. M. (1997). On persistence in mutual fund performance. *The Journal of Finance, 52*(1), 57–82. https://doi.org/10.1111/j.1540-6261.1997.tb03808.x

Li, Q., Shan, H., Tang, Y., & Yao, V. (2024). Corporate climate risk: Measurements and responses. *The Review of Financial Studies, 37*(6), 1778–1830. https://doi.org/10.1093/rfs/hhad094

Sautner, Z., van Lent, L., Vilkov, G., & Zhang, R. (2023). Firm-level climate change exposure. *The Journal of Finance, 78*(3), 1449–1498. https://doi.org/10.1111/jofi.13219

Yang, K., & An, X. (2026). The impact of climate risk attention on excess returns of actively managed funds. *Journal of Business Economics and Management, 27*(4), 781–800. https://doi.org/10.3846/jbem.2026.28069
