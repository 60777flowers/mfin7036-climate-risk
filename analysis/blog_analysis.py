#!/usr/bin/env python
"""Climate-risk identification and fund-performance analysis for the
ClimateAlpha blog series (Blog 01 pipeline figures and Blog 02 inference and
holdings-diagnostic figures).

The script starts from the data bundle published with Yang, K. and An, X.
(2026), *The Impact of Climate Risk Attention on Excess Returns of Actively
Managed Funds*, Journal of Business Economics and Management, 27(4), 781-800
(https://github.com/60777flowers/Chinese-Market-Climate-Risk-Attention---Data).
It does four things:

1. reads the fund-year climate-attention workbooks and reduces them to a
   long-format panel (fund, year, attention);
2. merges them with the fund-year performance panel;
3. estimates the two-way fixed-effects regressions of annual Carhart alpha on
   attention;
4. writes the tables and figures used in the blog posts.

Run with:

    python analysis/blog_analysis.py

Set DATA_DIR to the cloned data repository if it is not next to this project.
"""

from __future__ import annotations

import io
import json
import zipfile
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from linearmodels.panel import PanelOLS
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = Path(__file__).resolve().parent.parent / "data-repo"
OUT_DIR = ROOT / "analysis" / "output"
IMG_DIR = ROOT / "blog" / "images"
OUT_DIR.mkdir(parents=True, exist_ok=True)
IMG_DIR.mkdir(parents=True, exist_ok=True)

NAVY = "#1f3864"
BLUE = "#2e75b6"
RED = "#c0504d"
GREEN = "#548235"
PURPLE = "#7030a0"
GREY = "#7f7f7f"
LIGHT = "#f3f6fa"

KINDS = [
    ("Overall", "overall"),
    ("Acute physical", "acute"),
    ("Chronic physical", "chronic"),
    ("Transition", "transition"),
]

# Coefficients (t-statistics) reported by Yang and An (2026), Table 3.
PUBLISHED = {
    "Overall": (2.734, 2.77),
    "Acute physical": (24.675, 3.34),
    "Chronic physical": (7.678, 0.77),
    "Transition": (2.746, 2.58),
}


def resolve_data_dir() -> Path:
    """Locate the cloned data repository."""
    global DATA_DIR
    candidates = [
        DATA_DIR,
        ROOT / "data-repo",
        ROOT.parent / "work" / "paper-data",
    ]
    for candidate in candidates:
        if (candidate / "Fund_Disclosure_Rate_overall.xlsx").exists():
            DATA_DIR = candidate
            return candidate
    return DATA_DIR


def load_attention(kind: str, years=range(2013, 2024)) -> pd.DataFrame:
    """Reduce a fund-level attention workbook to long format.

    The workbooks store every year twice: an empty block and a populated block.
    For each year we keep the copy with the most non-missing observations, then
    melt to (Code, Year, CCE).
    """
    raw = pd.read_excel(DATA_DIR / f"Fund_Disclosure_Rate_{kind}.xlsx")
    selected: dict[int, str] = {}
    for year in years:
        candidates = [column for column in raw.columns if str(column) == str(year)]
        if candidates:
            selected[year] = max(candidates, key=lambda c: raw[c].notna().sum())
    long = raw[["Code", *selected.values()]]
    long = long.rename(columns={column: year for year, column in selected.items()})
    long = long.melt(id_vars="Code", var_name="Year", value_name="CCE")
    long["CCE"] = pd.to_numeric(long["CCE"], errors="coerce")
    long["Year"] = long["Year"].astype(int)
    return long.dropna(subset=["CCE"])


def load_panel() -> pd.DataFrame:
    """Load the complete-case fund-year panel."""
    data = pd.read_csv(DATA_DIR / "analysis_data" / "fund_year_panel.csv")
    data["Code"] = data["Code"].astype(str)
    return data


def build_sample(kind: str) -> pd.DataFrame:
    return load_panel().merge(load_attention(kind), on=["Code", "Year"], how="inner")


def fit_panel(sample: pd.DataFrame, clustered: bool):
    data = sample.set_index(["Code", "Year"])
    model = PanelOLS(
        data["Carhart_Alpha"],
        data[["CCE", "Size", "AlphaRnk"]],
        entity_effects=True,
        time_effects=True,
    )
    if clustered:
        return model.fit(cov_type="clustered", cluster_entity=True)
    return model.fit()


