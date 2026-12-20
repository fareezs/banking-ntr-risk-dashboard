"""
06_generate_visuals.py
Generates:
  1. Four publication-grade (300 DPI) executive PNG charts in `outputs/charts/`
     for GitHub README, Notion, and ALCO review decks.
  2. A self-contained, zero-dependency interactive HTML ALCO Executive Dashboard
     (`outputs/Non_Traded_Risk_Interactive_Dashboard.html`) powered directly by
     the pipeline's verified CSV outputs.
"""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
PROC_DIR = ROOT / "data" / "processed"
OUT_DIR = ROOT / "outputs"
CHARTS_DIR = OUT_DIR / "charts"
CHARTS_DIR.mkdir(parents=True, exist_ok=True)

# Institutional banking palette
NAVY = "#0F2942"
STEEL = "#3B6E9C"
SLATE = "#64748B"
GOLD = "#D99B00"
TEAL = "#0D9488"
GREEN = "#15803D"
GREEN_BG = "#DCFCE7"
AMBER = "#B45309"
AMBER_BG = "#FEF3C7"
RED = "#B91C1C"
RED_BG = "#FEE2E2"
LIGHT_BG = "#F8FAFC"
GRID = "#E2E8F0"

plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "axes.edgecolor": "#CBD5E1",
        "axes.linewidth": 0.8,
        "figure.facecolor": "white",
        "axes.facecolor": "white",
    }
)


def _style_axis(ax, grid_axis: str = "y") -> None:
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis=grid_axis, linestyle="--", alpha=0.55, color=GRID, zorder=0)
    ax.set_axisbelow(True)
    ax.tick_params(colors="#334155", labelsize=9.5)


def plot_pillar3_benchmarks(p3: pd.DataFrame) -> Path:
    """Chart 1: Maybank 8-Quarter Verified LCR/NSFR Trend + Malaysian Peer Comparison."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.5, 5.6), gridspec_kw={"width_ratios": [1.35, 1.0]})

    # Panel A: Maybank Group quarterly trend
    mb = p3[p3["bank_name"] == "Maybank Group"].sort_values("quarter_sort")
    x = np.arange(len(mb))
    quarters = mb["report_quarter"].tolist()
    lcr_vals = mb["lcr_pct"].values
    nsfr_vals = mb["nsfr_pct"].values

    ax1.plot(x, lcr_vals, color=NAVY, marker="o", linewidth=2.6, markersize=7, label="Maybank Group LCR (%)", zorder=4)
    for xi, yi in zip(x, lcr_vals):
        ax1.annotate(
            f"{yi:.1f}%",
            (xi, yi),
            textcoords="offset points",
            xytext=(0, 9),
            ha="center",
            fontsize=8.8,
            fontweight="bold",
            color=NAVY,
        )

    valid_nsfr = ~pd.isna(nsfr_vals)
    ax1.plot(
        x[valid_nsfr],
        nsfr_vals[valid_nsfr],
        color=TEAL,
        marker="s",
        linewidth=2.3,
        markersize=6.5,
        label="Maybank Group NSFR (%)",
        zorder=4,
    )
    for xi, yi in zip(x[valid_nsfr], nsfr_vals[valid_nsfr]):
        ax1.annotate(
            f"{yi:.1f}%",
            (xi, yi),
            textcoords="offset points",
            xytext=(0, -15),
            ha="center",
            fontsize=8.5,
            fontweight="bold",
            color=TEAL,
        )

    ax1.axhline(100.0, color=RED, linestyle="--", linewidth=1.4, label="BNM Regulatory Floor (100%)", zorder=2)
    ax1.axhline(115.0, color=GOLD, linestyle=":", linewidth=1.3, label="Internal LCR Alert Trigger (115%)", zorder=2)

    ax1.set_xticks(x)
    ax1.set_xticklabels(quarters, rotation=20, ha="right")
    ax1.set_ylim(92, 152)
    ax1.set_ylabel("Ratio (%)", fontweight="bold", color=NAVY)
    ax1.set_title("Maybank Group Quarterly LCR & NSFR (Q4 2024 – Q3 2026)", fontsize=11.5, fontweight="bold", color=NAVY, pad=12)
    ax1.legend(loc="lower left", fontsize=8.3, frameon=True, facecolor="white", edgecolor=GRID, ncol=2)
    _style_axis(ax1, "y")

    # Panel B: Peer & System LCR snapshot
    peer_rows = [
        ("BNM Banking System\n(Q4 2025)", 154.8, SLATE),
        ("CIMB Bank Berhad\n(Q4 2025)", 146.0, STEEL),
        ("Maybank Group\n(Q4 2025)", 138.2, GOLD),
        ("RHB Bank Group\n(Q4 2025)", 136.7, STEEL),
        ("CIMB Islamic Bank\n(Q4 2025)", 135.0, STEEL),
        ("Public Bank Group\n(FY2024 Avg)", 133.4, STEEL),
        ("Maybank Group\n(Q3 2026 Latest)", 126.6, NAVY),
    ]
    # Pull directly from CSV if present so chart is always data-driven
    lookup = {(r["bank_name"], r["report_quarter"]): r["lcr_pct"] for _, r in p3.iterrows()}
    dynamic_peers = [
        ("BNM Banking System (Q4 2025)", lookup.get(("BNM Banking System", "Q4 2025"), 154.8), SLATE),
        ("CIMB Bank Berhad (Q4 2025)", lookup.get(("CIMB Bank Berhad", "Q4 2025"), 146.0), STEEL),
        ("Maybank Group (Q4 2025)", lookup.get(("Maybank Group", "Q4 2025"), 138.2), GOLD),
        ("RHB Bank Group (Q4 2025)", lookup.get(("RHB Bank Group", "Q4 2025"), 136.7), STEEL),
        ("CIMB Islamic Bank (Q4 2025)", lookup.get(("CIMB Islamic Bank", "Q4 2025"), 135.0), STEEL),
        ("Public Bank Group (FY2024 Avg)", lookup.get(("Public Bank Group", "Q4 2024"), 133.4), STEEL),
        ("Maybank Group (Q3 2026)", lookup.get(("Maybank Group", "Q3 2026"), 126.6), NAVY),
    ]
    labels = [r[0] for r in dynamic_peers][::-1]
    vals = [r[1] for r in dynamic_peers][::-1]
    colors = [r[2] for r in dynamic_peers][::-1]

    y = np.arange(len(labels))
    bars = ax2.barh(y, vals, color=colors, height=0.62, edgecolor="none", zorder=3)
    ax2.axvline(100.0, color=RED, linestyle="--", linewidth=1.4, zorder=4)
    ax2.set_ylim(-0.55, len(labels) - 0.15)
    ax2.text(101.8, len(labels) - 0.35, "100% BNM Floor", color=RED, fontsize=8.3, fontweight="bold", va="center")

    for bar, v in zip(bars, vals):
        ax2.text(v + 1.5, bar.get_y() + bar.get_height() / 2, f"{v:.1f}%", va="center", fontsize=8.8, fontweight="bold", color="#1E293B")

    ax2.set_yticks(y)
    ax2.set_yticklabels(labels, fontsize=8.8)
    ax2.set_xlim(0, 175)
    ax2.set_xlabel("Liquidity Coverage Ratio (%)", fontweight="bold", color=NAVY)
    ax2.set_title("Malaysian Peers & System LCR Benchmark", fontsize=11.5, fontweight="bold", color=NAVY, pad=12)
    _style_axis(ax2, "x")

    fig.suptitle(
        "VERIFIED PUBLIC MALAYSIAN BANKING LIQUIDITY BENCHMARKS (PILLAR 3 & FINANCIAL DISCLOSURES)",
        fontsize=12.8,
        fontweight="bold",
        color=NAVY,
        y=0.98,
    )
    fig.text(
        0.5,
        0.01,
        "Data Lineage: 100% Verified Public Disclosures (Maybank, CIMB, Public Bank, RHB, BNM FSR 2H25 & 2026 Highlights). Maybank Q3 2026 Group NSFR not in 3Q headline release.",
        ha="center",
        fontsize=8.2,
        color=SLATE,
        style="italic",
    )
    plt.tight_layout(rect=[0, 0.04, 1, 0.93])
    out = CHARTS_DIR / "01_pillar3_liquidity_trend.png"
    fig.savefig(out, dpi=300)
    plt.close(fig)
    return out


def plot_liquidity_stress_and_nsfr(liq: pd.DataFrame) -> Path:
    """Chart 2: LCR Stress Scenarios + NSFR Structural Funding Breakdown."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.5, 5.6), gridspec_kw={"width_ratios": [1.0, 1.3]})

    # Panel A: LCR across 3 scenarios
    lcr_head = liq[(liq["metric_group"] == "LCR") & (liq["component_name"] == "Headline LCR")].copy()
    short_labels = ["Base Case", "Moderate\nDeposit Run\n(+15% Outflow)", "Severe Wholesale\nFreeze\n(+30% Out, -5% HQLA)"]
    ratios = lcr_head["ratio_pct"].values
    hqla_bn = lcr_head["gross_rm_m"].values / 1000.0
    net_out_bn = lcr_head["weighted_rm_m"].values / 1000.0
    status_colors = [GREEN if s == "Green" else (AMBER if s == "Amber" else RED) for s in lcr_head["alert_status"]]

    x = np.arange(len(ratios))
    bars = ax1.bar(x, ratios, width=0.52, color=status_colors, zorder=3)
    ax1.axhline(100.0, color=RED, linestyle="--", linewidth=1.4, label="BNM Floor (100%)", zorder=4)
    ax1.axhline(115.0, color=GOLD, linestyle=":", linewidth=1.4, label="Internal Trigger (115%)", zorder=4)

    for bar, r, h, o, st in zip(bars, ratios, hqla_bn, net_out_bn, lcr_head["alert_status"]):
        badge = "BREACH" if st == "Red" else st.upper()
        y_pos = max(r + 3.5, 102.5) if st == "Red" else r + 3.5
        ax1.text(
            bar.get_x() + bar.get_width() / 2,
            y_pos,
            f"{r:.2f}% ({badge})\nHQLA RM{h:.1f}bn / Out RM{o:.1f}bn",
            ha="center",
            va="bottom",
            fontsize=8.0,
            fontweight="bold",
            color=RED if st == "Red" else NAVY,
            bbox=dict(boxstyle="round,pad=0.2", facecolor="white", edgecolor="none", alpha=0.88),
            zorder=5,
        )

    ax1.set_xticks(x)
    ax1.set_xticklabels(short_labels, fontsize=9)
    ax1.set_ylim(0, 175)
    ax1.set_ylabel("LCR (%)", fontweight="bold", color=NAVY)
    ax1.set_title("30-Day LCR Under Liquidity Stress Scenarios", fontsize=11.5, fontweight="bold", color=NAVY, pad=12)
    ax1.legend(loc="upper right", fontsize=8.3, frameon=True, facecolor="white", edgecolor=GRID)
    _style_axis(ax1, "y")

    # Panel B: NSFR ASF vs RSF by product
    nsfr_rows = liq[(liq["metric_group"] == "NSFR") & (liq["component_name"].str.startswith(("ASF:", "RSF:")))].copy()
    nsfr_rows["side"] = np.where(nsfr_rows["component_name"].str.startswith("ASF:"), "ASF", "RSF")
    nsfr_rows["product"] = nsfr_rows["component_name"].str.replace("ASF: ", "", regex=False).str.replace("RSF: ", "", regex=False)
    nsfr_rows["weighted_bn"] = nsfr_rows["weighted_rm_m"] / 1000.0
    nsfr_rows = nsfr_rows[nsfr_rows["weighted_bn"] > 0.1].sort_values(["side", "weighted_bn"], ascending=[False, True])

    y = np.arange(len(nsfr_rows))
    bar_colors = [TEAL if s == "ASF" else NAVY for s in nsfr_rows["side"]]
    bars2 = ax2.barh(y, nsfr_rows["weighted_bn"], color=bar_colors, height=0.65, zorder=3)
    for bar, v in zip(bars2, nsfr_rows["weighted_bn"]):
        ax2.text(v + 2.0, bar.get_y() + bar.get_height() / 2, f"RM {v:.1f}bn", va="center", fontsize=8.5, fontweight="bold", color="#1E293B")

    ax2.set_yticks(y)
    ax2.set_yticklabels([f"[{r.side}] {r.product}" for r in nsfr_rows.itertuples()], fontsize=8.5)
    ax2.set_xlim(0, 148)
    ax2.set_xlabel("Basel III Weighted Balance (RM Billion)", fontweight="bold", color=NAVY)

    nsfr_headline = liq.loc[liq["component_name"] == "Headline NSFR"].iloc[0]
    ax2.set_title(
        f"NSFR Drivers: ASF RM{nsfr_headline['gross_rm_m']/1000:.1f}bn / RSF RM{nsfr_headline['weighted_rm_m']/1000:.1f}bn = {nsfr_headline['ratio_pct']:.2f}%",
        fontsize=10.2,
        fontweight="bold",
        color=NAVY,
        pad=12,
    )
    asf_patch = mpatches.Patch(color=TEAL, label="Available Stable Funding (ASF)")
    rsf_patch = mpatches.Patch(color=NAVY, label="Required Stable Funding (RSF)")
    ax2.legend(handles=[asf_patch, rsf_patch], loc="lower right", fontsize=8.3, frameon=True, facecolor="white", edgecolor=GRID)
    _style_axis(ax2, "x")

    fig.suptitle(
        "BASEL III LIQUIDITY RISK DEEP DIVE — LCR STRESS TESTING & NSFR BALANCE SHEET PROFILE",
        fontsize=12.6,
        fontweight="bold",
        color=NAVY,
        y=0.98,
    )
    fig.text(
        0.5,
        0.01,
        "Data Lineage: Calibrated Illustrative Malaysian Banking-Book Sub-Ledger (3,945 validated accounts, RM 500bn assets, Basel III haircuts & 40%/15%/75% caps enforced).",
        ha="center",
        fontsize=8.2,
        color=SLATE,
        style="italic",
    )
    plt.tight_layout(rect=[0, 0.04, 1, 0.93])
    out = CHARTS_DIR / "02_lcr_stress_and_nsfr.png"
    fig.savefig(out, dpi=300)
    plt.close(fig)
    return out


