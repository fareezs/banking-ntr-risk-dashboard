"""
04_risk_engine.py
Non-Traded Risk Analytics Engine:
- Basel III Liquidity Coverage Ratio (LCR) with Level 2A/2B haircuts, 40%/15% caps,
  75% inflow cap, and 3 stress scenarios (Base, Moderate Deposit Run, Severe Wholesale Freeze)
- Basel III Net Stable Funding Ratio (NSFR: ASF / RSF)
- IRRBB Repricing Maturity Gap across 8 time buckets
- IRRBB 6 Standard BCBS d368 Interest-Rate Shock Scenarios:
  * Delta EVE (present-value discounting off BNM MGS yield curve) + 15% Tier 1 Outlier Test
  * Delta NII (12-month earnings sensitivity with product-level pass-through betas)
"""

from __future__ import annotations

from pathlib import Path
import sqlite3
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
PROC_DIR = ROOT / "data" / "processed"
DB_PATH = ROOT / "data" / "ntr_risk.db"

# Standard IRRBB Repricing Buckets (upper bound in days, label, midpoint in years)
TIME_BUCKETS = [
    (30, "0-1M", 1 / 24),
    (90, "1-3M", 2 / 12),
    (180, "3-6M", 4.5 / 12),
    (365, "6-12M", 9 / 12),
    (730, "1-2Y", 1.5),
    (1095, "2-3Y", 2.5),
    (1825, "3-5Y", 4.0),
    (99999, ">5Y", 7.5),
]

# Six BCBS d368 Standardized IRRBB Shock Scenarios (MYR calibrated +/-200 bps parallel)
BCBS_SCENARIOS = [
    ("S1", "Parallel Up (+200 bps)", +200.0, +200.0, "parallel"),
    ("S2", "Parallel Down (-200 bps)", -200.0, -200.0, "parallel"),
    ("S3", "Steepener (Short -150 / Long +150)", -150.0, +150.0, "steepener"),
    ("S4", "Flattener (Short +150 / Long -150)", +150.0, -150.0, "flattener"),
    ("S5", "Short Rate Up (+250 bps)", +250.0, 0.0, "short_up"),
    ("S6", "Short Rate Down (-250 bps)", -250.0, 0.0, "short_down"),
]


def liquidity_alert(ratio_pct: float, floor: float = 100.0, trigger: float = 115.0) -> str:
    if ratio_pct < floor:
        return "Red"
    if ratio_pct < trigger:
        return "Amber"
    return "Green"