def holdings_score() -> pd.DataFrame:
    """Equal-weighted fund-year attention rebuilt from holdings and firm scores."""
    firm = pd.read_csv(
        DATA_DIR / "analysis_data" / "firm_disclosure_rate_overall.csv"
    )
    holdings = pd.read_csv(DATA_DIR / "analysis_data" / "fund_holdings_top10.csv")
    mapping = firm.set_index(["full_code", "Year"])["Disclosure_rate"].to_dict()
    rows = []
    for _, row in holdings.iterrows():
        year = int(row["Year"])
        tickers = [t.strip() for t in str(row["top10_tickers"]).split(",") if t.strip()]
        values = [mapping[(t, year)] for t in tickers if (t, year) in mapping]
        if values:
            rows.append((row["Code"], year, float(np.mean(values)) / 100.0))
    return pd.DataFrame(rows, columns=["Code", "Year", "CCE_eq"])


def save_results() -> dict:
    panel = load_panel()
    rows = []
    samples = {}
    for label, kind in KINDS:
        sample = build_sample(kind)
        samples[label] = sample
        fit_default = fit_panel(sample, clustered=False)
        fit_cluster = fit_panel(sample, clustered=True)
        rows.append(
            {
                "risk_type": label,
                "kind": kind,
                "n_obs": int(fit_default.nobs),
                "n_funds": int(sample["Code"].nunique()),
                "beta": float(fit_default.params["CCE"]),
                "se": float(fit_default.std_errors["CCE"]),
                "t": float(fit_default.tstats["CCE"]),
                "p": float(fit_default.pvalues["CCE"]),
                "se_clustered": float(fit_cluster.std_errors["CCE"]),
                "t_clustered": float(fit_cluster.tstats["CCE"]),
                "p_clustered": float(fit_cluster.pvalues["CCE"]),
                "mean_cce": float(sample["CCE"].mean()),
                "sd_cce": float(sample["CCE"].std()),
                "r2": float(fit_default.rsquared),
                "r2_within": float(fit_default.rsquared_within),
                "published_beta": PUBLISHED[label][0],
                "published_t": PUBLISHED[label][1],
            }
        )
    results = pd.DataFrame(rows)
    results.to_csv(OUT_DIR / "fund_attention_results.csv", index=False)

    funnel = pd.DataFrame(
        [
            {"stage": "Fund-year rows in raw panel", "rows": len(panel), "funds": panel["Code"].nunique()},
            {
                "stage": "Rows with complete alpha and controls",
                "rows": len(panel.dropna()),
                "funds": panel["Code"].nunique(),
            },
            {
                "stage": "Merged with fund attention",
                "rows": int(results["n_obs"].iloc[0]),
                "funds": int(results["n_funds"].iloc[0]),
            },
        ]
    )
    funnel.to_csv(OUT_DIR / "sample_funnel.csv", index=False)

    by_year = []
    for label, kind in KINDS:
        by_year.append(samples[label].groupby("Year")["CCE"].mean().rename(label))
    pd.concat(by_year, axis=1).to_csv(OUT_DIR / "attention_by_year.csv")

    # Holdings-based equal-weight measure as an aggregation diagnostic.
    eq = holdings_score()
    sample = panel.merge(eq, on=["Code", "Year"], how="inner")
    data = sample.set_index(["Code", "Year"])
    fit = PanelOLS(
        data["Carhart_Alpha"],
        data[["CCE_eq", "Size", "AlphaRnk"]],
        entity_effects=True,
        time_effects=True,
    ).fit()
    fit_c = PanelOLS(
        data["Carhart_Alpha"],
        data[["CCE_eq", "Size", "AlphaRnk"]],
        entity_effects=True,
        time_effects=True,
    ).fit(cov_type="clustered", cluster_entity=True)
    diagnostic = pd.DataFrame(
        [
            {
                "n_obs": int(fit.nobs),
                "n_funds": int(sample["Code"].nunique()),
                "beta": float(fit.params["CCE_eq"]),
                "t": float(fit.tstats["CCE_eq"]),
                "t_clustered": float(fit_c.tstats["CCE_eq"]),
                "p_clustered": float(fit_c.pvalues["CCE_eq"]),
            }
        ]
    )
    diagnostic.to_csv(OUT_DIR / "holdings_measure_results.csv", index=False)

    summary = {
        "panel_rows": int(len(panel)),
        "panel_funds": int(panel["Code"].nunique()),
        "estimation_rows": int(results["n_obs"].iloc[0]),
        "estimation_funds": int(results["n_funds"].iloc[0]),
        "holdings_measure": diagnostic.to_dict(orient="records")[0],
        "baseline": results.to_dict(orient="records"),
    }
    (OUT_DIR / "blog_results.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    return summary


def make_pipeline_figure() -> None:
    fig, ax = plt.subplots(figsize=(10.5, 5.8))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 62)
    ax.axis("off")
    boxes = [
        (2, 42, 26, 14, "A-share annual reports\n(2003–2023)", "Text corpus"),
        (37, 42, 26, 14, "Climate dictionary\nacute / chronic / transition", "Measurement"),
        (72, 42, 26, 14, "Firm-year attention\nCCE$_{i,t}$ = climate words / words", "Firm exposure"),
        (2, 8, 26, 14, "Fund holdings & weights\n$w_{i,j,t}$", "Portfolio link"),
        (37, 8, 26, 14, "Fund-year attention\nCCE$_{j,t}$ = $\\sum_i w_{i,j,t}$ CCE$_{i,t}$", "Fund attention"),
        (72, 8, 26, 14, "Carhart alpha &\ntwo-way FE panel", "Outcome & design"),
    ]
    for x, y, w, h, title, tag in boxes:
        ax.add_patch(
            FancyBboxPatch(
                (x, y), w, h,
                boxstyle="round,pad=0.6,rounding_size=1.2",
                linewidth=1.2, edgecolor=NAVY, facecolor=LIGHT,
            )
        )
        ax.text(x + w / 2, y + h / 2 + 1.2, title, ha="center", va="center",
                fontsize=9.5, color=NAVY, fontweight="bold")
        ax.text(x + w / 2, y + 1.5, tag.upper(), ha="center", va="center",
                fontsize=7.2, color=GREY)

    def arrow(start, end, rad=0.0):
        ax.add_patch(FancyArrowPatch(
            start, end, connectionstyle=f"arc3,rad={rad}",
            arrowstyle="-|>", mutation_scale=13, linewidth=1.3, color=BLUE,
        ))

    arrow((28, 49), (37, 49))
    arrow((63, 49), (72, 49))
    arrow((85, 42), (63, 16), rad=-0.15)
    arrow((28, 15), (37, 15))
    arrow((63, 15), (72, 15))
    ax.text(50, 59, "From disclosure text to fund performance: the measurement chain",
            ha="center", va="center", fontsize=12, color=NAVY, fontweight="bold")
    fig.tight_layout()
    fig.savefig(IMG_DIR / "ClimateAlpha_01_pipeline.png", dpi=220, bbox_inches="tight")
    plt.close(fig)