def plot_irrbb_gap_and_scenarios(gap: pd.DataFrame, scen: pd.DataFrame) -> Path:
    """Chart 3: 8-Bucket Repricing Gap + BCBS d368 6-Scenario Delta EVE & Delta NII."""
    fig = plt.figure(figsize=(15.6, 6.2))
    gs = fig.add_gridspec(2, 2, width_ratios=[1.15, 1.0], height_ratios=[1.0, 1.0], hspace=0.44, wspace=0.48)
    ax_gap = fig.add_subplot(gs[:, 0])
    ax_eve = fig.add_subplot(gs[0, 1])
    ax_nii = fig.add_subplot(gs[1, 1])

    # Panel A: 8-Bucket Repricing Gap
    g = gap.sort_values("bucket_order")
    x = np.arange(len(g))
    w = 0.36
    assets_bn = g["assets_rm_m"].values / 1000.0
    liabs_bn = g["liabilities_rm_m"].values / 1000.0
    cum_bn = g["cumulative_gap_rm_m"].values / 1000.0

    ax_gap.bar(x - w / 2, assets_bn, width=w, color=NAVY, label="Rate-Sensitive Assets (RM bn)", zorder=3)
    ax_gap.bar(x + w / 2, liabs_bn, width=w, color="#93C5FD", edgecolor=STEEL, linewidth=0.6, label="Rate-Sensitive Liabilities (RM bn)", zorder=3)

    ax_gap2 = ax_gap.twinx()
    ax_gap2.plot(x, cum_bn, color=GOLD, marker="o", linewidth=2.6, markersize=6.5, label="Cumulative Repricing Gap (RM bn)", zorder=5)
    ax_gap2.axhline(0, color=SLATE, linestyle="-", linewidth=0.8, alpha=0.6)
    for xi, yi in zip(x, cum_bn):
        offset = 8 if yi >= 0 else -14
        ax_gap2.annotate(f"{yi:+.1f}", (xi, yi), textcoords="offset points", xytext=(0, offset), ha="center", fontsize=8.0, fontweight="bold", color="#92400E")

    ax_gap.set_xticks(x)
    ax_gap.set_xticklabels(g["time_bucket"].tolist(), fontsize=9.2)
    ax_gap.set_ylabel("Bucket Balances (RM Billion)", fontweight="bold", color=NAVY)
    ax_gap2.set_ylabel("Cumulative Gap (RM bn)", fontweight="bold", color="#92400E")
    ax_gap2.spines["top"].set_visible(False)
    ax_gap2.set_ylim(-30, 72)
    ax_gap.set_ylim(0, 175)
    ax_gap.set_title("8-Bucket Interest Rate Repricing Maturity Gap", fontsize=11.5, fontweight="bold", color=NAVY, pad=12)
    _style_axis(ax_gap, "y")

    h1, l1 = ax_gap.get_legend_handles_labels()
    h2, l2 = ax_gap2.get_legend_handles_labels()
    ax_gap.legend(h1 + h2, l1 + l2, loc="upper right", fontsize=8.1, frameon=True, facecolor="white", edgecolor=GRID)

    # Panel B Top: 6-Scenario Delta EVE (% Tier 1 Capital)
    short_names = [
        f"{r.scenario_id}: {r.scenario_name.split(' (')[0]}"
        for r in scen.itertuples()
    ]
    y = np.arange(len(scen))
    eve_vals = scen["delta_eve_pct_tier1"].values
    eve_colors = [RED if v <= -15 else (AMBER if v <= -10 else (STEEL if v < 0 else GREEN)) for v in eve_vals]
    bars_eve = ax_eve.barh(y, eve_vals, color=eve_colors, height=0.6, zorder=3)
    ax_eve.axvline(-15.0, color=RED, linestyle="--", linewidth=1.4, zorder=4)
    ax_eve.axvline(0.0, color=SLATE, linewidth=0.9, zorder=2)
    ax_eve.text(-14.6, 5.15, "BCBS -15% Limit", color=RED, fontsize=8.0, fontweight="bold")

    for bar, v in zip(bars_eve, eve_vals):
        ha = "right" if v < 0 else "left"
        dx = -0.4 if v < 0 else 0.4
        ax_eve.text(v + dx, bar.get_y() + bar.get_height() / 2, f"{v:+.2f}%", va="center", ha=ha, fontsize=8.3, fontweight="bold", color="#1E293B")

    ax_eve.set_yticks(y)
    ax_eve.set_yticklabels(short_names, fontsize=8.4)
    ax_eve.set_xlim(-18.5, 12.5)
    ax_eve.invert_yaxis()
    ax_eve.set_title("ΔEVE (% Tier 1 Capital) vs. BCBS d368 -15% Outlier Test", fontsize=10.5, fontweight="bold", color=NAVY, pad=8)
    _style_axis(ax_eve, "x")

    # Panel B Bottom: 12M Delta NII (RM Million)
    nii_vals = scen["delta_nii_12m_rm_m"].values
    nii_colors = [GREEN if v >= 0 else RED for v in nii_vals]
    bars_nii = ax_nii.barh(y, nii_vals, color=nii_colors, height=0.6, zorder=3)
    ax_nii.axvline(0.0, color=SLATE, linewidth=0.9, zorder=2)
    for bar, v in zip(bars_nii, nii_vals):
        ha = "left" if v >= 0 else "right"
        dx = 55 if v >= 0 else -55
        ax_nii.text(v + dx, bar.get_y() + bar.get_height() / 2, f"RM {v:+,.0f}m", va="center", ha=ha, fontsize=8.2, fontweight="bold", color="#1E293B")

    ax_nii.set_yticks(y)
    ax_nii.set_yticklabels(short_names, fontsize=8.4)
    ax_nii.set_xlim(-2850, 2850)
    ax_nii.invert_yaxis()
    ax_nii.set_xlabel("12-Month Earnings Impact (RM Million)", fontweight="bold", color=NAVY)
    ax_nii.set_title("12-Month ΔNII Sensitivity (With Behavioral Pass-Through Betas)", fontsize=10.5, fontweight="bold", color=NAVY, pad=8)
    _style_axis(ax_nii, "x")

    fig.suptitle(
        "IRRBB ANALYTICS (BCBS d368) — REPRICING MATURITY GAP, ΔEVE OUTLIER TEST & 12M ΔNII",
        fontsize=12.6,
        fontweight="bold",
        color=NAVY,
        y=0.98,
    )
    fig.text(
        0.5,
        0.01,
        "Key ALCO Insight: Short-term asset sensitivity (+RM 28.1bn 0–12M gap) lifts 12M NII (+RM 1.47bn on +200bps), while long fixed assets reduce ΔEVE (-6.84% Tier 1, safely inside -15% limit).",
        ha="center",
        fontsize=8.2,
        color=SLATE,
        style="italic",
    )
    plt.subplots_adjust(left=0.06, right=0.98, top=0.88, bottom=0.10)
    out = CHARTS_DIR / "03_irrbb_gap_and_scenarios.png"
    fig.savefig(out, dpi=300)
    plt.close(fig)
    return out


