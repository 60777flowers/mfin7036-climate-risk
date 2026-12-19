---
Title: Mapping Climate Risk from Chinese Annual Reports to Fund Portfolios
Date: 2026-12-20 17:00
Category: Reflective Report
Tags: Group ClimateAlpha
---

By Group "ClimateAlpha"

*This is our first reflective blog post for the MFIN7036 project. Rather than summarizing a finished paper, it documents how our group built and stress-tested the first half of our pipeline: turning annual-report text into firm-level climate scores, debugging a deceptively messy fund-year panel, and checking whether the cleaned attention series behaves sensibly over time. Econometric inference, holdings-weight diagnostics, and our migration to English-language corporate text follow in our second post.*

## Why we started here—and why a Chinese pilot first

When our group chose to study whether climate-risk attention is reflected in mutual fund performance, we quickly realized the hardest part was not the finance theory—it was the measurement chain. Recent climate-finance work shows that investors care about both physical and transition risks (Engle et al., 2020; Giglio, Kelly, & Stroebel, 2021) and increasingly reads firm-level climate exposure directly off corporate text using dictionaries, bigrams, and embeddings (Sautner, van Lent, Vilkov, & Zhang, 2023; Li, Shan, Tang, & Yao, 2024). Connecting that text signal to actively managed fund performance—measured via Carhart (1997) four-factor alpha—requires linking four fragile layers: raw filings, keyword scoring, portfolio holdings weights, and fund-year performance regressions.

Because our final MFIN7036 project must use English-language text, our first instinct was to jump straight into scraping US filings. After mapping out the pipeline, we decided against doing everything at once: if a downstream regression behaves strangely, it is hard to tell whether the bug sits in the text scraper, the dictionary, the ticker-to-firm mapping, or the panel merge. Yang and An (2026) provide a published reference point and an open Chinese-market data bundle (`https://github.com/60777flowers/Chinese-Market-Climate-Risk-Attention---Data`) covering a climate dictionary, firm disclosure rates, fund holdings, fund returns, and factor data. Using that bundle as a controlled pilot lets us build our own reproducible scoring and cleaning code end to end—and surface real data pitfalls early—while we assemble the English corpus in parallel.

## From words to firm-level climate attention: a sanity check that surprised us

Figure 1 summarises the measurement chain we are testing. Firm-level exposure is a word share: climate-risk terms in an annual report divided by total Chinese words. The reference dictionary separates three channels—acute physical (180 terms), chronic physical (228 terms), and transition risk (513 terms)—built from seed words and Word2Vec (Mikolov et al., 2013) with manual review (921 validated terms in total; Yang & An, 2026). Fund-level attention is then a holdings-weighted average of those firm scores across a fund's top-ten holdings.

![The measurement chain from annual-report text to fund performance]({static}/images/ClimateAlpha_01_pipeline.png)

*Figure 1. From annual-report text to fund performance. This first post covers the text-identification layer and fund-year panel construction; our second post moves to performance regressions, inference checks, and the English corpus.*

In this pilot stage we deliberately reuse the published Chinese dictionary rather than retraining a Chinese Word2Vec model from scratch: because our final project must run on English text, our goal here is to validate the scoring mechanics and downstream panel pipeline first, and save custom dictionary construction and embedding expansion for the English corpus. Even though the public bundle already ships firm-level scores, we still wrote our own scoring function, since applying a dictionary reproducibly to raw text is the exact component we must own when moving to English filings. The snippet below parses the five lists in the dictionary, registers multi-word climate terms in `jieba` so they are not split apart during Chinese tokenization, and counts climate terms that appear within a 50-token window of a general risk word:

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

Running this function on the sample 2023 annual report in the bundle (Ping An Bank, 75,195 Chinese word tokens after stripping punctuation) returns 0.0013% acute physical, 0.0053% chronic physical, and 0.235% transition risk. That ordering—transition risk far ahead of physical risk—matches the full-sample pattern, which reassured us that our tokenization and denominator conventions lined up.

What surprised us, however, was the 50-token risk-word window: we expected it to filter out routine mentions of "green" or "energy" in product descriptions, yet in this report all 182 matched climate terms already sat within 50 tokens of a risk word. In other words, the small shares come from the denominator convention (all Chinese-character tokens with punctuation removed), not from the proximity filter. Even so, we decided to keep the window filter in our pipeline rather than simplifying it away—English 10-Ks and earnings calls contain plenty of promotional ESG language outside risk sections, and dropping the context filter based on a single bank's annual report would be a classic pilot-overfitting mistake.

## Cleaning the fund-year panel: where most of our time actually went

The bundle also includes firm-year overall disclosure rates for A-share firms (2002–2023; 5,674 rows in the raw firm file, covering 5,315 unique firm codes), four wide fund-level attention workbooks, top-ten holdings per fund-year, and a fund-year performance panel. In practice, turning those spreadsheets into a clean panel took far longer than writing the scoring function.