def make_funnel_figure() -> None:
    funnel = pd.read_csv(OUT_DIR / "sample_funnel.csv")
    labels = [
        "Raw fund-year panel",
        "Complete alpha + controls",
        "Merged with fund attention",
    ]
    values = funnel["rows"].tolist()
    funds = funnel["funds"].tolist()
    fig, ax = plt.subplots(figsize=(8.8, 3.9))
    y = np.arange(len(labels))
    bars = ax.barh(y, values, color=[BLUE, BLUE, NAVY], height=0.52)
    ax.set_yticks(y, labels)
    ax.invert_yaxis()
    ax.set_xlabel("Fund-year observations")
    ax.set_xlim(0, max(values) * 1.18)
    ax.grid(axis="x", color="#dddddd", linewidth=0.7)
    ax.set_axisbelow(True)
    for bar, value, fund in zip(bars, values, funds):
        ax.text(bar.get_width() + max(values) * 0.012,
                bar.get_y() + bar.get_height() / 2,
                f"{value:,}  ({fund:,} funds)", va="center", fontsize=9, color=NAVY)
    ax.set_title("Estimation sample: 2,799 fund-year observations across 437 funds",
                 loc="left", fontsize=12, color=NAVY, fontweight="bold")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(IMG_DIR / "ClimateAlpha_01_sample-funnel.png", dpi=220, bbox_inches="tight")
    plt.close(fig)


def make_trend_figure() -> None:
    data = pd.read_csv(OUT_DIR / "attention_by_year.csv", index_col=0)
    fig, ax = plt.subplots(figsize=(9.6, 4.8))
    years = data.index.astype(int)
    ax.stackplot(years, data["Acute physical"], data["Chronic physical"], data["Transition"],
                 labels=["Acute physical", "Chronic physical", "Transition"],
                 colors=[RED, GREEN, PURPLE], alpha=0.75)
    ax.plot(years, data["Overall"], color=NAVY, linewidth=2.2, marker="o",
            markersize=3.5, label="Overall measure")
    ax.set_xlabel("Year")
    ax.set_ylabel("Mean fund-level climate attention (share of words)")
    ax.set_title("Fund-level climate attention over time: transition risk dominates the text",
                 loc="left", fontsize=12, color=NAVY, fontweight="bold")
    ax.legend(loc="upper left", frameon=False, fontsize=8.5, ncol=2)
    ax.grid(axis="y", color="#dddddd", linewidth=0.7)
    ax.set_axisbelow(True)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(IMG_DIR / "ClimateAlpha_01_cce-trends.png", dpi=220, bbox_inches="tight")
    plt.close(fig)