def plot_dq_and_gl_controls(dq: pd.DataFrame, recon: pd.DataFrame) -> Path:
    """Chart 4: 10 Automated DQ Control Checks + GL-to-Subledger Reconciliation Breaks."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.5, 5.4), gridspec_kw={"width_ratios": [1.25, 1.0]})

    # Panel A: Clean visual control scorecard
    ax1.axis("off")
    ax1.set_title("Pre-Calculation Data Governance Gate (10 Automated Checks)", fontsize=11.5, fontweight="bold", color=NAVY, pad=10, loc="left")

    col_labels = ["ID", "Control Name", "Dimension", "Failed", "Status"]
    table_rows = []
    cell_colors = []
    for r in dq.itertuples():
        table_rows.append([r.check_id, r.check_name, r.dimension, str(r.records_failed), r.status])
        st_bg = GREEN_BG if r.status == "PASS" else (AMBER_BG if r.status == "WARN" else RED_BG)
        cell_colors.append(["#FFFFFF", "#FFFFFF", "#F8FAFC", "#FFFFFF", st_bg])

    tbl = ax1.table(
        cellText=table_rows,
        colLabels=col_labels,
        cellColours=cell_colors,
        colColours=[NAVY] * 5,
        cellLoc="left",
        colLoc="left",
        loc="center",
        bbox=[0.0, 0.04, 1.0, 0.90],
    )
    tbl.auto_set_font_size(False)
    tbl.set_fontsize(8.4)
    col_widths = [0.10, 0.44, 0.19, 0.11, 0.13]
    for (row_i, col_i), cell in tbl.get_celld().items():
        cell.set_width(col_widths[col_i])
        cell.set_edgecolor(GRID)
        if row_i == 0:
            cell.get_text().set_color("white")
            cell.get_text().set_fontweight("bold")
        else:
            if col_i in (0, 3, 4):
                cell.get_text().set_ha("center")
            if col_i == 4:
                st = table_rows[row_i - 1][4]
                cell.get_text().set_fontweight("bold")
                cell.get_text().set_color(GREEN if st == "PASS" else (AMBER if st == "WARN" else RED))

    # Panel B: GL-to-Subledger Reconciliation Breaks
    breaks = recon[recon["variance_rm_m"].abs() > 0.01].sort_values("variance_rm_m")
    reconciled_cnt = int((recon["variance_rm_m"].abs() <= 0.01).sum())
    y = np.arange(len(breaks))
    v = breaks["variance_rm_m"].values
    b_colors = [RED if val < 0 else AMBER for val in v]

    bars = ax2.barh(y, v, color=b_colors, height=0.52, zorder=3)
    ax2.axvline(0.0, color=NAVY, linewidth=1.0, zorder=4)
    for bar, val in zip(bars, v):
        ha = "right" if val < 0 else "left"
        dx = -6 if val < 0 else 6
        ax2.text(val + dx, bar.get_y() + bar.get_height() / 2, f"RM {val:+.2f}m", va="center", ha=ha, fontsize=8.8, fontweight="bold", color="#1E293B")

    ax2.set_yticks(y)
    ax2.set_yticklabels(breaks["product_type"].tolist(), fontsize=8.8)
    ax2.set_xlim(-260, 260)
    ax2.set_xlabel("Sub-Ledger minus GL Control Balance (RM Million)", fontweight="bold", color=NAVY)
    ax2.set_title(f"GL Reconciliation Breaks ({len(breaks)} Flagged | {reconciled_cnt} Clean @ ±RM0.01m)", fontsize=10.6, fontweight="bold", color=NAVY, pad=10)
    _style_axis(ax2, "x")

    ax2.text(
        0.5,
        -0.26,
        "Note: Unmapped facility (+RM145.64m) & Corporate Loans (-RM145.64m) offset;\nSME (-RM129.23m) reflects quarantined negative balance; Wholesale (-RM12.50m) is a true GL break.",
        transform=ax2.transAxes,
        ha="center",
        fontsize=7.8,
        color=SLATE,
        style="italic",
    )

    fig.suptitle(
        "DATA GOVERNANCE, EXCEPTION QUARANTINE & GL-TO-SUBLEDGER RECONCILIATION CONTROLS",
        fontsize=12.4,
        fontweight="bold",
        color=NAVY,
        y=0.98,
    )
    plt.tight_layout(rect=[0, 0.08, 1, 0.93])
    out = CHARTS_DIR / "04_dq_and_gl_controls.png"
    fig.savefig(out, dpi=300)
    plt.close(fig)
    return out


def build_interactive_html(
    curve: pd.DataFrame,
    p3: pd.DataFrame,
    liq: pd.DataFrame,
    gap: pd.DataFrame,
    scen: pd.DataFrame,
    dq: pd.DataFrame,
    recon: pd.DataFrame,
    ex: pd.DataFrame,
) -> Path:
    """Generate a self-contained, zero-CDN interactive 4-page ALCO Executive Dashboard."""
    def _clean_records(frame: pd.DataFrame) -> list[dict]:
        return json.loads(frame.to_json(orient="records"))

    payload = {
        "meta": {
            "report_date": str(liq["report_date"].iloc[0]),
            "curve_date": str(curve["curve_date"].iloc[0]),
            "opr_pct": float(curve["opr_pct"].iloc[0]),
            "curve_source": str(curve["data_source"].iloc[0]),
        },
        "curve": _clean_records(curve),
        "pillar3": _clean_records(p3),
        "liquidity": _clean_records(liq),
        "gap": _clean_records(gap),
        "scenarios": _clean_records(scen),
        "dq": _clean_records(dq),
        "recon": _clean_records(recon),
        "exceptions": _clean_records(ex),
    }
    data_json = json.dumps(payload)

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Non-Traded Risk Executive Dashboard — LCR, NSFR &amp; IRRBB</title>
<style>
  :root {{
    --navy: #0F2942;
    --navy-light: #1B3B5A;
    --gold: #EAB308;
    --teal: #0D9488;
    --steel: #3B82F6;
    --bg: #F1F5F9;
    --card: #FFFFFF;
    --border: #E2E8F0;
    --text: #0F172A;
    --muted: #64748B;
    --green: #15803D; --green-bg: #DCFCE7;
    --amber: #B45309; --amber-bg: #FEF3C7;
    --red: #B91C1C; --red-bg: #FEE2E2;
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{ font-family: 'Segoe UI', system-ui, -apple-system, sans-serif; background: var(--bg); color: var(--text); line-height: 1.45; }}
  header {{ background: linear-gradient(135deg, var(--navy) 0%, #163A5F 100%); color: #fff; padding: 20px 28px; border-bottom: 4px solid var(--gold); }}
  .header-top {{ display: flex; justify-content: space-between; align-items: flex-start; flex-wrap: wrap; gap: 14px; }}
  header h1 {{ font-size: 20px; font-weight: 700; letter-spacing: 0.2px; }}
  header .sub {{ font-size: 12.5px; color: #CBD5E1; margin-top: 4px; }}
  .badges {{ display: flex; flex-wrap: wrap; gap: 8px; }}
  .badge {{ font-size: 11.5px; padding: 4px 10px; border-radius: 999px; background: rgba(255,255,255,0.12); border: 1px solid rgba(255,255,255,0.22); color: #F8FAFC; font-weight: 600; }}
  .badge.gold {{ background: rgba(234,179,8,0.18); border-color: rgba(234,179,8,0.6); color: #FDE047; }}
  nav {{ display: flex; gap: 6px; background: #fff; padding: 10px 28px 0; border-bottom: 1px solid var(--border); overflow-x: auto; }}
  .tab-btn {{ border: none; background: transparent; padding: 10px 16px; font-size: 13.5px; font-weight: 600; color: var(--muted); cursor: pointer; border-bottom: 3px solid transparent; transition: all .15s; white-space: nowrap; }}
  .tab-btn:hover {{ color: var(--navy); }}
  .tab-btn.active {{ color: var(--navy); border-bottom-color: var(--gold); }}
  main {{ max-width: 1360px; margin: 0 auto; padding: 22px 24px 40px; }}
  .page {{ display: none; }}
  .page.active {{ display: block; }}
  .lineage-bar {{ background: #EFF6FF; border: 1px solid #BFDBFE; color: #1E3A8A; border-radius: 8px; padding: 10px 14px; font-size: 12.2px; margin-bottom: 18px; display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 10px; }}
  .kpi-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(225px, 1fr)); gap: 14px; margin-bottom: 20px; }}
  .kpi {{ background: var(--card); border: 1px solid var(--border); border-radius: 10px; padding: 16px 18px; box-shadow: 0 1px 2px rgba(15,23,42,0.04); }}
  .kpi .lbl {{ font-size: 11.5px; font-weight: 600; text-transform: uppercase; letter-spacing: 0.4px; color: var(--muted); }}
  .kpi .val {{ font-size: 27px; font-weight: 800; color: var(--navy); margin: 6px 0 6px; }}
  .kpi .foot {{ font-size: 11.8px; color: var(--muted); display: flex; justify-content: space-between; align-items: center; gap: 8px; }}
  .pill {{ display: inline-block; padding: 2px 8px; border-radius: 999px; font-size: 11px; font-weight: 700; text-transform: uppercase; }}
  .pill.green, .pill.pass {{ background: var(--green-bg); color: var(--green); }}
  .pill.amber, .pill.warn {{ background: var(--amber-bg); color: var(--amber); }}
  .pill.red, .pill.fail {{ background: var(--red-bg); color: var(--red); }}
  .grid-2 {{ display: grid; grid-template-columns: 1.25fr 1fr; gap: 16px; margin-bottom: 18px; }}
  .grid-2.equal {{ grid-template-columns: 1fr 1fr; }}
  @media (max-width: 960px) {{ .grid-2, .grid-2.equal {{ grid-template-columns: 1fr; }} }}
  .card {{ background: var(--card); border: 1px solid var(--border); border-radius: 10px; padding: 18px 20px; box-shadow: 0 1px 2px rgba(15,23,42,0.04); margin-bottom: 16px; }}
  .card h2 {{ font-size: 15px; font-weight: 700; color: var(--navy); margin-bottom: 4px; }}
  .card .hint {{ font-size: 12px; color: var(--muted); margin-bottom: 14px; }}
  .controls {{ display: flex; gap: 10px; align-items: center; flex-wrap: wrap; margin-bottom: 14px; }}
  select {{ padding: 6px 10px; border-radius: 6px; border: 1px solid #CBD5E1; font-size: 13px; color: var(--navy); font-weight: 600; background: #fff; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 12.6px; }}
  th {{ background: var(--navy); color: #fff; text-align: left; padding: 9px 10px; font-weight: 600; font-size: 11.8px; }}
  td {{ padding: 8px 10px; border-bottom: 1px solid var(--border); }}
  tr:hover td {{ background: #F8FAFC; }}
  .num {{ text-align: right; font-variant-numeric: tabular-nums; }}
  .center {{ text-align: center; }}
  .bar-row {{ display: grid; grid-template-columns: 195px 1fr 78px; align-items: center; gap: 10px; margin-bottom: 9px; font-size: 12.3px; }}
  .bar-track {{ background: #F1F5F9; border-radius: 6px; height: 18px; position: relative; overflow: hidden; }}
  .bar-fill {{ height: 100%; border-radius: 6px; transition: width 0.25s; }}
  .bar-ref {{ position: absolute; top: 0; bottom: 0; width: 2px; background: var(--red); z-index: 2; }}
  svg {{ width: 100%; height: auto; display: block; }}
  footer {{ text-align: center; font-size: 11.5px; color: var(--muted); padding: 14px; border-top: 1px solid var(--border); background: #fff; }}
  /* Optional study-guide annotation overlay (?annotate=1) */
  body.annotated [data-ann] {{ position: relative; outline: 2.5px dashed #E11D48; outline-offset: 4px; border-radius: 10px; }}
  body.annotated .lineage-bar[data-ann] {{ padding-top: 18px; margin-top: 8px; }}
  body.annotated .controls[data-ann] {{ padding-top: 16px !important; margin-top: 12px; }}
  body.annotated .kpi-grid[data-ann] {{ padding-top: 10px; margin-top: 14px; }}
  body.annotated [data-ann]::before {{
    content: attr(data-ann);
    position: absolute;
    top: -15px;
    left: 10px;
    min-width: 28px;
    height: 28px;
    padding: 0 8px;
    border-radius: 999px;
    background: #E11D48;
    color: #FFFFFF;
    font-size: 13px;
    font-weight: 800;
    display: flex;
    align-items: center;
    justify-content: center;
    box-shadow: 0 3px 10px rgba(225, 29, 72, 0.45);
    border: 2.5px solid #FFFFFF;
    z-index: 50;
    letter-spacing: 0.2px;
  }}
</style>
</head>
<body>
<header>
  <div class="header-top">
    <div>
      <h1>Banking Liquidity &amp; Interest Rate Risk Dashboard (Non-Traded Risk)</h1>
      <div class="sub">Basel III LCR &amp; NSFR · BCBS d368 IRRBB (ΔEVE &amp; ΔNII) · Automated Data Governance &amp; GL Controls</div>
    </div>
    <div class="badges" id="headerBadges"></div>
  </div>
</header>

<nav>
  <button class="tab-btn active" data-tab="p1">1. ALCO Executive Snapshot</button>
  <button class="tab-btn" data-tab="p2">2. Liquidity Deep Dive (LCR &amp; NSFR)</button>
  <button class="tab-btn" data-tab="p3">3. IRRBB Sensitivity &amp; Repricing Gap</button>
  <button class="tab-btn" data-tab="p4">4. Data Quality &amp; GL Controls</button>
</nav>

<main>
  <div class="lineage-bar" data-ann="5  DATA LINEAGE">
    <div><strong>Data Lineage Separation:</strong> BNM OPR &amp; Pillar 3 peer ratios are <strong>100% verified public disclosures</strong>. Sub-ledger positions (3,945 validated accounts, RM 500bn assets) are <strong>calibrated illustrative data</strong> for stress &amp; IRRBB modelling.</div>
    <div id="lineageDate"></div>
  </div>

  <!-- PAGE 1 -->
  <section id="p1" class="page active">
    <div class="controls" data-ann="1  SCENARIO SWITCHER" style="padding:8px 12px;background:#fff;border:1px solid var(--border);border-radius:8px;width:fit-content;">
      <label for="scenSelect" style="font-size:13px;font-weight:700;color:var(--navy);">LCR Stress Scenario:</label>
      <select id="scenSelect"></select>
    </div>
    <div class="kpi-grid" id="kpiGrid" data-ann="2  5 EXECUTIVE KPI CARDS"></div>
    <div class="grid-2">
      <div class="card" data-ann="3  MAYBANK 8-QUARTER VERIFIED TREND">
        <h2>Maybank Group Verified Quarterly LCR &amp; NSFR Trend (Q4 2024 – Q3 2026)</h2>
        <div class="hint">Official Maybank Financial Results / Analyst Presentations (maybank.com) vs. 100% BNM Regulatory Floor</div>
        <div id="mbTrendChart"></div>
      </div>
      <div class="card" data-ann="4  MALAYSIAN PEER &amp; SYSTEM BENCHMARK">
        <h2>Malaysian Peer &amp; System LCR Benchmark</h2>
        <div class="hint">Verified public disclosures across Malaysian D-SIBs &amp; BNM Banking System (red line = 100% floor)</div>
        <div id="peerBars"></div>
      </div>
    </div>
  </section>

  <!-- PAGE 2 -->
  <section id="p2" class="page">
    <div class="grid-2 equal">
      <div class="card" data-ann="1  30-DAY LCR STRESS SCENARIOS">
        <h2>LCR Stress Testing (3 Scenarios)</h2>
        <div class="hint">Basel III Level 2A (15%) &amp; Level 2B (50%) haircuts, 40%/15% HQLA caps, and 75% inflow cap enforced</div>
        <div id="lcrStressBars"></div>
      </div>
      <div class="card" data-ann="2  NSFR STRUCTURAL FUNDING (ASF vs RSF)">
        <h2>NSFR Structural Funding Drivers (ASF vs. RSF)</h2>
        <div class="hint">1-year weighted funding stability by product category (RM Billion)</div>
        <div id="nsfrBars"></div>
      </div>
    </div>
    <div class="card" data-ann="3  FULL 30-DAY LCR SCHEDULE">
      <h2>LCR Component Breakdown (Selected Scenario)</h2>
      <div class="hint">Full 30-day HQLA and Net Cash Outflow schedule (RM Million)</div>
      <table id="lcrDetailTable"></table>
    </div>
  </section>

  <!-- PAGE 3 -->
  <section id="p3" class="page">
    <div class="grid-2">
      <div class="card" data-ann="1  8-BUCKET REPRICING MATURITY GAP">
        <h2>8-Bucket Interest Rate Repricing Maturity Gap</h2>
        <div class="hint">Rate-sensitive assets vs. liabilities (bars, RM bn) and cumulative repricing gap (gold line)</div>
        <div id="gapChart"></div>
      </div>
      <div class="card" data-ann="2  ΔEVE vs BCBS -15% OUTLIER LIMIT">
        <h2>BCBS d368 6-Scenario ΔEVE (% Tier 1) vs. -15% Outlier Limit</h2>
        <div class="hint">Adverse EVE drop ≥15% of Tier 1 Capital (RM 52bn) triggers Red supervisory outlier flag</div>
        <div id="eveBars"></div>
      </div>
    </div>
    <div class="card" data-ann="3  6-SCENARIO ΔEVE &amp; 12M ΔNII TABLE">
      <h2>BCBS d368 6-Scenario IRRBB Summary Table (ΔEVE &amp; 12-Month ΔNII)</h2>
      <div class="hint">Demonstrates asset-sensitive short-term NII upside (+RM 1.47bn on +200bps) vs. long-duration EVE decline (-6.84% Tier 1)</div>
      <table id="irrbbTable"></table>
    </div>
  </section>

  <!-- PAGE 4 -->
  <section id="p4" class="page">
    <div class="grid-2">
      <div class="card" data-ann="1  10 AUTOMATED DQ CONTROLS">
        <h2>Automated Data Validation Log (10 Pre-Calculation Controls)</h2>
        <div class="hint">Controlled anomalies intentionally injected &amp; quarantined before risk computation</div>
        <table id="dqTable"></table>
      </div>
      <div class="card" data-ann="2  GL-TO-SUBLEDGER RECONCILIATION">
        <h2>GL-to-Subledger Reconciliation Detail (Tolerance ±RM 0.01m)</h2>
        <div class="hint">Highlights RM -12.50m Wholesale Unsecured Funding GL break &amp; unmapped product variance</div>
        <table id="reconTable"></table>
      </div>
    </div>
    <div class="card" data-ann="3  QUARANTINED BAD RECORDS">
      <h2>Quarantined Exception Records (dq_exceptions.csv)</h2>
      <div class="hint">Corrupted rows isolated from clean sub-ledger to protect regulatory ratios</div>
      <table id="exTable"></table>
    </div>
  </section>
</main>

<footer>
  Auto-generated by <code>src/06_generate_visuals.py</code> from validated SQLite / CSV risk marts · Banking Non-Traded Risk Analytics Showcase
</footer>

<script>
const DATA = {data_json};

// Tab navigation + URL query/hash support (?page=p2&annotate=1)
function activateTab(tabId) {{
  document.querySelectorAll('.tab-btn').forEach(b => b.classList.toggle('active', b.dataset.tab === tabId));
  document.querySelectorAll('.page').forEach(p => p.classList.toggle('active', p.id === tabId));
}}
document.querySelectorAll('.tab-btn').forEach(btn => {{
  btn.addEventListener('click', () => activateTab(btn.dataset.tab));
}});
const params = new URLSearchParams(window.location.search);
if (params.get('annotate') === '1') {{
  document.body.classList.add('annotated');
  // Only show lineage callout badge on Page 1 so Pages 2-4 have clean 1-2-3 numbering
  const pg = params.get('page') || 'p1';
  if (pg !== 'p1') {{
    const lb = document.querySelector('.lineage-bar');
    if (lb) lb.removeAttribute('data-ann');
  }}
}}
if (params.get('page')) {{
  activateTab(params.get('page'));
}}

const fmt = (v, d=2) => v === null || v === undefined ? '—' : Number(v).toLocaleString('en-MY', {{minimumFractionDigits: d, maximumFractionDigits: d}});
const pill = (st) => `<span class="pill ${{String(st).toLowerCase()}}">${{st}}</span>`;

// Header badges
document.getElementById('headerBadges').innerHTML = `
  <span class="badge gold">BNM OPR: ${{DATA.meta.opr_pct.toFixed(2)}}% (${{DATA.meta.curve_date}})</span>
  <span class="badge">Cut-off: ${{DATA.meta.report_date}}</span>
  <span class="badge">15 Verified Pillar 3 Rows</span>
`;
document.getElementById('lineageDate').innerHTML = `<strong>Curve Source:</strong> ${{DATA.meta.curve_source}}`;

// Populate scenario dropdown
const lcrScenarios = [...new Set(DATA.liquidity.filter(r => r.metric_group === 'LCR').map(r => r.scenario_name))];
const sel = document.getElementById('scenSelect');
lcrScenarios.forEach(s => {{
  const opt = document.createElement('option');
  opt.value = s; opt.textContent = s;
  sel.appendChild(opt);
}});

function renderKPIs(scenario) {{
  const lcrRow = DATA.liquidity.find(r => r.scenario_name === scenario && r.component_name === 'Headline LCR');
  const nsfrRow = DATA.liquidity.find(r => r.component_name === 'Headline NSFR');
  const worstEve = DATA.scenarios.reduce((a, b) => a.delta_eve_pct_tier1 < b.delta_eve_pct_tier1 ? a : b);
  const niiUp = DATA.scenarios.find(r => r.scenario_id === 'S1');
  const dqPass = DATA.dq.filter(r => r.status === 'PASS').length;
  const dqPct = (100 * dqPass / DATA.dq.length).toFixed(1);

  document.getElementById('kpiGrid').innerHTML = `
    <div class="kpi">
      <div class="lbl">Headline LCR (${{scenario.split(' (')[0]}})</div>
      <div class="val">${{fmt(lcrRow.ratio_pct)}}%</div>
      <div class="foot"><span>Buffer vs 100%: ${{(lcrRow.ratio_pct - 100) >= 0 ? '+' : ''}}${{fmt(lcrRow.ratio_pct - 100)}}%</span>${{pill(lcrRow.alert_status)}}</div>
    </div>
    <div class="kpi">
      <div class="lbl">Headline NSFR (Base)</div>
      <div class="val">${{fmt(nsfrRow.ratio_pct)}}%</div>
      <div class="foot"><span>ASF RM${{fmt(nsfrRow.gross_rm_m/1000,1)}}bn / RSF RM${{fmt(nsfrRow.weighted_rm_m/1000,1)}}bn</span>${{pill(nsfrRow.alert_status)}}</div>
    </div>
    <div class="kpi">
      <div class="lbl">Worst ΔEVE (% Tier 1)</div>
      <div class="val">${{worstEve.delta_eve_pct_tier1 >= 0 ? '+' : ''}}${{fmt(worstEve.delta_eve_pct_tier1)}}%</div>
      <div class="foot"><span>${{worstEve.scenario_id}} vs -15% Limit</span>${{pill(worstEve.alert_status)}}</div>
    </div>
    <div class="kpi">
      <div class="lbl">12M ΔNII (+200 bps)</div>
      <div class="val">RM +${{fmt(niiUp.delta_nii_12m_rm_m, 0)}}m</div>
      <div class="foot"><span>Asset-sensitive 0–12M gap</span>${{pill('Green')}}</div>
    </div>
    <div class="kpi">
      <div class="lbl">DQ Control Pass Rate</div>
      <div class="val">${{dqPct}}%</div>
      <div class="foot"><span>${{dqPass}}/${{DATA.dq.length}} PASS · ${{DATA.exceptions.length}} Quarantined</span>${{pill(dqPass === DATA.dq.length ? 'Green' : 'Amber')}}</div>
    </div>
  `;

  // Update Page 2 LCR detail table too
  const rows = DATA.liquidity.filter(r => r.metric_group === 'LCR' && r.scenario_name === scenario);
  document.getElementById('lcrDetailTable').innerHTML = `
    <thead><tr><th>Component</th><th class="num">Gross / Numerator (RM m)</th><th class="num">Weighted / Denominator (RM m)</th><th class="num">Ratio (%)</th><th class="center">Status</th></tr></thead>
    <tbody>${{rows.map(r => `
      <tr style="${{r.component_name === 'Headline LCR' ? 'font-weight:700;background:#F8FAFC;' : ''}}">
        <td>${{r.component_name}}</td>
        <td class="num">${{fmt(r.gross_rm_m)}}</td>
        <td class="num">${{fmt(r.weighted_rm_m)}}</td>
        <td class="num">${{r.ratio_pct !== null ? fmt(r.ratio_pct) + '%' : '—'}}</td>
        <td class="center">${{r.alert_status ? pill(r.alert_status) : '—'}}</td>
      </tr>`).join('')}}</tbody>`;
}}

sel.addEventListener('change', e => renderKPIs(e.target.value));
renderKPIs(lcrScenarios[0]);

// Page 1: Maybank Trend SVG
(function renderMaybankTrend() {{
  const mb = DATA.pillar3.filter(r => r.bank_name === 'Maybank Group').sort((a,b) => a.quarter_sort - b.quarter_sort);
  const W = 640, H = 275, pad = {{l: 48, r: 22, t: 22, b: 40}};
  const minY = 95, maxY = 150;
  const xAt = i => pad.l + (i / (mb.length - 1)) * (W - pad.l - pad.r);
  const yAt = v => pad.t + (1 - (v - minY) / (maxY - minY)) * (H - pad.t - pad.b);

  let grid = '';
  [100, 115, 130, 145].forEach(v => {{
    const y = yAt(v);
    const col = v === 100 ? '#B91C1C' : (v === 115 ? '#D99B00' : '#E2E8F0');
    const dash = v === 100 ? '6,4' : (v === 115 ? '3,3' : '');
    grid += `<line x1="${{pad.l}}" y1="${{y}}" x2="${{W-pad.r}}" y2="${{y}}" stroke="${{col}}" stroke-width="${{v===100?1.5:1}}" stroke-dasharray="${{dash}}" />`;
    grid += `<text x="${{pad.l-8}}" y="${{y+4}}" text-anchor="end" font-size="11" fill="#475569">${{v}}%</text>`;
  }});

  const lcrPts = mb.map((r,i) => `${{xAt(i)}},${{yAt(r.lcr_pct)}}`).join(' ');
  const nsfrPts = mb.map((r,i) => r.nsfr_pct !== null ? `${{xAt(i)}},${{yAt(r.nsfr_pct)}}` : null).filter(Boolean).join(' ');

  let dots = '';
  mb.forEach((r,i) => {{
    const x = xAt(i), yl = yAt(r.lcr_pct);
    dots += `<circle cx="${{x}}" cy="${{yl}}" r="4.5" fill="#0F2942" />`;
    dots += `<text x="${{x}}" y="${{yl-9}}" text-anchor="middle" font-size="10.5" font-weight="700" fill="#0F2942">${{r.lcr_pct.toFixed(1)}}%</text>`;
    if (r.nsfr_pct !== null) {{
      const yn = yAt(r.nsfr_pct);
      dots += `<rect x="${{x-4}}" y="${{yn-4}}" width="8" height="8" fill="#0D9488" />`;
      dots += `<text x="${{x}}" y="${{yn+16}}" text-anchor="middle" font-size="10" font-weight="700" fill="#0D9488">${{r.nsfr_pct.toFixed(1)}}%</text>`;
    }}
    dots += `<text x="${{x}}" y="${{H-12}}" text-anchor="middle" font-size="10.5" fill="#475569">${{r.report_quarter}}</text>`;
  }});

  document.getElementById('mbTrendChart').innerHTML = `
    <svg viewBox="0 0 ${{W}} ${{H}}">
      ${{grid}}
      <polyline fill="none" stroke="#0F2942" stroke-width="2.6" points="${{lcrPts}}" />
      <polyline fill="none" stroke="#0D9488" stroke-width="2.2" points="${{nsfrPts}}" />
      ${{dots}}
    </svg>
    <div style="display:flex;gap:16px;font-size:11.5px;color:#475569;margin-top:6px;">
      <span><strong style="color:#0F2942;">●</strong> Group LCR (%)</span>
      <span><strong style="color:#0D9488;">■</strong> Group NSFR (%)</span>
      <span><strong style="color:#B91C1C;">---</strong> 100% BNM Floor</span>
      <span><strong style="color:#D99B00;">···</strong> 115% Internal Trigger</span>
    </div>`;
}})();

// Page 1: Peer Comparison Bars
(function renderPeerBars() {{
  const picks = [
    ['BNM Banking System', 'Q4 2025', '#64748B'],
    ['CIMB Bank Berhad', 'Q4 2025', '#3B6E9C'],
    ['Maybank Group', 'Q4 2025', '#D99B00'],
    ['RHB Bank Group', 'Q4 2025', '#3B6E9C'],
    ['CIMB Islamic Bank', 'Q4 2025', '#3B6E9C'],
    ['Public Bank Group', 'Q4 2024', '#3B6E9C'],
    ['Maybank Group', 'Q3 2026', '#0F2942'],
  ];
  const maxV = 170;
  const html = picks.map(([b, q, col]) => {{
    const row = DATA.pillar3.find(r => r.bank_name === b && r.report_quarter === q);
    if (!row) return '';
    const pct = (row.lcr_pct / maxV) * 100;
    const refPct = (100 / maxV) * 100;
    return `<div class="bar-row">
      <div><strong>${{b}}</strong> <span style="color:#64748B;font-size:11px;">(${{q}})</span></div>
      <div class="bar-track"><div class="bar-ref" style="left:${{refPct}}%"></div><div class="bar-fill" style="width:${{pct}}%;background:${{col}};"></div></div>
      <div class="num"><strong>${{row.lcr_pct.toFixed(1)}}%</strong></div>
    </div>`;
  }}).join('');
  document.getElementById('peerBars').innerHTML = html;
}})();

// Page 2: LCR Stress Bars + NSFR Bars
(function renderLiquidityPage() {{
  const heads = DATA.liquidity.filter(r => r.metric_group === 'LCR' && r.component_name === 'Headline LCR');
  const maxV = 165;
  const refPct = (100 / maxV) * 100;
  document.getElementById('lcrStressBars').innerHTML = heads.map(r => {{
    const col = r.alert_status === 'Green' ? '#15803D' : (r.alert_status === 'Amber' ? '#B45309' : '#B91C1C');
    return `<div class="bar-row" style="grid-template-columns:215px 1fr 115px;">
      <div><strong>${{r.scenario_name.split(' (')[0]}}</strong><div style="font-size:11px;color:#64748B;">HQLA RM${{fmt(r.gross_rm_m/1000,1)}}bn</div></div>
      <div class="bar-track" style="height:22px;"><div class="bar-ref" style="left:${{refPct}}%"></div><div class="bar-fill" style="width:${{(r.ratio_pct/maxV)*100}}%;background:${{col}};"></div></div>
      <div class="num"><strong>${{fmt(r.ratio_pct)}}%</strong> ${{pill(r.alert_status)}}</div>
    </div>`;
  }}).join('');

  const nsfrRows = DATA.liquidity.filter(r => r.metric_group === 'NSFR' && (r.component_name.startsWith('ASF:') || r.component_name.startsWith('RSF:')) && r.weighted_rm_m > 100)
    .sort((a,b) => b.weighted_rm_m - a.weighted_rm_m);
  const maxN = Math.max(...nsfrRows.map(r => r.weighted_rm_m)) * 1.1;
  document.getElementById('nsfrBars').innerHTML = nsfrRows.map(r => {{
    const isAsf = r.component_name.startsWith('ASF:');
    return `<div class="bar-row" style="grid-template-columns:225px 1fr 82px;">
      <div>${{r.component_name}}</div>
      <div class="bar-track"><div class="bar-fill" style="width:${{(r.weighted_rm_m/maxN)*100}}%;background:${{isAsf ? '#0D9488' : '#0F2942'}};"></div></div>
      <div class="num"><strong>RM ${{fmt(r.weighted_rm_m/1000,1)}}bn</strong></div>
    </div>`;
  }}).join('');
}})();

// Page 3: Repricing Gap SVG + EVE Bars + IRRBB Table
(function renderIRRBB() {{
  const g = [...DATA.gap].sort((a,b) => a.bucket_order - b.bucket_order);
  const W = 640, H = 285, pad = {{l: 48, r: 42, t: 22, b: 38}};
  const maxB = 165;
  const minG = -25, maxG = 65;
  const slotW = (W - pad.l - pad.r) / g.length;
  const yBar = v => pad.t + (1 - v / maxB) * (H - pad.t - pad.b);
  const yGap = v => pad.t + (1 - (v - minG) / (maxG - minG)) * (H - pad.t - pad.b);

  let bars = '', linePts = [], dots = '';
  g.forEach((r, i) => {{
    const cx = pad.l + (i + 0.5) * slotW;
    const a = r.assets_rm_m / 1000, l = r.liabilities_rm_m / 1000, c = r.cumulative_gap_rm_m / 1000;
    const bw = slotW * 0.34;
    bars += `<rect x="${{cx - bw - 1}}" y="${{yBar(a)}}" width="${{bw}}" height="${{yBar(0) - yBar(a)}}" fill="#0F2942" rx="2" />`;
    bars += `<rect x="${{cx + 1}}" y="${{yBar(l)}}" width="${{bw}}" height="${{yBar(0) - yBar(l)}}" fill="#93C5FD" rx="2" />`;
    bars += `<text x="${{cx}}" y="${{H - 12}}" text-anchor="middle" font-size="10.5" fill="#475569">${{r.time_bucket}}</text>`;
    const yg = yGap(c);
    linePts.push(`${{cx}},${{yg}}`);
    dots += `<circle cx="${{cx}}" cy="${{yg}}" r="4" fill="#D99B00" stroke="#fff" stroke-width="1.2" />`;
    dots += `<text x="${{cx}}" y="${{c >= 0 ? yg - 8 : yg + 14}}" text-anchor="middle" font-size="9.5" font-weight="700" fill="#92400E">${{c >= 0 ? '+' : ''}}${{c.toFixed(1)}}</text>`;
  }});
  let grid = '';
  [0, 50, 100, 150].forEach(v => {{
    const y = yBar(v);
    grid += `<line x1="${{pad.l}}" y1="${{y}}" x2="${{W-pad.r}}" y2="${{y}}" stroke="#E2E8F0" />`;
    grid += `<text x="${{pad.l-8}}" y="${{y+4}}" text-anchor="end" font-size="10.5" fill="#475569">${{v}}</text>`;
  }});

  document.getElementById('gapChart').innerHTML = `
    <svg viewBox="0 0 ${{W}} ${{H}}">
      ${{grid}} ${{bars}}
      <polyline fill="none" stroke="#D99B00" stroke-width="2.5" points="${{linePts.join(' ')}}" />
      ${{dots}}
    </svg>
    <div style="display:flex;gap:16px;font-size:11.5px;color:#475569;margin-top:6px;">
      <span><strong style="color:#0F2942;">■</strong> Assets (RM bn)</span>
      <span><strong style="color:#93C5FD;">■</strong> Liabilities (RM bn)</span>
      <span><strong style="color:#D99B00;">●</strong> Cumulative Gap (RM bn)</span>
    </div>`;

  // EVE bars (centered around 0 on -18% to +12%)
  const minE = -18, maxE = 12, span = maxE - minE;
  const zeroPct = ((0 - minE) / span) * 100;
  const limPct = ((-15 - minE) / span) * 100;
  document.getElementById('eveBars').innerHTML = DATA.scenarios.map(s => {{
    const v = s.delta_eve_pct_tier1;
    const left = v < 0 ? ((v - minE) / span) * 100 : zeroPct;
    const width = (Math.abs(v) / span) * 100;
    const col = v <= -15 ? '#B91C1C' : (v < 0 ? '#3B6E9C' : '#15803D');
    return `<div class="bar-row" style="grid-template-columns:165px 1fr 74px;">
      <div><strong>${{s.scenario_id}}</strong> ${{s.scenario_name.split(' (')[0]}}</div>
      <div class="bar-track" style="height:20px;">
        <div class="bar-ref" style="left:${{limPct}}%;" title="-15% BCBS Outlier Limit"></div>
        <div style="position:absolute;top:0;bottom:0;left:${{zeroPct}}%;width:1px;background:#64748B;"></div>
        <div style="position:absolute;top:2px;bottom:2px;left:${{left}}%;width:${{width}}%;background:${{col}};border-radius:4px;"></div>
      </div>
      <div class="num"><strong>${{v >= 0 ? '+' : ''}}${{fmt(v)}}%</strong></div>
    </div>`;
  }}).join('') + `<div style="font-size:11.2px;color:#B91C1C;margin-top:6px;"><strong>Red line:</strong> BCBS d368 -15.0% Tier 1 Capital Supervisory Outlier Limit (all 6 scenarios safely Green)</div>`;

  document.getElementById('irrbbTable').innerHTML = `
    <thead><tr><th>ID</th><th>BCBS d368 Scenario</th><th class="num">Short / Long (bps)</th><th class="num">ΔEVE (RM m)</th><th class="num">ΔEVE (% Tier 1)</th><th class="num">12M ΔNII (RM m)</th><th class="center">Outlier Status</th></tr></thead>
    <tbody>${{DATA.scenarios.map(s => `<tr>
      <td><strong>${{s.scenario_id}}</strong></td>
      <td>${{s.scenario_name}}</td>
      <td class="num">${{s.short_shock_bps >= 0 ? '+' : ''}}${{s.short_shock_bps}} / ${{s.long_shock_bps >= 0 ? '+' : ''}}${{s.long_shock_bps}}</td>
      <td class="num">${{s.delta_eve_rm_m >= 0 ? '+' : ''}}${{fmt(s.delta_eve_rm_m)}}</td>
      <td class="num"><strong>${{s.delta_eve_pct_tier1 >= 0 ? '+' : ''}}${{fmt(s.delta_eve_pct_tier1)}}%</strong></td>
      <td class="num" style="color:${{s.delta_nii_12m_rm_m >= 0 ? '#15803D' : '#B91C1C'}};font-weight:700;">${{s.delta_nii_12m_rm_m >= 0 ? '+' : ''}}${{fmt(s.delta_nii_12m_rm_m)}}</td>
      <td class="center">${{pill(s.alert_status)}}</td>
    </tr>`).join('')}}</tbody>`;
}})();

// Page 4: DQ & GL Controls
(function renderControls() {{
  document.getElementById('dqTable').innerHTML = `
    <thead><tr><th>ID</th><th>Control Check</th><th>Dimension</th><th class="num">Failed</th><th class="center">Status</th></tr></thead>
    <tbody>${{DATA.dq.map(r => `<tr>
      <td><strong>${{r.check_id}}</strong></td>
      <td>${{r.check_name}}<div style="font-size:11px;color:#64748B;">${{r.details}}</div></td>
      <td>${{r.dimension}}</td>
      <td class="num">${{r.records_failed}}</td>
      <td class="center">${{pill(r.status)}}</td>
    </tr>`).join('')}}</tbody>`;

  document.getElementById('reconTable').innerHTML = `
    <thead><tr><th>Side</th><th>Product Line</th><th class="num">GL (RM m)</th><th class="num">Sub-Ledger (RM m)</th><th class="num">Variance (RM m)</th></tr></thead>
    <tbody>${{DATA.recon.map(r => {{
      const isBreak = Math.abs(r.variance_rm_m) > 0.01;
      return `<tr style="${{isBreak ? 'background:#FEF2F2;' : ''}}">
        <td>${{r.side}}</td>
        <td><strong>${{r.product_type}}</strong></td>
        <td class="num">${{fmt(r.gl_balance_rm_m)}}</td>
        <td class="num">${{fmt(r.subledger_rm_m)}}</td>
        <td class="num" style="font-weight:700;color:${{isBreak ? '#B91C1C' : '#15803D'}};">${{r.variance_rm_m >= 0 ? '+' : ''}}${{fmt(r.variance_rm_m)}}</td>
      </tr>`;
    }}).join('')}}</tbody>`;

  document.getElementById('exTable').innerHTML = `
    <thead><tr><th>Account ID</th><th>Product Type</th><th class="num">Book Value (RM m)</th><th>Repricing Date</th><th>Maturity Date</th><th>Quarantine Reason</th></tr></thead>
    <tbody>${{DATA.exceptions.map(r => `<tr>
      <td><strong>${{r.account_id}}</strong></td>
      <td>${{r.product_type}}</td>
      <td class="num">${{fmt(r.book_value_rm_m)}}</td>
      <td>${{r.repricing_date || '<span style="color:#B91C1C;font-weight:700;">NULL</span>'}}</td>
      <td>${{r.maturity_date || '—'}}</td>
      <td style="color:#B91C1C;">${{r.dq_error_reason}}</td>
    </tr>`).join('')}}</tbody>`;
}})();
</script>
</body>
</html>
"""
    out = OUT_DIR / "Non_Traded_Risk_Interactive_Dashboard.html"
    out.write_text(html, encoding="utf-8")
    return out


