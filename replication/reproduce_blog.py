#!/usr/bin/env python
"""Reproduce the tables and figures in the first ClimateAlpha blog post.

Run from anywhere:

    python replication/reproduce_blog.py

The script reads the legacy processed files from ``draft/数据汇总.zip`` so the
blog's numbers can be regenerated without extracting the archive.  It writes
small CSV/JSON summaries to ``replication/output/`` and blog figures to
``blog/images/``.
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
ZIP_PATH = ROOT / "draft" / "数据汇总.zip"
OUT_DIR = ROOT / "replication" / "output"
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

# Published Table 3 coefficients (t-statistics) in Yang & An (2026).
PAPER = {
    "Overall": (2.734, 2.77),
    "Acute physical": (24.675, 3.34),
    "Chronic physical": (7.678, 0.77),
    "Transition": (2.746, 2.58),
}


def read_xlsx_member(member: str) -> pd.DataFrame:
    """Read one Excel member from the legacy data archive."""
    with zipfile.ZipFile(ZIP_PATH) as archive:
        with archive.open(member) as handle:
            return pd.read_excel(io.BytesIO(handle.read()))


def load_panel() -> pd.DataFrame:
    """Load the fund-year panel and keep the complete-case estimation sample."""
    panel = read_xlsx_member("数据汇总/带控制变量的回归数据.xlsx")
    panel = panel.replace([np.inf, -np.inf], np.nan).dropna().copy()
    panel["Code"] = panel["Code"].astype(str)
    return panel


def load_cce(kind: str, years=range(2013, 2024)) -> pd.DataFrame:
    """Load a fund-level climate-attention file and return long format.

    The legacy workbooks contain every year twice: a first, empty block and a
    second, populated block stored as text.  We pick the populated column for
    each year, melt the workbook to long format, and keep only year values.
    """
    raw = read_xlsx_member(
        f"数据汇总/气候风险披露数据/Fund_Disclosure_Rate_{kind}.xlsx"
    )
    selected: dict[int, str] = {}
    for year in years:
        candidates = [column for column in raw.columns if str(column) == str(year)]
        if not candidates:
            continue
        # The populated copy has more non-missing observations.
        selected[year] = max(candidates, key=lambda c: raw[c].notna().sum())

    long = raw[["Code", *selected.values()]].copy()
    long = long.rename(columns={column: year for year, column in selected.items()})
    long = long.melt(
        id_vars="Code",
        value_vars=list(selected.keys()),
        var_name="Year",
        value_name="CCE",
    )
    long["CCE"] = pd.to_numeric(long["CCE"], errors="coerce")
    long["Year"] = long["Year"].astype(int)
    return long.dropna(subset=["CCE"])


def build_sample(kind: str) -> pd.DataFrame:
    """Merge one climate-attention measure into the complete-case panel."""
    return load_panel().merge(load_cce(kind), on=["Code", "Year"], how="inner")


def fit_panel(sample: pd.DataFrame, clustered: bool):
    """Two-way fixed-effects regression of Carhart alpha on attention."""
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


def save_results() -> dict:
    """Run all regressions and save the numerical summaries."""
    panel = load_panel()
    rows: list[dict] = []
    samples: dict[str, pd.DataFrame] = {}

    for label, kind in KINDS:
        sample = build_sample(kind)
        samples[label] = sample
        fit_ols = fit_panel(sample, clustered=False)
        fit_cluster = fit_panel(sample, clustered=True)
        beta = float(fit_ols.params["CCE"])
        rows.append(
            {
                "risk_type": label,
                "kind": kind,
                "n_obs": int(fit_ols.nobs),
                "n_funds": int(sample["Code"].nunique()),
                "beta": beta,
                "se": float(fit_ols.std_errors["CCE"]),
                "t": float(fit_ols.tstats["CCE"]),
                "p": float(fit_ols.pvalues["CCE"]),
                "se_clustered": float(fit_cluster.std_errors["CCE"]),
                "t_clustered": float(fit_cluster.tstats["CCE"]),
                "p_clustered": float(fit_cluster.pvalues["CCE"]),
                "mean_cce": float(sample["CCE"].mean()),
                "sd_cce": float(sample["CCE"].std()),
                "r2": float(fit_ols.rsquared),
                "r2_within": float(fit_ols.rsquared_within),
                "paper_beta": PAPER[label][0],
                "paper_t": PAPER[label][1],
            }
        )

    results = pd.DataFrame(rows)
    results.to_csv(OUT_DIR / "baseline_reproduction.csv", index=False)

    # Sample-construction funnel.
    raw = read_xlsx_member("数据汇总/带控制变量的回归数据.xlsx")
    raw = raw.replace([np.inf, -np.inf], np.nan)
    funnel = pd.DataFrame(
        [
            {"stage": "Fund-year rows in raw panel", "rows": len(raw), "funds": raw["Code"].nunique()},
            {
                "stage": "Carhart alpha observed",
                "rows": int(raw["Carhart_Alpha"].notna().sum()),
                "funds": raw.loc[raw["Carhart_Alpha"].notna(), "Code"].nunique(),
            },
            {"stage": "Complete alpha and controls", "rows": len(panel), "funds": panel["Code"].nunique()},
            {
                "stage": "Merged with climate attention",
                "rows": int(results.loc[results["kind"] == "overall", "n_obs"].iloc[0]),
                "funds": int(results.loc[results["kind"] == "overall", "n_funds"].iloc[0]),
            },
        ]
    )
    funnel.to_csv(OUT_DIR / "sample_funnel.csv", index=False)

    # Mean attention by year in the estimation sample.
    by_year = []
    for label, kind in KINDS:
        sample = samples[label]
        mean = sample.groupby("Year")["CCE"].mean().rename(label)
        by_year.append(mean)
    by_year_df = pd.concat(by_year, axis=1)
    by_year_df.to_csv(OUT_DIR / "attention_by_year.csv")

    # Sanity check: equal-weighted top-10 firm score vs fund-level score, 2023.
    holdings = read_xlsx_member("数据汇总/Fund_holdings.xlsx")
    holdings.columns = [str(c).strip() for c in holdings.columns]
    holdings["Code"] = holdings["Code"].astype(str)
    holdings_2023 = holdings[holdings["2023"].notna() & (holdings["2023"] != "--")].copy()

    firm = read_xlsx_member(
        "数据汇总/气候风险披露数据/细致信息/气候披露数据_整体情况_Disclosure_rate.xlsx"
    )
    firm["2023_Disclosure_rate"] = pd.to_numeric(
        firm["2023_Disclosure_rate"], errors="coerce"
    )
    firm_score = (
        firm[["full_code", "2023_Disclosure_rate"]]
        .dropna()
        .assign(score=lambda d: d["2023_Disclosure_rate"] / 100.0)
        .set_index("full_code")["score"]
        .to_dict()
    )

    def equal_weighted_score(row) -> float:
        tickers = [ticker.strip() for ticker in str(row).split(",") if ticker.strip()]
        scores = [firm_score[ticker] for ticker in tickers if ticker in firm_score]
        return float(np.mean(scores)) if scores else np.nan

    holdings_2023["equal_weight_score"] = holdings_2023["2023"].map(equal_weighted_score)
    fund = load_cce("overall")
    fund_2023 = fund[fund["Year"] == 2023][["Code", "CCE"]].rename(
        columns={"CCE": "fund_cce"}
    )
    check = holdings_2023.merge(fund_2023, on="Code", how="inner").dropna(
        subset=["equal_weight_score", "fund_cce"]
    )
    correlation = float(check["equal_weight_score"].corr(check["fund_cce"]))
    check.to_csv(OUT_DIR / "aggregation_check_2023.csv", index=False)

    # Persist the estimation panels used by the blog snippet.
    for label, kind in KINDS:
        samples[label][
            ["Code", "Year", "CCE", "Size", "AlphaRnk", "Carhart_Alpha"]
        ].to_csv(OUT_DIR / f"panel_{kind}.csv", index=False)

    summary = {
        "panel_rows": int(len(raw)),
        "panel_funds": int(raw["Code"].nunique()),
        "years": [int(raw["Year"].min()), int(raw["Year"].max())],
        "complete_rows": int(len(panel)),
        "complete_funds": int(panel["Code"].nunique()),
        "estimation_rows": int(results["n_obs"].iloc[0]),
        "estimation_funds": int(results["n_funds"].iloc[0]),
        "aggregation_check": {
            "year": 2023,
            "n_funds": int(len(check)),
            "correlation_equal_weight_vs_fund_cce": correlation,
        },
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
        box = FancyBboxPatch(
            (x, y),
            w,
            h,
            boxstyle="round,pad=0.6,rounding_size=1.2",
            linewidth=1.2,
            edgecolor=NAVY,
            facecolor=LIGHT,
        )
        ax.add_patch(box)
        ax.text(
            x + w / 2,
            y + h / 2 + 1.2,
            title,
            ha="center",
            va="center",
            fontsize=9.5,
            color=NAVY,
            fontweight="bold",
        )
        ax.text(
            x + w / 2,
            y + 1.5,
            tag.upper(),
            ha="center",
            va="center",
            fontsize=7.2,
            color=GREY,
        )

    def arrow(start, end, rad=0.0):
        patch = FancyArrowPatch(
            start,
            end,
            connectionstyle=f"arc3,rad={rad}",
            arrowstyle="-|>",
            mutation_scale=13,
            linewidth=1.3,
            color=BLUE,
        )
        ax.add_patch(patch)

    arrow((28, 49), (37, 49))
    arrow((63, 49), (72, 49))
    arrow((85, 42), (63, 16), rad=-0.15)
    arrow((28, 15), (37, 15))
    arrow((63, 15), (72, 15))

    ax.text(
        50,
        59,
        "From disclosure text to fund performance: the four-step measurement chain",
        ha="center",
        va="center",
        fontsize=12,
        color=NAVY,
        fontweight="bold",
    )
    fig.tight_layout()
    fig.savefig(IMG_DIR / "ClimateAlpha_01_pipeline.png", dpi=220, bbox_inches="tight")
    plt.close(fig)


def make_funnel_figure() -> None:
    funnel = pd.read_csv(OUT_DIR / "sample_funnel.csv")
    labels = [
        "Raw fund-year panel",
        "Carhart alpha observed",
        "Complete alpha + controls",
        "Merged climate attention",
    ]
    values = funnel["rows"].tolist()
    funds = funnel["funds"].tolist()

    fig, ax = plt.subplots(figsize=(9.2, 4.4))
    y = np.arange(len(labels))
    bars = ax.barh(y, values, color=[BLUE, BLUE, BLUE, NAVY], height=0.58)
    ax.set_yticks(y, labels)
    ax.invert_yaxis()
    ax.set_xlabel("Fund-year observations")
    ax.set_xlim(0, max(values) * 1.16)
    ax.grid(axis="x", color="#dddddd", linewidth=0.7)
    ax.set_axisbelow(True)
    for bar, value, fund in zip(bars, values, funds):
        ax.text(
            bar.get_width() + max(values) * 0.012,
            bar.get_y() + bar.get_height() / 2,
            f"{value:,}  ({fund:,} funds)",
            va="center",
            fontsize=9,
            color=NAVY,
        )
    ax.set_title(
        "Sample construction: 1,640 funds → 2,799 fund-year observations",
        loc="left",
        fontsize=12,
        color=NAVY,
        fontweight="bold",
    )
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(
        IMG_DIR / "ClimateAlpha_01_sample-funnel.png", dpi=220, bbox_inches="tight"
    )
    plt.close(fig)


def make_trend_figure() -> None:
    data = pd.read_csv(OUT_DIR / "attention_by_year.csv", index_col=0)
    fig, ax = plt.subplots(figsize=(9.6, 4.8))
    years = data.index.astype(int)
    ax.stackplot(
        years,
        data["Acute physical"],
        data["Chronic physical"],
        data["Transition"],
        labels=["Acute physical", "Chronic physical", "Transition"],
        colors=[RED, GREEN, PURPLE],
        alpha=0.75,
    )
    ax.plot(
        years,
        data["Overall"],
        color=NAVY,
        linewidth=2.2,
        marker="o",
        markersize=3.5,
        label="Overall (sum of components)",
    )
    ax.set_xlabel("Year")
    ax.set_ylabel("Mean fund-level climate attention (share of words)")
    ax.set_title(
        "Fund-level climate attention over time: transition risk dominates the text",
        loc="left",
        fontsize=12,
        color=NAVY,
        fontweight="bold",
    )
    ax.legend(loc="upper left", frameon=False, fontsize=8.5, ncol=2)
    ax.grid(axis="y", color="#dddddd", linewidth=0.7)
    ax.set_axisbelow(True)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(
        IMG_DIR / "ClimateAlpha_01_cce-trends.png", dpi=220, bbox_inches="tight"
    )
    plt.close(fig)


def make_inference_figure(results: pd.DataFrame) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(10.8, 4.5), gridspec_kw={"width_ratios": [1.15, 1]})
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
    ax.errorbar(
        effect,
        y,
        xerr=[effect - low, high - effect],
        fmt="o",
        color=NAVY,
        ecolor=BLUE,
        elinewidth=1.5,
        capsize=4,
        markersize=6,
    )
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
    ax.barh(
        y - width / 2,
        data["t"].astype(float),
        height=width,
        color=BLUE,
        label="Default SE",
    )
    ax.barh(
        y + width / 2,
        data["t_clustered"].astype(float),
        height=width,
        color=RED,
        label="Clustered by fund",
    )
    ax.axvline(1.96, color=GREY, linewidth=1.0, linestyle="--", label="5% threshold")
    ax.set_yticks(y, [])
    ax.invert_yaxis()
    ax.set_xlabel("t-statistic")
    ax.set_title("Precision changes with inference choice", loc="left", fontsize=10.5, color=NAVY)
    ax.legend(loc="lower right", frameon=False, fontsize=8)
    ax.grid(axis="x", color="#dddddd", linewidth=0.7)
    ax.set_axisbelow(True)
    ax.spines[["top", "right"]].set_visible(False)

    fig.tight_layout()
    fig.savefig(
        IMG_DIR / "ClimateAlpha_01_inference.png", dpi=220, bbox_inches="tight"
    )
    plt.close(fig)


def make_aggregation_figure() -> None:
    check = pd.read_csv(OUT_DIR / "aggregation_check_2023.csv")
    corr = check["equal_weight_score"].corr(check["fund_cce"])
    fig, ax = plt.subplots(figsize=(6.4, 5.4))
    ax.scatter(
        check["fund_cce"],
        check["equal_weight_score"],
        s=14,
        alpha=0.35,
        color=BLUE,
        edgecolors="none",
    )
    upper = max(check["fund_cce"].max(), check["equal_weight_score"].max())
    ax.plot([0, upper], [0, upper], color=GREY, linestyle="--", linewidth=1.0, label="45° line")
    ax.set_xlim(0, upper * 1.03)
    ax.set_ylim(0, upper * 1.03)
    ax.set_xlabel("Archived fund-level climate attention")
    ax.set_ylabel("Equal-weighted top-10 firm score")
    ax.set_title(
        "Fund-level measure vs. a naive holdings reconstruction (2023)",
        loc="left",
        fontsize=11,
        color=NAVY,
        fontweight="bold",
    )
    ax.text(
        0.04,
        0.90,
        f"n = {len(check):,} funds   Pearson r = {corr:.2f}",
        transform=ax.transAxes,
        fontsize=9,
        color=NAVY,
    )
    ax.legend(loc="lower right", frameon=False, fontsize=8.5)
    ax.grid(color="#eeeeee", linewidth=0.6)
    ax.set_axisbelow(True)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(
        IMG_DIR / "ClimateAlpha_01_aggregation-check.png", dpi=220, bbox_inches="tight"
    )
    plt.close(fig)


def main() -> None:
    summary = save_results()
    results = pd.read_csv(OUT_DIR / "baseline_reproduction.csv")
    make_pipeline_figure()
    make_funnel_figure()
    make_trend_figure()
    make_inference_figure(results)
    make_aggregation_figure()

    print("Saved results to:", OUT_DIR)
    print("Saved figures to:", IMG_DIR)
    print("\nBaseline reproduction:")
    print(
        results[
            [
                "risk_type",
                "n_obs",
                "beta",
                "t",
                "t_clustered",
                "p_clustered",
                "paper_beta",
                "paper_t",
            ]
        ].round(3).to_string(index=False)
    )
    print("\nAggregation sanity check (2023):", summary["aggregation_check"])
    print("\nSample funnel:")
    print(pd.read_csv(OUT_DIR / "sample_funnel.csv").to_string(index=False))


if __name__ == "__main__":
    main()
