---
Title: Mapping Climate Risk from Chinese Annual Reports to Fund Portfolios
Date: 2026-12-20 17:00
Category: Reflective Report
Tags: Group ClimateAlpha
---

By Group "ClimateAlpha"

*This is our first blog post for the MFIN7036 project. It documents the first stage of our work: identifying climate-risk language in Chinese annual reports with an existing climate-risk dictionary, and tracing how that firm-level signal maps onto the portfolios of actively managed equity funds. We write about the data decisions, the code we built, and the questions the results raise. The final project moves to English-language text, as required by the course.*

## The question and its lineage

Climate change entered economics as a long-run growth problem (Nordhaus, 1977) and has since become a pricing question. The physical channel is developed by Barnett, Brock, and Hansen (2020) and Giglio, Kelly, and Stroebel (2021); the transition channel, and the way investors hedge climate news, by Engle, Giglio, Kelly, Lee, and Stroebel (2020). A related literature asks whether *attention* to climate risk is reflected in asset prices. Because attention is not directly observable, it is increasingly read off text: Hassan, Hollander, van Lent, and Tahoun (2019) measure firm-level political risk from earnings calls, Sautner, van Lent, Vilkov, and Zhang (2023) build a climate dictionary from bigrams and word embeddings, and Li, Shan, Tang, and Yao (2024) construct a corporate climate-risk measure from disclosures.

The fund-performance literature supplies the other half. Jensen (1968) treats the intercept of a factor regression as abnormal performance, Fama and French (1993) supply the three-factor benchmark, and Carhart (1997) adds momentum. Our project sits where the two lineages meet: we take a firm-level climate-risk language signal, aggregate it to the fund through holdings, and ask whether the resulting fund-level attention is associated with subsequent Carhart alpha. Yang and An (2026) provide both the economic setting and an open data bundle for this question; their paper is our reference point, and their data are the public inputs to our identification code. What we add here is the measurement code that turns annual-report text into firm scores using their dictionary, and the analysis code that turns fund portfolios into fund-year attention and relates it to performance. The data bundle is available at https://github.com/60777flowers/Chinese-Market-Climate-Risk-Attention---Data.

Why Chinese data first? The measurement chain—text to firm exposure, firm exposure to portfolio exposure, portfolio exposure to performance—has the same economic logic in any language, and the Chinese data give us a complete public starting point: a risk dictionary, firm-year disclosure rates, fund holdings, fund returns, and factor data. It lets us test the chain end to end while the English corpus is being assembled for our final project. This post is the diary of that test.

## From words to firm-level climate attention

Figure 1 summarises the chain. Firm-level exposure is a word share: the number of climate-risk terms in an annual report divided by the number of Chinese words in the report. The dictionary identifies three types of risk—acute physical, chronic physical, and transition—using seed words and Word2Vec (Mikolov et al., 2013), with manual review of the most ambiguous terms. Yang and An (2026) report 921 validated keywords: 180 acute physical, 228 chronic physical, and 513 transition. Fund attention is then a holdings-weighted average of the firm scores, using the fund's top-ten holdings.

![The measurement chain from annual-report text to fund performance]({static}/images/ClimateAlpha_01_pipeline.png)

*Figure 1. From annual-report text to fund performance. Our identification code starts at the left of this chain; the final project will rebuild the text layer from raw English filings.*

The dictionary itself is distributed with the data bundle (Figure 1 picks up at the firm-level score). To make the text layer runnable for our English extension, we wrote the identification step that takes a converted annual report and the dictionary and returns the share of words belonging to each risk category. The function below is the core of that step: it loads the five lists in the dictionary file, tokenizes the Chinese text with `jieba` after registering multi-word climate terms as user words, and counts terms that fall within a 50-token window of a general risk word.

```python
import re
import jieba

def load_dictionary(path):
    """Parse the five comma-separated lists into sets of terms."""
    lists = {}
    for line in open(path, encoding="utf-8"):
        label, _, body = line.partition("：")
        lists[label.strip()] = {t.strip() for t in body.split(",") if t.strip()}
    return lists

def score_report(text, dictionary, window=50):
    """Return climate-word share (%) by risk type for one annual report."""
    risk_words = dictionary["风险词汇"]
    for terms in dictionary.values():
        for term in terms:
            jieba.add_word(term)
    tokens = [w for w in jieba.cut(re.sub(r"[^\u4e00-\u9fa5]", "", text)) if w.strip()]
    risk_positions = [i for i, w in enumerate(tokens) if w in risk_words]

    shares = {}
    for label in ("急性物理风险", "慢性物理风险", "转型风险"):
        positions = [
            i for i, w in enumerate(tokens)
            if w in dictionary[label]
            and any(abs(i - r) <= window for r in risk_positions)
        ]
        shares[label] = len(positions) / len(tokens) * 100
    return shares

dictionary = load_dictionary("climate_risk_dictionary.txt")
text = open("sample_annual_report_000001_2023.txt", encoding="utf-8").read()
print(score_report(text, dictionary))
```

