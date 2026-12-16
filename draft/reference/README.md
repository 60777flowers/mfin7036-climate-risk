# Reference Materials

This folder contains selected reference materials copied from `D:\大三上\论文投稿` for the English-text extension phase.

## `sautner2023/`

Selected files from the replication package of Sautner, van Lent, Vilkov & Zhang (2023), *Firm-Level Climate Change Exposure* (Journal of Finance):

- `README.pdf`
- Stata / Python / MATLAB replication code (`.do`, `.py`, `.m`)
- English climate-risk bigram lists:
  - `bigrams_07222021.pkl` — 9,641 bigrams
  - `opportunity_bigrams_4.pkl` — 2,710
  - `physical_bigrams_4.pkl` — 51
  - `regulatory_bigrams_4.pkl` — 251
- Small pseudo-data / format examples:
  - `pseudo_firmquarter_scores.csv`
  - `pseudo_firmquarter_seed_score.csv`
  - `pseudo_transcript_score.csv`
  - `sic2.xlsx`

Large third-party data files (e.g. `.h5`, `.dta`, full pseudo-transcripts) and audit files were **not** copied into this repository. The package's data are pseudo-data for format/code illustration only; check the original terms before redistributing anything.

Useful for the final English version as a methodological reference: it shows how to score English corporate text for climate-change exposure using bigram lists. It is firm-level / earnings-call based and does not contain Word2Vec code or fund-level data.
