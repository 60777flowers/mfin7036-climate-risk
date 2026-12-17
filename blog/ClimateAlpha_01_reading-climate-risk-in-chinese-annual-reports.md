---
Title: Reading Climate Risk in Chinese Annual Reports: A Replication Diary
Date: 2026-12-20 17:00
Category: Reflective Report
Tags: Group ClimateAlpha
---

By Group "ClimateAlpha"

*This is our first blog post for the MFIN7036 project. It is a reflective diary of our first milestone: a pilot replication of a fund-level climate-attention measure using Chinese-language annual reports and Chinese fund data. The final project moves to English-language text, as required by the course. Here we record what we rebuilt, where the data pushed back, and what we will carry into the English phase.*

## A question with a long lineage

Climate change first entered economics as a long-run growth problem (Nordhaus, 1977). In finance the question became more specific: how should physical and transition climate risks be priced? The physical channel is explored by Barnett, Brock, and Hansen (2020) and Giglio, Kelly, and Stroebel (2021); the transition channel, and the way investors hedge climate news, by Engle, Giglio, Kelly, Lee, and Stroebel (2020). A related literature asks whether and how *attention* to climate risk is reflected in asset prices. Because attention is not directly observable, this literature increasingly measures it from text. Hassan, Hollander, van Lent, and Tahoun (2019) turn earnings-call transcripts into a firm-level political-risk measure; Sautner, van Lent, Vilkov, and Zhang (2023) build a climate dictionary from bigrams and word embeddings; Li, Shan, Tang, and Yao (2024) develop a corporate climate-risk measure from textual disclosures.

The fund-performance side has a separate lineage. Jensen (1968) treats the intercept of a factor-model regression as a measure of abnormal performance; Carhart (1997) extends the factor model with a momentum factor; Fama and French (1993) provide the three-factor benchmark. Our project sits where these two lines meet. The empirical starting point is the fund-level climate-attention measure of Yang and An (2026), who apply a Word2Vec-based climate dictionary to Chinese annual reports and aggregate firm-level attention to actively managed equity funds through their holdings. We use that study as our benchmark, not as our final project: the course requires English-language text, and the main contribution of our own project will be the English-text extension.

Why start with Chinese data at all? Two reasons. First, the question is not language-specific. The measurement chain—text to firm exposure, firm exposure to portfolio exposure, portfolio exposure to performance—has the same economic logic in either language, so a Chinese pilot lets us test the chain end to end while the English corpus is still being assembled. Second, the available Chinese materials provide processed firm- and fund-level scores plus the fund-side panels, so the pilot can be run end to end without rebuilding the text layer first. The pilot therefore gives us a working baseline against which the English build can be compared. We are not claiming that the pilot is the final deliverable; we are using it to learn where the pipeline can break.

## The measurement chain

Figure 1 summarises the chain. In the source design, firm-level exposure is a share: the number of climate-risk words in a firm's annual report divided by the total number of words, with the risk words counted only when they appear near a general risk term. The dictionary is constructed in three risk categories—acute physical, chronic physical, and transition—using seed words and Word2Vec (Mikolov et al., 2013), followed by manual review. The final dictionary reported by Yang and An (2026) contains 921 validated keywords: 180 acute physical, 228 chronic physical, and 513 transition. Fund attention is then a holdings-weighted average of the firm-level scores, using the fund's top-ten holdings.

![The measurement chain from annual-report text to fund performance]({static}/images/ClimateAlpha_01_pipeline.png)

*Figure 1. The measurement chain. The pilot begins with the processed firm- and fund-level scores from the legacy archive; the raw reports and the trained Word2Vec model are not in the archive, so the dictionary construction itself is taken as given in this post.*

That caveat is important for interpreting what we can and cannot replicate. The legacy archive contains firm-level disclosure rates, fund-level attention scores, holdings, fund performance, and regression controls, but not the 58,508 annual-report text segments or the trained embedding model. Our replication therefore starts *downstream* of the dictionary. This is a limitation of the pilot, but it also clarifies the agenda for the English phase: build the text measure from raw filings, keep the corpus and the model artefacts, and make the measurement reproducible rather than inheriting a pre-computed score.

Our sample follows the source paper's fund universe: open-end active equity funds, with holdings-weighted attention observed annually. The raw regression panel covers 1,640 funds over 2013–2023 (18,040 fund-year rows). The estimation sample is smaller because the dependent variable and controls are not available for every fund-year.

## Rebuilding the sample: three data traps

Before running any regression we had to decide what "the sample" actually is. Three features of the legacy files mattered.