def compute_liquidity_marts(df: pd.DataFrame) -> pd.DataFrame:
    report_date = str(df["report_date"].iloc[0])
    rows = []

    stress_configs = [
        ("Base Case", 1.00, 1.00, 1.00),
        ("Moderate Deposit Run (+15% Retail/Corp Outflow)", 1.00, 1.15, 0.90),
        ("Severe Wholesale Freeze (+30% Outflow, -5% HQLA)", 0.95, 1.30, 0.75),
    ]

    for scen_name, hqla_mult, out_mult, in_mult in stress_configs:
        l1_gross = float(df.loc[df["hqla_level"] == "Level 1", "book_value_rm_m"].sum())
        l2a_gross = float(df.loc[df["hqla_level"] == "Level 2A", "book_value_rm_m"].sum())
        l2b_gross = float(df.loc[df["hqla_level"] == "Level 2B", "book_value_rm_m"].sum())

        l1_w = l1_gross * hqla_mult
        l2a_w = l2a_gross * 0.85 * hqla_mult
        l2b_w = l2b_gross * 0.50 * hqla_mult
        # Enforce Basel III Annex 1 HQLA caps:
        # - Level 2B <= 15% of post-cap total HQLA: min((15/85)*(L1 + L2A), (15/60)*L1)
        # - Total Level 2 (L2A + L2B) <= 40% of total HQLA: L2 <= (40/60)*L1
        l2b_capped = min(l2b_w, (15.0 / 85.0) * (l1_w + l2a_w), (15.0 / 60.0) * l1_w)
        l2_capped = min(l2a_w + l2b_capped, (40.0 / 60.0) * l1_w)
        total_hqla = l1_w + l2_capped

        out_df = df[df["lcr_cashflow_type"] == "Outflow"]
        in_df = df[df["lcr_cashflow_type"] == "Inflow"]

        gross_out_bal = float(out_df["book_value_rm_m"].sum())
        weighted_out = float((out_df["book_value_rm_m"] * out_df["lcr_factor"]).sum()) * out_mult
        gross_in_bal = float(in_df["book_value_rm_m"].sum())
        raw_weighted_in = float((in_df["book_value_rm_m"] * in_df["lcr_factor"]).sum()) * in_mult
        # Enforce Basel III 75% Inflow Cap
        capped_in = min(raw_weighted_in, 0.75 * weighted_out)
        net_outflows = max(weighted_out - capped_in, 1.0)
        lcr_pct = (total_hqla / net_outflows) * 100.0

        rows.extend(
            [
                (report_date, scen_name, "LCR", "HQLA Level 1", l1_gross, l1_w, None, 100.0, 115.0, None),
                (report_date, scen_name, "LCR", "HQLA Level 2 (Post-Haircut/Cap)", l2a_gross + l2b_gross, l2_capped, None, 100.0, 115.0, None),
                (report_date, scen_name, "LCR", "Total Stock of HQLA", l1_gross + l2a_gross + l2b_gross, total_hqla, None, 100.0, 115.0, None),
                (report_date, scen_name, "LCR", "Total Cash Outflows (30D)", gross_out_bal, weighted_out, None, 100.0, 115.0, None),
                (report_date, scen_name, "LCR", "Capped Cash Inflows (30D, <=75%)", gross_in_bal, capped_in, None, 100.0, 115.0, None),
                (report_date, scen_name, "LCR", "Total Net Cash Outflows", gross_out_bal, net_outflows, None, 100.0, 115.0, None),
                (report_date, scen_name, "LCR", "Headline LCR", total_hqla, net_outflows, round(lcr_pct, 2), 100.0, 115.0, liquidity_alert(lcr_pct, 100.0, 115.0)),
            ]
        )

    # NSFR (1-Year Structural Funding — Base Case + Product Breakdown)
    asf_df = df[df["side"].isin(["Liability", "Equity"])]
    rsf_df = df[df["side"] == "Asset"]

    total_asf = float((asf_df["book_value_rm_m"] * asf_df["asf_factor"]).sum())
    total_rsf = float((rsf_df["book_value_rm_m"] * rsf_df["rsf_factor"]).sum())
    nsfr_pct = (total_asf / total_rsf) * 100.0 if total_rsf > 0 else 0.0

    for prod, grp in asf_df.groupby("product_type"):
        g_bal = float(grp["book_value_rm_m"].sum())
        w_bal = float((grp["book_value_rm_m"] * grp["asf_factor"]).sum())
        rows.append((report_date, "Base Case", "NSFR", f"ASF: {prod}", g_bal, w_bal, None, 100.0, 110.0, None))

    for prod, grp in rsf_df.groupby("product_type"):
        g_bal = float(grp["book_value_rm_m"].sum())
        w_bal = float((grp["book_value_rm_m"] * grp["rsf_factor"]).sum())
        rows.append((report_date, "Base Case", "NSFR", f"RSF: {prod}", g_bal, w_bal, None, 100.0, 110.0, None))

    rows.append((report_date, "Base Case", "NSFR", "Total Available Stable Funding (ASF)", float(asf_df["book_value_rm_m"].sum()), total_asf, None, 100.0, 110.0, None))
    rows.append((report_date, "Base Case", "NSFR", "Total Required Stable Funding (RSF)", float(rsf_df["book_value_rm_m"].sum()), total_rsf, None, 100.0, 110.0, None))
    rows.append((report_date, "Base Case", "NSFR", "Headline NSFR", total_asf, total_rsf, round(nsfr_pct, 2), 100.0, 110.0, liquidity_alert(nsfr_pct, 100.0, 110.0)))

    liq_df = pd.DataFrame(
        rows,
        columns=[
            "report_date",
            "scenario_name",
            "metric_group",
            "component_name",
            "gross_rm_m",
            "weighted_rm_m",
            "ratio_pct",
            "regulatory_floor",
            "internal_trigger",
            "alert_status",
        ],
    )
    liq_df["gross_rm_m"] = liq_df["gross_rm_m"].round(2)
    liq_df["weighted_rm_m"] = liq_df["weighted_rm_m"].round(2)
    return liq_df


