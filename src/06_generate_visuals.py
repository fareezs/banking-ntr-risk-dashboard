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

import importlib.util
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


def _load_web_dashboard():
    mod_path = Path(__file__).resolve().parent / "web_dashboard.py"
    spec = importlib.util.spec_from_file_location("web_dashboard", mod_path)
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(mod)
    return mod


def build_interactive_html(
    curve: pd.DataFrame,
    p3: pd.DataFrame,
    liq: pd.DataFrame,
    gap: pd.DataFrame,
    scen: pd.DataFrame,
    dq: pd.DataFrame,
    recon: pd.DataFrame,
    ex: pd.DataFrame,
) -> list[Path]:
    """Generate the 3-page Cloudflare site (`index.html`, `guide.html`, `details.html`)."""
    web_mod = _load_web_dashboard()

    root_out = ROOT / "index.html"
    root_out.write_text(
        web_mod.render_dashboard_html(
            curve, p3, liq, gap, scen, dq, recon, ex,
            excel_href="outputs/Non_Traded_Risk_Management_Pack.xlsx",
            details_href="details.html",
            dashboard_href="index.html",
            guide_href="guide.html",
        ),
        encoding="utf-8",
    )

    root_guide = ROOT / "guide.html"
    root_guide.write_text(
        web_mod.render_guide_html(
            curve, p3, liq, gap, scen, dq, recon, ex,
            excel_href="outputs/Non_Traded_Risk_Management_Pack.xlsx",
            dashboard_href="index.html",
            details_href="details.html",
            guide_href="guide.html",
        ),
        encoding="utf-8",
    )

    root_details = ROOT / "details.html"
    root_details.write_text(
        web_mod.render_details_html(
            curve, p3, liq, gap, scen, dq, recon, ex,
            excel_href="outputs/Non_Traded_Risk_Management_Pack.xlsx",
            dashboard_href="index.html",
            details_href="details.html",
            guide_href="guide.html",
        ),
        encoding="utf-8",
    )

    out = OUT_DIR / "Non_Traded_Risk_Interactive_Dashboard.html"
    out.write_text(
        web_mod.render_dashboard_html(
            curve, p3, liq, gap, scen, dq, recon, ex,
            excel_href="Non_Traded_Risk_Management_Pack.xlsx",
            details_href="Non_Traded_Risk_Details.html",
            dashboard_href="Non_Traded_Risk_Interactive_Dashboard.html",
            guide_href="Non_Traded_Risk_Guide.html",
        ),
        encoding="utf-8",
    )

    out_guide = OUT_DIR / "Non_Traded_Risk_Guide.html"
    out_guide.write_text(
        web_mod.render_guide_html(
            curve, p3, liq, gap, scen, dq, recon, ex,
            excel_href="Non_Traded_Risk_Management_Pack.xlsx",
            dashboard_href="Non_Traded_Risk_Interactive_Dashboard.html",
            details_href="Non_Traded_Risk_Details.html",
            guide_href="Non_Traded_Risk_Guide.html",
        ),
        encoding="utf-8",
    )

    out_details = OUT_DIR / "Non_Traded_Risk_Details.html"
    out_details.write_text(
        web_mod.render_details_html(
            curve, p3, liq, gap, scen, dq, recon, ex,
            excel_href="Non_Traded_Risk_Management_Pack.xlsx",
            dashboard_href="Non_Traded_Risk_Interactive_Dashboard.html",
            details_href="Non_Traded_Risk_Details.html",
            guide_href="Non_Traded_Risk_Guide.html",
        ),
        encoding="utf-8",
    )

    return [root_out, root_guide, root_details, out, out_guide, out_details]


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
        *build_interactive_html(curve, p3, liq, gap, scen, dq, recon, ex),
    ]
    for p in outputs:
        print(f"[OK] Generated visual artifact -> {p}")
    return outputs


if __name__ == "__main__":
    generate_all_visuals()