**A duplicated year block.** Each fund-level attention workbook stores every year twice: a first block of year columns is empty, and a second block—stored as text—contains the populated values. A naive read leaves a sheet with 44 year columns and can silently join on the empty copy. We select the populated column for each year, melt the workbook to long format (fund, year, attention), and join on fund code and year. The short function below is the core of that step; the full cleaning path is in [`replication/reproduce_blog.py`](https://github.com/60777flowers/mfin7036-climate-risk-replication/blob/main/replication/reproduce_blog.py).

```python
import io
import zipfile
import pandas as pd

def load_attention(kind):
    """Long-format fund-year attention from the legacy archive."""
    path = f"数据汇总/气候风险披露数据/Fund_Disclosure_Rate_{kind}.xlsx"
    with zipfile.ZipFile("draft/数据汇总.zip") as archive:
        with archive.open(path) as handle:
            raw = pd.read_excel(io.BytesIO(handle.read()))

    selected = {}
    for year in range(2013, 2024):
        options = [c for c in raw.columns if str(c) == str(year)]
        # The populated copy is the one with non-missing observations.
        selected[year] = max(options, key=lambda c: raw[c].notna().sum())

    long = raw[["Code", *selected.values()]]
    long = long.rename(columns={column: year for year, column in selected.items()})
    long = long.melt(id_vars="Code", var_name="Year", value_name="CCE")
    long["CCE"] = pd.to_numeric(long["CCE"], errors="coerce")
    long["Year"] = long["Year"].astype(int)
    return long.dropna(subset=["CCE"])
```

Read as code, this is a small function. Read as a lesson, it is the difference between a sample of 2,799 rows and a silent join against 22 empty columns.

**Infinite values and missing controls.** Some log-size and fee observations are `inf` or `-inf`, consistent with log transformations applied upstream to non-positive values. We replace these with missing values before applying the complete-case filter. Figure 2 shows the funnel: 18,040 raw rows, 3,213 rows with an observed Carhart alpha, 2,805 rows with both alpha and controls, and 2,799 rows after merging fund attention. The final panel contains 437 funds. The published tables use 435 funds and 2,801 fund-year observations, so our reconstruction differs by two funds and two observations. We report the gap rather than tuning the sample to close it; the available processed panel is evidently a different vintage.

![Sample construction funnel]({static}/images/ClimateAlpha_01_sample-funnel.png)

*Figure 2. From the raw fund-year panel to the estimation sample. The bars show fund-year observations; the labels also show the number of funds.*

**A control whose name is not its definition.** The legacy panel stores a historical-performance control under the name `AlphaRnk`. Its distribution includes negative values and looks like a Jensen-alpha measure, not the 0–100 performance rank reported in the source paper's descriptive table. The paper's Table 3 and Table 4 are reproduced with this column, so we keep it as the archive's performance proxy—but we flag the mismatch instead of silently treating the label as a rank. If we were writing the final report from source, we would rebuild the control from the raw data and document the formula.

The estimation panel also has an unbalanced time dimension: funds enter as their data become available, so 2013 has only 36 fund-year observations while 2020–2023 have 436–437 each. That is not a defect—it is the cost of requiring a factor-model alpha and complete controls—but it means the two-way fixed effects are estimated from a panel that becomes much denser after 2018. Figure 3 shows the mean attention share by year in the estimation sample. Overall attention rises from 2.6% in 2013 to 6.2% in 2023; transition risk accounts for most of the level. Acute attention peaks in 2020 at 1.3%, the year of the pandemic, and then falls back toward 0.1%. The time-series pattern is a useful sanity check on the text measure: the measure moves in the way a climate-attention story would predict.

![Average fund-level climate attention by year]({static}/images/ClimateAlpha_01_cce-trends.png)

*Figure 3. Mean fund-level attention in the estimation sample, decomposed into acute physical, chronic physical, and transition risk. The black line is the overall measure; the components are stacked.*

## Does the baseline survive in our hands?

We estimate the source paper's two-way fixed-effects specification:

- dependent variable: annual Carhart four-factor alpha, in percentage points;
- explanatory variable: fund-level attention to one risk category, as a share of words;
- controls: log fund size and the historical-performance proxy;
- fixed effects: fund and year.

Table 1 compares our coefficients with the published Table 3. The full sample is 2,799 fund-year observations; standard errors are the default (non-clustered) ones, matching the inference reported in the paper. The replication is close. The overall coefficient is 2.709 (published: 2.734), acute physical is 24.538 (24.675), chronic physical is 7.662 (7.678), and transition is 2.719 (2.746). The t-statistics are almost identical, and the pattern is unchanged: acute attention is the strongest and chronic attention is indistinguishable from zero. The small coefficient differences are consistent with the two-observation sample difference and a different data vintage. We regard this as a replication of the published result on the archived processed data.

| Risk type | Our coefficient | Our t | Published coefficient | Published t |
|---|---:|---:|---:|---:|
| Overall | 2.709 | 2.74 | 2.734 | 2.77 |
| Acute physical | 24.538 | 3.33 | 24.675 | 3.34 |
| Chronic physical | 7.662 | 0.77 | 7.678 | 0.77 |
| Transition | 2.719 | 2.55 | 2.746 | 2.58 |

*Table 1. Baseline two-way fixed-effects results. N = 2,799 in every column; controls are log size and the historical-performance proxy. Default standard errors, clustered at the fund level in the check below.*

The core code is deliberately short. The snippet starts from the estimation panel written by the cleaning script and runs the same `PanelOLS` call used in the source paper's design.

```python
import pandas as pd
from linearmodels.panel import PanelOLS

# panel_acute.csv is written by replication/reproduce_blog.py from draft/数据汇总.zip
panel = pd.read_csv("replication/output/panel_acute.csv").set_index(["Code", "Year"])
model = PanelOLS(panel["Carhart_Alpha"], panel[["CCE", "Size", "AlphaRnk"]],
                 entity_effects=True, time_effects=True)
fit = model.fit()
print(round(fit.params["CCE"], 2))   # 24.54
print(round(fit.tstats["CCE"], 2))   # 3.33
print(round(model.fit(cov_type="clustered", cluster_entity=True).tstats["CCE"], 2))  # 3.03
```

The first printed number is the coefficient in Table 1; the second is the default t-statistic, and the third is the fund-clustered t-statistic that we discuss next. The full script — `python replication/reproduce_blog.py` — rebuilds the sample, runs the four regressions, and regenerates all five figures from the archived data, which is included in the [project repository](https://github.com/60777flowers/mfin7036-climate-risk-replication).

## What changed when we clustered the standard errors

The default `PanelOLS` covariance assumes independent errors. With 437 funds and up to 11 annual observations per fund, that assumption is not obvious: a fund's unobserved manager skill, style, and market exposure persist, so residuals are likely correlated within a fund. We therefore cluster the standard errors by fund. This is a simple check, but it changes how confidently we can tell the story.

The acute result survives: the t-statistic falls from 3.33 to 3.03 (p = 0.002). The overall and transition results do not: overall falls from 2.74 to 1.76 (p = 0.078) and transition from 2.55 to 1.61 (p = 0.107); chronic remains insignificant. In economic terms, a one-standard-deviation increase in acute attention—0.58 percentage points—is associated with about 0.14 percentage points of higher annual Carhart alpha, and the clustered 95% confidence interval excludes zero. For overall and transition attention, the confidence intervals include zero once the standard errors are clustered. Figure 4 shows both the economic magnitude and the change in precision.

![Economic magnitude and inference sensitivity]({static}/images/ClimateAlpha_01_inference.png)

*Figure 4. Left: implied change in annual Carhart alpha for a one-standard-deviation increase in attention, with fund-clustered 95% confidence intervals. Right: t-statistics under the default and fund-clustered standard errors.*

We do not read this as a rejection of the published finding. It is a reminder that a headline result can depend on a covariance choice that does not appear in the table. For our final project, we will report both sets of standard errors, state which one we believe is appropriate, and avoid describing an estimate as "significant" without saying how its precision was computed. If the English-text extension reproduces the acute result and not the aggregate result, that will be an important, informative pattern in its own right.

## Can we verify the portfolio aggregation?

The fund-level attention variable is not directly observed. It is built from the fund's holdings, the firm-level scores, and the portfolio weights. The legacy holdings file gives us the top-ten stock identifiers for each fund-year, but the archive does not contain the corresponding weight columns. We therefore cannot rebuild the exact fund-level measure, and we cannot independently verify the aggregation step.

As a diagnostic, we did something deliberately simple for 2023: for each fund, we took the ten disclosed stock identifiers, looked up each firm's 2023 overall disclosure score, and averaged the ten scores with equal weights. We then compared this equal-weighted reconstruction with the archived fund-level attention score. The two are positively related (Pearson correlation 0.52 across 1,297 funds), but the equal-weighted reconstruction is systematically higher—mean 0.154 versus 0.060—and far from the 45-degree line (Figure 5). This is not an alternative measure we would put in a regression. It is evidence that the information needed to reproduce the value-weighted aggregation is missing from the archive. A naive equal-weight proxy changes the economic object, so using it as a robustness check would confuse the reader.

![Archived fund attention vs. equal-weighted top-ten reconstruction]({static}/images/ClimateAlpha_01_aggregation-check.png)

*Figure 5. Archived fund-level attention versus an equal-weighted reconstruction from the 2023 top-ten holdings and firm-level scores. The dashed line is the 45-degree line; the equal-weighted reconstruction lies above it for most funds.*

For the English phase this becomes a design requirement rather than a post-hoc check: store the holdings weights, the stock-to-firm mapping, and the firm-year score together, and write the aggregation code at the same time as the measure. That way the fund-level variable can be rebuilt from source, and any discrepancy between our replication and the published measure can be traced to a specific input rather than to a missing file.

## What we take forward

The English phase changes the data and the measurement, not the economic question. We plan to build firm-level climate exposure from English-language corporate text, using a transparent dictionary-and-context procedure in the spirit of Sautner et al. (2023) and Li et al. (2024). The repository already includes selected Sautner et al. bigram lists and selected replication code as a methodological reference. We will map the resulting firm scores to fund holdings, run the same two-way fixed-effects design, and compare the magnitude and inference patterns with this Chinese pilot. The full report will also return to the performance-attribution question with a Brinson-style decomposition (Brinson, Hood, & Beebower, 1986) and to the structured-versus-non-structured fund heterogeneity reported by Yang and An (2026); neither is part of this short post.

Two practical lessons from the pilot will shape that work. First, preserve raw inputs. The most time-consuming part of this milestone was not the regression; it was working out which of two year columns was populated, whether a column named like a rank was actually an alpha, and whether a missing weight could be recovered. The script in `replication/reproduce_blog.py` is our attempt to make that route explicit: one command goes from the archived files to the sample, the table, and the figures. Second, treat inference as part of the result. A coefficient is a point estimate with a covariance assumption attached; when the assumption changes the story, the blog post—and the final paper—should say so.

For a replication exercise, matching the published coefficients is satisfying, but it is not the main lesson. The main lesson is that a number at the end of a pipeline is only as credible as the path that produced it. Our Chinese pilot has given us a working path, a benchmark, and a list of gaps. The English-text extension will test whether the economic pattern is robust to a different corpus, a different dictionary, and a different set of raw documents. That is the project we are looking forward to building.

## References

Barnett, M., Brock, W., & Hansen, L. P. (2020). Pricing uncertainty induced by climate change. *The Review of Financial Studies, 33*(3), 1024–1066. https://doi.org/10.1093/rfs/hhz144

Brinson, G. P., Hood, L. R., & Beebower, G. L. (1986). Determinants of portfolio performance. *Financial Analysts Journal, 42*(4), 39–44. https://doi.org/10.2469/faj.v42.n4.39

Carhart, M. M. (1997). On persistence in mutual fund performance. *The Journal of Finance, 52*(1), 57–82. https://doi.org/10.1111/j.1540-6261.1997.tb03808.x

Engle, R. F., Giglio, S., Kelly, B., Lee, H., & Stroebel, J. (2020). Hedging climate change news. *The Review of Financial Studies, 33*(3), 1184–1216. https://doi.org/10.1093/rfs/hhz072

Fama, E. F., & French, K. R. (1993). Common risk factors in the returns on stocks and bonds. *Journal of Financial Economics, 33*(1), 3–56. https://doi.org/10.1016/0304-405X(93)90023-5

Giglio, S., Kelly, B., & Stroebel, J. (2021). Climate finance. *Annual Review of Financial Economics, 13*, 15–36. https://doi.org/10.1146/annurev-financial-102620-103311

Hassan, T. A., Hollander, S., van Lent, L., & Tahoun, A. (2019). Firm-level political risk: Measurement and effects. *The Quarterly Journal of Economics, 134*(4), 2135–2202. https://doi.org/10.1093/qje/qjz021

Jensen, M. C. (1968). The performance of mutual funds in the period 1945–1964. *The Journal of Finance, 23*(2), 389–416. https://doi.org/10.1111/j.1540-6261.1968.tb00815.x

Li, Q., Shan, H., Tang, Y., & Yao, V. (2024). Corporate climate risk: Measurements and responses. *The Review of Financial Studies, 37*(6), 1778–1830. https://doi.org/10.1093/rfs/hhad094

Mikolov, T., Chen, K., Corrado, G., & Dean, J. (2013). Efficient estimation of word representations in vector space. *arXiv*. https://doi.org/10.48550/arXiv.1301.3781

Nordhaus, W. D. (1977). Economic growth and climate: The carbon dioxide problem. *The American Economic Review, 67*(1), 341–346.

Sautner, Z., van Lent, L., Vilkov, G., & Zhang, R. (2023). Firm-level climate change exposure. *The Journal of Finance, 78*(3), 1449–1498. https://doi.org/10.1111/jofi.13219

Yang, K., & An, X. (2026). The impact of climate risk attention on excess returns of actively managed funds. *Journal of Business Economics and Management, 27*(4), 781–800. https://doi.org/10.3846/jbem.2026.28069