def assign_bucket(days: int) -> tuple[int, str, float]:
    for idx, (max_d, label, mid_y) in enumerate(TIME_BUCKETS, start=1):
        if days <= max_d:
            return idx, label, mid_y
    return len(TIME_BUCKETS), TIME_BUCKETS[-1][1], TIME_BUCKETS[-1][2]


def shock_bps_at_tenor(tenor_years: float, short_bps: float, long_bps: float, shape: str) -> float:
    """BCBS d368 smooth exponential scalar decay (tau = 4 years) across the yield curve."""
    s_short = np.exp(-tenor_years / 4.0)
    s_long = 1.0 - s_short
    if shape == "parallel":
        return short_bps
    if shape in ("steepener", "flattener"):
        return short_bps * s_short + long_bps * s_long
    if shape in ("short_up", "short_down"):
        return short_bps * s_short
    return short_bps


def compute_irrbb_marts(df: pd.DataFrame, curve: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    report_date = str(df["report_date"].iloc[0])
    rpt_dt = pd.to_datetime(report_date)

    # Exclude non-interest equity from rate-sensitive cash flows; retain Tier 1 Capital as EVE denominator
    tier1_capital = float(df.loc[df["side"] == "Equity", "book_value_rm_m"].sum())
    ir_df = df[df["side"].isin(["Asset", "Liability"])].copy()
    ir_df["days_to_reprice"] = (pd.to_datetime(ir_df["repricing_date"]) - rpt_dt).dt.days.clip(lower=1)

    bucket_info = ir_df["days_to_reprice"].apply(assign_bucket)
    ir_df["bucket_order"] = [b[0] for b in bucket_info]
    ir_df["time_bucket"] = [b[1] for b in bucket_info]
    ir_df["midpoint_years"] = [b[2] for b in bucket_info]

    # 1. Repricing Maturity Gap Table
    gap_rows = []
    cum_gap = 0.0
    for idx, (_, label, mid_y) in enumerate(TIME_BUCKETS, start=1):
        b_df = ir_df[ir_df["bucket_order"] == idx]
        a_val = float(b_df.loc[b_df["side"] == "Asset", "book_value_rm_m"].sum())
        l_val = float(b_df.loc[b_df["side"] == "Liability", "book_value_rm_m"].sum())
        p_gap = a_val - l_val
        cum_gap += p_gap
        gap_rows.append(
            {
                "report_date": report_date,
                "bucket_order": idx,
                "time_bucket": label,
                "midpoint_years": round(mid_y, 4),
                "assets_rm_m": round(a_val, 2),
                "liabilities_rm_m": round(l_val, 2),
                "periodic_gap_rm_m": round(p_gap, 2),
                "cumulative_gap_rm_m": round(cum_gap, 2),
            }
        )
    gap_df = pd.DataFrame(gap_rows)

    # Interpolate baseline BNM MGS yield curve at each bucket midpoint
    curve_sorted = curve.sort_values("tenor_years")
    base_yields = np.interp(
        gap_df["midpoint_years"].values,
        curve_sorted["tenor_years"].values,
        curve_sorted["yield_pct"].values,
    ) / 100.0

    # Compute Base EVE using continuous discounting of net repricing cash flows (with coupon carry proxy)
    # Signed net cash flow per bucket (Assets +, Liabilities -)
    net_cf = gap_df["periodic_gap_rm_m"].values
    t = gap_df["midpoint_years"].values
    base_df_factors = np.exp(-base_yields * t)
    base_eve = float(np.sum(net_cf * base_df_factors))

    # Pre-filter <=12M accounts for 12-month Delta NII calculation with behavioral betas
    nii_df = ir_df[ir_df["days_to_reprice"] <= 365].copy()
    nii_df["remaining_year_frac"] = (365.0 - nii_df["days_to_reprice"]) / 365.0
    nii_df["signed_vol"] = np.where(nii_df["side"] == "Asset", 1.0, -1.0) * nii_df["book_value_rm_m"]

    scen_rows = []
    for scen_id, scen_name, s_bps, l_bps, shape in BCBS_SCENARIOS:
        shocks_pct = np.array([shock_bps_at_tenor(ty, s_bps, l_bps, shape) / 10_000.0 for ty in t])
        # Floor shocked yields at 0.0%
        shocked_yields = np.maximum(base_yields + shocks_pct, 0.0)
        shocked_eve = float(np.sum(net_cf * np.exp(-shocked_yields * t)))
        delta_eve = shocked_eve - base_eve
        delta_eve_pct_t1 = (delta_eve / tier1_capital) * 100.0 if tier1_capital > 0 else 0.0

        # 12-Month Delta NII using tenor-specific shock * behavioral pass-through beta * remaining fraction of year
        acct_shocks = np.array(
            [shock_bps_at_tenor(d / 365.0, s_bps, l_bps, shape) / 10_000.0 for d in nii_df["days_to_reprice"]]
        )
        delta_nii = float(
            np.sum(nii_df["signed_vol"].values * nii_df["pass_through_beta"].values * acct_shocks * nii_df["remaining_year_frac"].values)
        )

        # BCBS Supervisory Outlier Test: adverse EVE drop > 15% of Tier 1 Capital = Red; > 10% = Amber
        adverse_drop_pct = -delta_eve_pct_t1 if delta_eve_pct_t1 < 0 else 0.0
        if adverse_drop_pct >= 15.0:
            alert = "Red"
        elif adverse_drop_pct >= 10.0:
            alert = "Amber"
        else:
            alert = "Green"

        scen_rows.append(
            {
                "report_date": report_date,
                "scenario_id": scen_id,
                "scenario_name": scen_name,
                "short_shock_bps": s_bps,
                "long_shock_bps": l_bps,
                "base_eve_rm_m": round(base_eve, 2),
                "shocked_eve_rm_m": round(shocked_eve, 2),
                "delta_eve_rm_m": round(delta_eve, 2),
                "delta_eve_pct_tier1": round(delta_eve_pct_t1, 2),
                "delta_nii_12m_rm_m": round(delta_nii, 2),
                "outlier_threshold_pct": -15.0,
                "alert_status": alert,
            }
        )

    scen_df = pd.DataFrame(scen_rows)
    return gap_df, scen_df


def run_risk_engine() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    clean_df = pd.read_csv(PROC_DIR / "banking_book_clean.csv")
    curve_df = pd.read_csv(RAW_DIR / "bnm_yield_curve.csv")

    liq_df = compute_liquidity_marts(clean_df)
    gap_df, scen_df = compute_irrbb_marts(clean_df, curve_df)

    liq_df.to_csv(PROC_DIR / "mart_liquidity_summary.csv", index=False)
    gap_df.to_csv(PROC_DIR / "mart_irrbb_repricing_gap.csv", index=False)
    scen_df.to_csv(PROC_DIR / "mart_irrbb_scenarios.csv", index=False)

    conn = sqlite3.connect(DB_PATH)
    liq_df.to_sql("mart_liquidity_summary", conn, if_exists="replace", index=False)
    gap_df.to_sql("mart_irrbb_repricing_gap", conn, if_exists="replace", index=False)
    scen_df.to_sql("mart_irrbb_scenarios", conn, if_exists="replace", index=False)
    conn.commit()
    conn.close()

    base_lcr = liq_df.loc[(liq_df["scenario_name"] == "Base Case") & (liq_df["component_name"] == "Headline LCR"), "ratio_pct"].iloc[0]
    base_nsfr = liq_df.loc[liq_df["component_name"] == "Headline NSFR", "ratio_pct"].iloc[0]
    worst_eve = scen_df["delta_eve_pct_tier1"].min()
    nii_up = scen_df.loc[scen_df["scenario_id"] == "S1", "delta_nii_12m_rm_m"].iloc[0]

    print(f"[OK] Liquidity Engine: Base LCR = {base_lcr:.2f}% | Base NSFR = {base_nsfr:.2f}%")
    print(f"[OK] IRRBB Engine: Worst Delta EVE = {worst_eve:+.2f}% of Tier 1 Capital | Delta NII (+200bps) = RM{nii_up:+,.2f}m")
    return liq_df, gap_df, scen_df


if __name__ == "__main__":
    run_risk_engine()