On the one converted 2023 annual report in the data bundle (Ping An Bank, 75,195 Chinese word tokens after punctuation is removed), the function returns 0.0013% acute physical, 0.0053% chronic physical, and 0.235% transition risk. The ordering—transition far above physical risk—is what the full firm-year sample shows on average, and it is a useful sanity check on the scoring: a raw keyword count would count every mention of "green" or "energy" as climate risk, including routine descriptions of products and operations. Here the window requirement changes nothing for this report—all 182 climate terms in the sample are already within 50 tokens of a risk word—so the small numbers are driven by the tokenization convention (Chinese characters only, punctuation removed) rather than by the filter. We keep the filter because it is the definition in the literature and because the English text may not share that property. The code is deliberately modest in scope: it begins from the dictionary and the firm-year scores in the public data bundle and makes the *application* of the dictionary to a text reproducible, which is the part of the chain our English project needs to control.

The identification code therefore begins from the dictionary and scores new texts; the English phase extends it to a new corpus and evaluates whether the resulting measure preserves the economic patterns documented here.

## The fund-year panel and the sample we can use

The analysis bundle contains firm-year overall disclosure rates for 5,674 A-share firms (2002–2023), fund-level attention for four risk categories, top-ten holdings for each fund-year, and a fund-year performance panel. We reduce the four wide attention workbooks to long format (fund, year, attention) and merge them with the panel. The panel already requires a Carhart alpha and controls: 2,805 fund-year observations for 437 funds after filtering, and 2,799 observations after merging attention. The sample becomes denser over time, from 36 fund-year observations in 2013 to 437 in 2023, because a factor-model alpha and complete controls are only available for funds with enough history.

![Sample construction funnel]({static}/images/ClimateAlpha_01_sample-funnel.png)

*Figure 2. From the fund-year panel to the estimation sample.*

## What the fund-level attention looks like

Figure 3 plots mean fund-level attention by year in the estimation sample. Overall attention rises from 2.6% of words in 2013 to 6.2% in 2023, with transition risk accounting for most of the level. Acute attention peaks at 1.3% in 2020 and falls back toward 0.1% by 2022–2023. The time-series pattern is a useful check on the measurement: it moves in the way a climate-attention story would predict, and it shows why the three risk types should be analysed separately rather than as one index.

![Average fund-level climate attention by year]({static}/images/ClimateAlpha_01_cce-trends.png)

*Figure 3. Mean fund-level attention in the estimation sample, decomposed into acute physical, chronic physical, and transition risk. The black line is the overall measure; the components are stacked.*

## Attention and Carhart alpha

We estimate a two-way fixed-effects model:

- dependent variable: annual Carhart four-factor alpha, in percentage points;
- explanatory variable: fund-level attention to one risk category, as a share of words;
- controls: log fund size and a historical-performance proxy;
- fixed effects: fund and year.

Table 1 reports our estimates alongside the values in Yang and An (2026). The full sample is 2,799 fund-year observations. The pattern is the one the literature describes: acute physical attention carries the strongest positive coefficient (24.54), transition attention is positive but smaller (2.72), and chronic physical attention is indistinguishable from zero (7.66, t = 0.77).

| Risk type | Our coefficient | Our t | Yang & An (2026) coefficient | Their t |
|---|---:|---:|---:|---:|
| Overall | 2.709 | 2.74 | 2.734 | 2.77 |
| Acute physical | 24.538 | 3.33 | 24.675 | 3.34 |
| Chronic physical | 7.662 | 0.77 | 7.678 | 0.77 |
| Transition | 2.719 | 2.55 | 2.746 | 2.58 |

*Table 1. Two-way fixed-effects estimates. N = 2,799 in every column; controls are log size and the historical-performance proxy. Standard errors are the default ones.*

The regression snippet is short enough to run from the public data bundle:

```python
import pandas as pd
from linearmodels.panel import PanelOLS

panel = pd.read_csv("analysis_data/fund_year_panel.csv")
attention = pd.read_csv("analysis_data/fund_attention_long.csv")  # built from workbook
sample = panel.merge(attention[attention["kind"] == "acute"], on=["Code", "Year"])
sample = sample.set_index(["Code", "Year"])
fit = PanelOLS(sample["Carhart_Alpha"], sample[["CCE", "Size", "AlphaRnk"]],
               entity_effects=True, time_effects=True).fit()
print(round(fit.params["CCE"], 2))   # 24.54
```

## Inference is part of the result

The default `PanelOLS` covariance assumes independent errors. With 437 funds and up to 11 annual observations per fund, a fund's unobserved manager skill, style, and market exposure persist, so residuals are likely correlated within a fund. We therefore cluster the standard errors by fund. This check changes how confidently we can tell the story.

The acute result survives: its t-statistic falls from 3.33 to 3.03 (p = 0.002). Overall attention falls from t = 2.74 to 1.76 (p = 0.078) and transition attention from 2.55 to 1.61 (p = 0.107); chronic attention remains insignificant. In economic terms, a one-standard-deviation increase in acute attention—0.58 percentage points—is associated with about 0.14 percentage points of higher annual Carhart alpha, and the clustered 95% confidence interval excludes zero. For overall and transition attention, the confidence intervals include zero once the standard errors are clustered. Figure 4 shows both the economic magnitude and the change in precision.

![Economic magnitude and inference sensitivity]({static}/images/ClimateAlpha_01_inference.png)

*Figure 4. Left: implied change in annual Carhart alpha for a one-standard-deviation increase in attention, with fund-clustered 95% confidence intervals. Right: t-statistics under the default and fund-clustered standard errors.*

We do not read this as a rejection of the earlier finding. A headline result can depend on a covariance choice that does not appear in the table, and reporting both sets of standard errors makes that dependence visible. For our final project we will pre-commit to the inference we believe is appropriate and report the alternative alongside it.

## Can we rebuild the fund-level measure from holdings?

The fund-level attention variable is not directly observed: it is a holdings-weighted average of the firm-level scores. The public bundle gives us the top-ten stock identifiers for each fund-year and the firm-year scores, so we can construct an alternative fund-level measure directly from holdings. As a diagnostic, we took the holdings-based route—for each fund-year, look up the ten stocks' firm scores and average them with equal weights—and compared the result with the fund-level attention file.

![Fund-level attention vs. a holdings-based reconstruction]({static}/images/ClimateAlpha_01_aggregation-check.png)

*Figure 5. Fund-level attention versus an equal-weighted reconstruction from the top-ten holdings and firm-level scores. The dashed line is the 45-degree line.*

The two measures are positively related (Pearson correlation 0.63 across 5,612 fund-years), but the equal-weighted reconstruction is systematically higher—it gives a U-shaped cloud above the 45-degree line for most funds—because the equal-weighted average overweights small positions relative to the value-weighted fund measure. This is not an alternative measure we would put in a regression; it is evidence that the aggregation weights matter. (A regression using the equal-weighted measure gives a positive overall coefficient of 2.08, t = 3.12 with fund-clustered standard errors, so the direction of the economic relationship survives, but the level does not.) The comparison makes a design point for the English phase: store the holdings weights, the stock-to-firm mapping, and the firm-year score together, and write the aggregation code at the same time as the measure.

## What we take forward

The English phase changes the corpus and the text layer, not the economic question. We plan to build firm-level climate exposure from English-language corporate text, using a transparent dictionary-and-context procedure in the spirit of Sautner et al. (2023) and Li et al. (2024). The repository already includes selected Sautner et al. bigram lists and selected reference code as a methodological reference. We will map the resulting firm scores to fund holdings, run the same two-way fixed-effects design, and compare the magnitude and inference patterns with this Chinese pilot. The full report will also return to the performance-attribution question with a Brinson-style decomposition (Brinson, Hood, & Beebower, 1986) and to the structured-versus-non-structured fund heterogeneity reported by Yang and An (2026); neither is part of this short post.

Two lessons from this stage will shape that work. First, preserve raw inputs. The most time-consuming part of the data work was not the regression; it was working out that the attention workbooks store every year twice and that the populated copy is stored as text. The analysis script in `analysis/blog_analysis.py` makes that route explicit: one command goes from the data bundle to the sample, the table, and the five figures. Second, treat inference as part of the result. A coefficient is a point estimate with a covariance assumption attached; when the assumption changes the story, the blog post—and the final paper—should say so.

The next stage is to ask whether the economic pattern is robust to a different corpus, a different dictionary, and a different set of raw documents. That is the project we are looking forward to building.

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