def make_inference_figure(results: pd.DataFrame) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(10.8, 4.5),
                             gridspec_kw={"width_ratios": [1.15, 1]})
    order = ["Overall", "Acute physical", "Chronic physical", "Transition"]
    data = results.set_index("risk_type").loc[order]
    ax = axes[0]
    y = np.arange(len(data))
    beta = data["beta"].astype(float)
    sd = data["sd_cce"].astype(float)
    se = data["se_clustered"].astype(float)
    effect = beta * sd
    low = effect - 1.96 * se * sd
    high = effect + 1.96 * se * sd
    ax.errorbar(effect, y, xerr=[effect - low, high - effect], fmt="o",
                color=NAVY, ecolor=BLUE, elinewidth=1.5, capsize=4, markersize=6)
    ax.axvline(0, color=GREY, linewidth=0.9, linestyle="--")
    ax.set_yticks(y, order)
    ax.invert_yaxis()
    ax.set_xlabel("Implied change in annual Carhart alpha (pp)\nfor a one-SD increase in attention")
    ax.set_title("Economic magnitude (clustered 95% CI)", loc="left", fontsize=10.5, color=NAVY)
    ax.grid(axis="x", color="#dddddd", linewidth=0.7)
    ax.set_axisbelow(True)
    ax.spines[["top", "right"]].set_visible(False)

    ax = axes[1]
    width = 0.36
    ax.barh(y - width / 2, data["t"].astype(float), height=width, color=BLUE,
            label="Default SE")
    ax.barh(y + width / 2, data["t_clustered"].astype(float), height=width, color=RED,
            label="Clustered by fund")
    ax.axvline(1.96, color=GREY, linewidth=1.0, linestyle="--", label="5% threshold")
    ax.set_yticks(y, [])
    ax.invert_yaxis()
    ax.set_xlabel("t-statistic")
    ax.set_title("Precision changes with inference choice", loc="left",
                 fontsize=10.5, color=NAVY)
    ax.legend(loc="lower right", frameon=False, fontsize=8)
    ax.grid(axis="x", color="#dddddd", linewidth=0.7)
    ax.set_axisbelow(True)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(IMG_DIR / "ClimateAlpha_02_inference.png", dpi=220, bbox_inches="tight")
    plt.close(fig)


def make_holdings_figure() -> None:
    eq = holdings_score()
    fund = load_attention("overall").rename(columns={"CCE": "fund_cce"})
    merged = eq.merge(fund, on=["Code", "Year"], how="inner")
    corr = merged["CCE_eq"].corr(merged["fund_cce"])
    fig, ax = plt.subplots(figsize=(6.4, 5.4))
    ax.scatter(merged["fund_cce"], merged["CCE_eq"], s=10, alpha=0.3,
               color=BLUE, edgecolors="none")
    upper = max(merged["fund_cce"].max(), merged["CCE_eq"].max())
    ax.plot([0, upper], [0, upper], color=GREY, linestyle="--", linewidth=1.0,
            label="45° line")
    ax.set_xlim(0, upper * 1.03)
    ax.set_ylim(0, upper * 1.03)
    ax.set_xlabel("Fund-level climate attention (share of words)")
    ax.set_ylabel("Holdings-based attention (equal weights)")
    ax.set_title("Fund-level attention vs. a holdings-based reconstruction",
                 loc="left", fontsize=11, color=NAVY, fontweight="bold")
    ax.text(0.04, 0.90, f"n = {len(merged):,} fund-years   Pearson r = {corr:.2f}",
            transform=ax.transAxes, fontsize=9, color=NAVY)
    ax.legend(loc="lower right", frameon=False, fontsize=8.5)
    ax.grid(color="#eeeeee", linewidth=0.6)
    ax.set_axisbelow(True)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(IMG_DIR / "ClimateAlpha_02_aggregation-check.png", dpi=220, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    resolve_data_dir()
    summary = save_results()
    results = pd.read_csv(OUT_DIR / "fund_attention_results.csv")
    make_pipeline_figure()
    make_funnel_figure()
    make_trend_figure()
    make_inference_figure(results)
    make_holdings_figure()

    print("Saved results to:", OUT_DIR)
    print("Saved figures to:", IMG_DIR)
    print("\nFund attention and Carhart alpha:")
    print(results[["risk_type", "n_obs", "beta", "t", "t_clustered", "published_beta", "published_t"]].round(3).to_string(index=False))
    print("\nHoldings-based measure:", summary["holdings_measure"])


if __name__ == "__main__":
    main()
