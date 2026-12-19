---
Title: Mapping Climate Risk from Chinese Annual Reports to Fund Portfolios
Date: 2026-12-20 17:00
Category: Reflective Report
Tags: Group ClimateAlpha
---

By Group "ClimateAlpha"

*This is our first blog post for the MFIN7036 project. It documents the measurement and data-pipeline stage of our work: identifying climate-risk language in Chinese annual reports with an existing climate-risk dictionary, cleaning and merging the fund-year attention workbooks, and checking whether the resulting portfolio-level series behaves sensibly over time. Econometric inference, holdings-aggregation diagnostics, and our migration to English-language corporate text follow in our second post.*

## The question and its lineage

Climate change entered economics as a long-run growth problem (Nordhaus, 1977) and has since become a pricing question. The physical channel is developed by Barnett, Brock, and Hansen (2020) and Giglio, Kelly, and Stroebel (2021); the transition channel, and the way investors hedge climate news, by Engle, Giglio, Kelly, Lee, and Stroebel (2020). A related literature asks whether *attention* to climate risk is reflected in asset prices. Because attention is not directly observable, it is increasingly read off text: Hassan, Hollander, van Lent, and Tahoun (2019) measure firm-level political risk from earnings calls, Sautner, van Lent, Vilkov, and Zhang (2023) build a climate dictionary from bigrams and word embeddings, and Li, Shan, Tang, and Yao (2024) construct a corporate climate-risk measure from disclosures.

The fund-performance literature supplies the other half. Jensen (1968) treats the intercept of a factor regression as abnormal performance, Fama and French (1993) supply the three-factor benchmark, and Carhart (1997) adds momentum. Our project sits where the two lineages meet: we take a firm-level climate-risk language signal, aggregate it to the fund through holdings, and ask whether the resulting fund-level attention is associated with subsequent Carhart alpha. Yang and An (2026) provide both the economic setting and an open data bundle for this question; their paper is our reference point, and their data are the public inputs to our identification code. What we build in this first stage is the reproducible measurement code that turns annual-report text into firm scores using their dictionary, together with the data-cleaning pipeline that turns the published fund workbooks into an analysis-ready panel. The data bundle is available at https://github.com/60777flowers/Chinese-Market-Climate-Risk-Attention---Data.

Why Chinese data first? The measurement chain—text to firm exposure, firm exposure to portfolio exposure, portfolio exposure to performance—has the same economic logic in any language, and the Chinese data give us a complete public starting point: a risk dictionary, firm-year disclosure rates, fund holdings, fund returns, and factor data. It lets us test the text-to-panel pipeline end to end while the English corpus is being assembled for our final project. This post is the diary of that first stage.

## From words to firm-level climate attention

Figure 1 summarises the full measurement chain. Firm-level exposure is a word share: the number of climate-risk terms in an annual report divided by the number of Chinese words in the report. The dictionary identifies three types of risk—acute physical, chronic physical, and transition—using seed words and Word2Vec (Mikolov et al., 2013), with manual review of the most ambiguous terms. Yang and An (2026) report 921 validated keywords: 180 acute physical, 228 chronic physical, and 513 transition. Fund attention is then a holdings-weighted average of the firm scores, using the fund's top-ten holdings.

![The measurement chain from annual-report text to fund performance]({static}/images/ClimateAlpha_01_pipeline.png)

*Figure 1. From annual-report text to fund performance. This first post covers the text-identification layer and fund-year panel construction; our second post moves to the performance regressions, inference checks, and the English corpus.*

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

## The fund-year panel and preprocessing lessons

The analysis bundle contains firm-year overall disclosure rates for A-share firms (2002–2023; 5,674 rows in the raw firm file, covering 5,315 unique firm codes), fund-level attention for four risk categories, top-ten holdings for each fund-year, and a fund-year performance panel. Turning those raw spreadsheets into an estimation panel turned out to be the most time-consuming part of this stage. When we first loaded the four wide fund-level attention workbooks, every merge came back nearly empty. Inspecting the column headers revealed why: each workbook stores every year twice—an empty block and a populated block—so depending on how columns are selected, a naive `pd.read_excel` lookup picks up the empty copy and leaves the merge silently empty.

To make the cleaning reproducible rather than manual, our script in `analysis/blog_analysis.py` explicitly scans all candidate columns for each year (2013–2023), keeps the copy with the most non-missing observations, melts the table to `(Code, Year, CCE)`, and coerces values to numeric before merging with the performance panel. The panel already requires a Carhart alpha and complete controls: 2,805 fund-year observations for 437 funds after filtering, and 2,799 observations after merging attention. The sample becomes denser over time, from 36 fund-year observations in 2013 to 437 in 2023, because a factor-model alpha and complete controls are only available for funds with enough history.

![Sample construction funnel]({static}/images/ClimateAlpha_01_sample-funnel.png)

*Figure 2. From the fund-year panel to the estimation sample.*

## What the fund-level attention looks like

Figure 3 plots mean fund-level attention by year in the estimation sample. Overall attention rises from 2.6% of words in 2013 to 6.2% in 2023, with transition risk accounting for most of the level. Acute attention peaks at 1.3% in 2020 and falls back toward 0.1% by 2022–2023. The time-series pattern is a useful validation check on the cleaned panel: it moves in the way a climate-attention story would predict, and it shows why the three risk types should be analysed separately rather than collapsed into a single index.

![Average fund-level climate attention by year]({static}/images/ClimateAlpha_01_cce-trends.png)

*Figure 3. Mean fund-level attention in the estimation sample, decomposed into acute physical, chronic physical, and transition risk. The black line is the overall measure; the components are stacked.*

## What comes next

With the text-scoring function and the cleaned fund-year panel verified end to end, our next post tackles two questions. First, once we take this panel into a two-way fixed-effects regression against Carhart alpha, how much of the headline result survives when we cluster standard errors by fund or try to reconstruct fund attention directly from top-ten holdings? Second, how do those measurement and inference lessons carry over when we replace the Chinese annual-report pilot with our English-language corporate corpus, building an English climate-risk measure in the spirit of Sautner et al. (2023) and Li et al. (2024)?

## References

Barnett, M., Brock, W., & Hansen, L. P. (2020). Pricing uncertainty induced by climate change. *The Review of Financial Studies, 33*(3), 1024–1066. https://doi.org/10.1093/rfs/hhz144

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