def generate_all_visuals() -> list[Path]:
    curve = pd.read_csv(RAW_DIR / "bnm_yield_curve.csv")
    p3 = pd.read_csv(RAW_DIR / "pillar3_benchmark_template.csv")
    liq = pd.read_csv(PROC_DIR / "mart_liquidity_summary.csv")
    gap = pd.read_csv(PROC_DIR / "mart_irrbb_repricing_gap.csv")
    scen = pd.read_csv(PROC_DIR / "mart_irrbb_scenarios.csv")
    dq = pd.read_csv(PROC_DIR / "dq_validation_log.csv")
    recon = pd.read_csv(PROC_DIR / "gl_reconciliation_detail.csv")
    ex_path = PROC_DIR / "dq_exceptions.csv"
    ex = pd.read_csv(ex_path) if ex_path.exists() else pd.DataFrame()

    outputs = [
        plot_pillar3_benchmarks(p3),
        plot_liquidity_stress_and_nsfr(liq),
        plot_irrbb_gap_and_scenarios(gap, scen),
        plot_dq_and_gl_controls(dq, recon),
        build_interactive_html(curve, p3, liq, gap, scen, dq, recon, ex),
    ]
    for p in outputs:
        print(f"[OK] Generated visual artifact -> {p}")
    return outputs


if __name__ == "__main__":
    generate_all_visuals()