On our first attempt, merging the attention workbooks with the performance panel came back almost completely empty—with no Python exception and no warning. Tracking down that silent failure was our biggest debugging lesson of this stage. Inspecting the raw headers showed that each workbook stores every year twice: an empty block and a populated block. Depending on how columns are selected, a naive `pd.read_excel` lookup grabs the empty copy and quietly drops almost the entire sample during the inner join.

Rather than fixing the spreadsheets by hand in Excel (which breaks reproducibility the moment someone clones the repo), we encoded the check directly in `analysis/blog_analysis.py`: for each year from 2013 to 2023, `load_attention` scans all matching column candidates, selects the copy with the highest non-missing count, melts the result to `(Code, Year, CCE)`, and coerces values to numeric before merging. After requiring a Carhart alpha and complete controls, the panel contains 2,805 fund-year observations across 437 funds, and 2,799 observations after merging attention (growing from 36 fund-years in 2013 to 437 in 2023 as more funds accumulate the return history needed for factor-model estimation).

![Sample construction funnel]({static}/images/ClimateAlpha_01_sample-funnel.png)

*Figure 2. From the fund-year panel to the estimation sample.*

## Reading the time series: why one climate index is not enough

Before touching any regression, we plotted mean fund-level attention by year in the estimation sample (Figure 3) as a sanity check on the cleaned panel. Overall attention rises steadily from 2.6% of words in 2013 to 6.2% in 2023, driven primarily by transition risk. Acute physical attention behaves very differently: it peaks at 1.3% in 2020 and falls back toward 0.1% by 2022–2023.

![Average fund-level climate attention by year]({static}/images/ClimateAlpha_01_cce-trends.png)

*Figure 3. Mean fund-level attention in the estimation sample, decomposed into acute physical, chronic physical, and transition risk. The black line is the overall measure; the components are stacked.*

This single exploratory plot changed how we plan to model the English data. Early on, we considered using a single aggregate climate-attention index to keep our baseline regressions compact. Seeing transition risk dominate the long-run trend while acute physical risk spikes in specific years made clear that collapsing the three channels into one score would blend two very different signals—and likely dilute any economic effect tied to acute physical shocks.

## What we are tackling next—and the hurdles we already see

With the text-scoring layer and the cleaned panel verified end to end, our next post focuses on two questions: first, whether headline Carhart-alpha results survive once we cluster standard errors by fund and test how sensitive fund attention is to portfolio weighting; second, how we migrate the text pipeline to English corporate disclosures.

As we start the English phase, we already see two concrete technical risks we plan to guard against:

1. **Boilerplate noise in English filings**: adapting bigram and dictionary methods (Sautner et al., 2023; Li et al., 2024) to longer English 10-Ks or earnings transcripts risks picking up generic sustainability boilerplate. We plan to compare dictionary-only counts against context-windowed or embedding-expanded terms and inspect high-scoring excerpts manually rather than trusting summary statistics alone.
2. **Look-ahead bias and fallback targets**: fund returns must only be paired with corporate text that was publicly filed before the return window begins, and holdings weights need to be stored alongside the firm scores from day one. Because equity alpha is notoriously noisy out of sample, we are also keeping a fallback outcome—such as fund return volatility or active risk—ready if English-text alpha proves weak.

## References

Carhart, M. M. (1997). On persistence in mutual fund performance. *The Journal of Finance, 52*(1), 57–82. https://doi.org/10.1111/j.1540-6261.1997.tb03808.x

Engle, R. F., Giglio, S., Kelly, B., Lee, H., & Stroebel, J. (2020). Hedging climate change news. *The Review of Financial Studies, 33*(3), 1184–1216. https://doi.org/10.1093/rfs/hhz072

Giglio, S., Kelly, B., & Stroebel, J. (2021). Climate finance. *Annual Review of Financial Economics, 13*, 15–36. https://doi.org/10.1146/annurev-financial-102620-103311

Li, Q., Shan, H., Tang, Y., & Yao, V. (2024). Corporate climate risk: Measurements and responses. *The Review of Financial Studies, 37*(6), 1778–1830. https://doi.org/10.1093/rfs/hhad094

Mikolov, T., Chen, K., Corrado, G., & Dean, J. (2013). Efficient estimation of word representations in vector space. *arXiv*. https://doi.org/10.48550/arXiv.1301.3781

Sautner, Z., van Lent, L., Vilkov, G., & Zhang, R. (2023). Firm-level climate change exposure. *The Journal of Finance, 78*(3), 1449–1498. https://doi.org/10.1111/jofi.13219

Yang, K., & An, X. (2026). The impact of climate risk attention on excess returns of actively managed funds. *Journal of Business Economics and Management, 27*(4), 781–800. https://doi.org/10.3846/jbem.2026.28069
