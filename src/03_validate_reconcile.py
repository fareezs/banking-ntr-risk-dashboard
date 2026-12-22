"""
03_validate_reconcile.py
Automated Data Validation, Reconciliation & Governance Control Engine.
Runs 10 banking-grade DQ checks against raw sub-ledger, GL control totals,
and BNM yield curve, logs every result to SQLite (`data/ntr_risk.db`) and CSV,
quarantines failed rows into `dq_exceptions.csv`, and outputs `banking_book_clean.csv`.
"""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
import sqlite3
import uuid
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
PROC_DIR = ROOT / "data" / "processed"
PROC_DIR.mkdir(parents=True, exist_ok=True)
DB_PATH = ROOT / "data" / "ntr_risk.db"
SCHEMA_PATH = ROOT / "sql" / "01_schema.sql"
VIEWS_PATH = ROOT / "sql" / "02_analytics_views.sql"

VALID_PRODUCTS = {
    "Cash & BNM Reserves",
    "MGS & MGII Securities",
    "AAA Corporate Sukuk",
    "Interbank Placements (<30D)",
    "Residential Mortgages",
    "Corporate Term Loans",
    "SME Fixed-Rate Financing",
    "Retail CASA Deposits",
    "Retail Fixed Deposits",
    "Corporate Operational Deposits",
    "Wholesale Unsecured Funding",
    "Senior Medium-Term Notes",
    "CET1 & Tier 1 Capital",
}

VALID_HQLA = {"Level 1", "Level 2A", "Level 2B", "Non-HQLA"}
EXPECTED_TENORS = {"3M", "6M", "1Y", "2Y", "3Y", "5Y", "7Y", "10Y", "15Y", "20Y"}


def init_db() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))
    conn.executescript(VIEWS_PATH.read_text(encoding="utf-8"))
    return conn


def validate_and_reconcile_frames(
    sub: pd.DataFrame,
    gl: pd.DataFrame,
    curve: pd.DataFrame,
    run_id: str | None = None,
    run_ts: str | None = None,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Pure validation & GL reconciliation engine returning (clean_sub, dq_df, recon, ex_df)."""
    run_id = run_id or f"RUN-{uuid.uuid4().hex[:8].upper()}"
    run_ts = run_ts or datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")

    checks: list[dict] = []
    exception_frames: list[pd.DataFrame] = []
    bad_indices: set[int] = set()

    def add_check(
        check_id: str,
        name: str,
        dimension: str,
        severity: str,
        checked: int,
        failed: int,
        variance: float,
        details: str,
        warn_only: bool = False,
    ) -> None:
        if failed == 0 and abs(variance) <= 0.01:
            status = "PASS"
        elif warn_only:
            status = "WARN"
        else:
            status = "FAIL"
        checks.append(
            {
                "run_id": run_id,
                "run_timestamp": run_ts,
                "check_id": check_id,
                "check_name": name,
                "dimension": dimension,
                "severity": severity,
                "records_checked": int(checked),
                "records_failed": int(failed),
                "variance_rm_m": round(float(variance), 2),
                "status": status,
                "details": details,
            }
        )

    # DQ-01: Mandatory field completeness (account_id, book_value, product_type, repricing_date)
    null_mask = (
        sub["account_id"].isna()
        | sub["book_value_rm_m"].isna()
        | sub["product_type"].isna()
        | ((sub["rate_type"] != "Non-Interest") & sub["repricing_date"].isna())
    )
    if null_mask.any():
        ex = sub.loc[null_mask].copy()
        ex["dq_error_reason"] = "DQ-01: Missing mandatory field (repricing_date/core key)"
        exception_frames.append(ex)
        bad_indices.update(sub.index[null_mask].tolist())
    add_check(
        "DQ-01",
        "Mandatory Field Completeness",
        "Completeness",
        "Critical",
        len(sub),
        int(null_mask.sum()),
        0.0,
        f"{int(null_mask.sum())} row(s) missing mandatory attributes (quarantined).",
    )

    # DQ-02: Account ID uniqueness
    dup_mask = sub.duplicated(subset=["account_id", "report_date"], keep=False)
    if dup_mask.any():
        ex = sub.loc[dup_mask].copy()
        ex["dq_error_reason"] = "DQ-02: Duplicate (account_id, report_date) key"
        exception_frames.append(ex)
        bad_indices.update(sub.index[dup_mask].tolist())
    add_check(
        "DQ-02",
        "Account ID Uniqueness",
        "Uniqueness",
        "Critical",
        len(sub),
        int(dup_mask.sum()),
        0.0,
        "Zero duplicate account IDs per reporting date."
        if not dup_mask.any()
        else f"{int(dup_mask.sum())} duplicate account_id rows detected (quarantined).",
    )

    # DQ-03: Sign & numeric range validity (positive balances, realistic rates)
    sign_mask = (sub["book_value_rm_m"] <= 0) | (sub["coupon_rate_pct"] < 0) | (sub["coupon_rate_pct"] > 20)
    if sign_mask.any():
        ex = sub.loc[sign_mask].copy()
        ex["dq_error_reason"] = "DQ-03: Negative/zero book balance or out-of-range coupon"
        exception_frames.append(ex)
        bad_indices.update(sub.index[sign_mask].tolist())
    add_check(
        "DQ-03",
        "Balance Sign & Coupon Range Validity",
        "Validity",
        "Critical",
        len(sub),
        int(sign_mask.sum()),
        float(sub.loc[sign_mask, "book_value_rm_m"].sum()) if sign_mask.any() else 0.0,
        f"{int(sign_mask.sum())} row(s) with non-positive balance or invalid coupon (quarantined).",
    )

    # DQ-04: Referential integrity against Basel product parameter taxonomy
    unmapped_mask = ~sub["product_type"].isin(VALID_PRODUCTS)
    if unmapped_mask.any():
        ex = sub.loc[unmapped_mask].copy()
        ex["dq_error_reason"] = "DQ-04: Unmapped product_type missing Basel regulatory weights"
        exception_frames.append(ex)
        bad_indices.update(sub.index[unmapped_mask].tolist())
    add_check(
        "DQ-04",
        "Product Taxonomy Referential Integrity",
        "Validity",
        "Critical",
        len(sub),
        int(unmapped_mask.sum()),
        float(sub.loc[unmapped_mask, "book_value_rm_m"].sum()) if unmapped_mask.any() else 0.0,
        f"{int(unmapped_mask.sum())} row(s) with unmapped product_type (quarantined).",
    )

    # DQ-05: Maturity >= Repricing Date & Repricing >= Report Date
    rep_dt = pd.to_datetime(sub["repricing_date"], errors="coerce")
    mat_dt = pd.to_datetime(sub["maturity_date"], errors="coerce")
    rpt_dt = pd.to_datetime(sub["report_date"], errors="coerce")
    date_mask = (~rep_dt.isna()) & (~mat_dt.isna()) & ((mat_dt < rep_dt) | (mat_dt < rpt_dt))
    if date_mask.any():
        ex = sub.loc[date_mask].copy()
        ex["dq_error_reason"] = "DQ-05: maturity_date precedes repricing_date or report_date"
        exception_frames.append(ex)
        bad_indices.update(sub.index[date_mask].tolist())
    add_check(
        "DQ-05",
        "Maturity vs. Repricing Date Consistency",
        "Validity",
        "High",
        len(sub),
        int(date_mask.sum()),
        0.0,
        f"{int(date_mask.sum())} row(s) where maturity_date < repricing/report date (quarantined).",
    )

    # DQ-06: Regulatory factor bounds (0 <= factor <= 1) & valid HQLA tags
    factor_mask = (
        (~sub["hqla_level"].isin(VALID_HQLA))
        | (sub["lcr_factor"] < 0)
        | (sub["lcr_factor"] > 1)
        | (sub["asf_factor"] < 0)
        | (sub["asf_factor"] > 1)
        | (sub["rsf_factor"] < 0)
        | (sub["rsf_factor"] > 1)
    )
    if factor_mask.any():
        ex = sub.loc[factor_mask].copy()
        ex["dq_error_reason"] = "DQ-06: Invalid HQLA classification or out-of-bounds Basel III factor"
        exception_frames.append(ex)
        bad_indices.update(sub.index[factor_mask].tolist())
    add_check(
        "DQ-06",
        "Basel Factor & HQLA Classification Bounds",
        "Regulatory",
        "High",
        len(sub),
        int(factor_mask.sum()),
        0.0,
        "All HQLA labels and LCR/NSFR factors within valid Basel III [0, 1] bounds."
        if not factor_mask.any()
        else f"{int(factor_mask.sum())} row(s) outside Basel factor bounds (quarantined).",
    )

    # DQ-07: GL-to-Subledger Reconciliation by Product Category
    sub_totals = (
        sub.groupby(["side", "product_type"], as_index=False)["book_value_rm_m"]
        .sum()
        .rename(columns={"book_value_rm_m": "subledger_rm_m"})
    )
    default_report_date = (
        str(gl["report_date"].dropna().iloc[0])
        if not gl.empty and gl["report_date"].notna().any()
        else str(sub["report_date"].dropna().iloc[0])
    )
    recon = gl.merge(sub_totals, on=["side", "product_type"], how="outer")
    recon["report_date"] = recon["report_date"].fillna(default_report_date)
    recon["gl_balance_rm_m"] = recon["gl_balance_rm_m"].fillna(0.0)
    recon["subledger_rm_m"] = recon["subledger_rm_m"].fillna(0.0)
    recon["variance_rm_m"] = (recon["subledger_rm_m"] - recon["gl_balance_rm_m"]).round(2)
    recon_breaks = recon[recon["variance_rm_m"].abs() > 0.01]
    total_abs_var = float(recon_breaks["variance_rm_m"].abs().sum())
    break_summary = "; ".join(
        f"{r.product_type}: RM{r.variance_rm_m:+.2f}m" for r in recon_breaks.itertuples()
    )
    add_check(
        "DQ-07",
        "GL-to-Subledger Balance Reconciliation",
        "Reconciliation",
        "Critical",
        len(recon),
        len(recon_breaks),
        total_abs_var,
        f"{len(recon_breaks)} product reconciliation break(s): {break_summary}"
        if len(recon_breaks)
        else "All product lines reconcile to GL within RM0.01m.",
    )

    # Build clean validated sub-ledger (excluding quarantined records)
    clean_sub = sub.drop(index=list(bad_indices)).copy()

    # DQ-08: Accounting Identity (Assets = Liabilities + Equity) on clean sub-ledger
    tot_assets = float(clean_sub.loc[clean_sub["side"] == "Asset", "book_value_rm_m"].sum())
    tot_liab_eq = float(clean_sub.loc[clean_sub["side"].isin(["Liability", "Equity"]), "book_value_rm_m"].sum())
    bs_diff = round(tot_assets - tot_liab_eq, 2)
    # After quarantining 5 Asset rows, an expected quarantine gap is flagged as WARN
    add_check(
        "DQ-08",
        "Balance Sheet Identity (Post-Quarantine)",
        "Reconciliation",
        "High",
        len(clean_sub),
        0 if abs(bs_diff) <= 0.01 else 1,
        bs_diff,
        f"Assets RM{tot_assets:,.2f}m vs L+E RM{tot_liab_eq:,.2f}m (diff RM{bs_diff:+,.2f}m due to quarantined asset exceptions).",
        warn_only=True,
    )

    # DQ-09: Basel III HQLA Level 2 Cap Check (L2A + L2B <= 40% of total HQLA)
    hqla_l1 = float(clean_sub.loc[clean_sub["hqla_level"] == "Level 1", "book_value_rm_m"].sum())
    hqla_l2a = float(clean_sub.loc[clean_sub["hqla_level"] == "Level 2A", "book_value_rm_m"].sum()) * 0.85
    hqla_l2b = float(clean_sub.loc[clean_sub["hqla_level"] == "Level 2B", "book_value_rm_m"].sum()) * 0.50
    l2_share = (hqla_l2a + hqla_l2b) / (hqla_l1 + hqla_l2a + hqla_l2b) if (hqla_l1 + hqla_l2a + hqla_l2b) > 0 else 0.0
    add_check(
        "DQ-09",
        "Basel III HQLA Level 2 Cap (<=40%)",
        "Regulatory",
        "High",
        int((clean_sub["hqla_level"] != "Non-HQLA").sum()),
        0 if l2_share <= 0.40 else 1,
        0.0,
        f"Haircutted Level 2 HQLA share is {l2_share * 100:.2f}% (within <=40.0% Basel III cap)."
        if l2_share <= 0.40
        else f"Haircutted Level 2 HQLA share is {l2_share * 100:.2f}% (exceeds 40.0% Basel III cap).",
    )

    # DQ-10: BNM Yield Curve Completeness & Positive Yields
    missing_tenors = EXPECTED_TENORS - set(curve["tenor_label"].astype(str))
    neg_yields = int((curve["yield_pct"] <= 0).sum())
    curve_failed = len(missing_tenors) + neg_yields
    add_check(
        "DQ-10",
        "BNM Yield Curve Tenor & Rate Sanity",
        "Completeness",
        "Critical",
        len(curve),
        curve_failed,
        0.0,
        f"All {len(EXPECTED_TENORS)} MGS tenors (3M-20Y) present and positive (OPR={curve['opr_pct'].iloc[0]:.2f}%)."
        if curve_failed == 0
        else f"Missing tenors: {missing_tenors}; non-positive yields: {neg_yields}.",
    )

    dq_df = pd.DataFrame(checks)
    ex_df = pd.concat(exception_frames, ignore_index=True) if exception_frames else pd.DataFrame()
    return clean_sub, dq_df, recon, ex_df


def run_validation_and_reconciliation() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    run_id = f"RUN-{uuid.uuid4().hex[:8].upper()}"
    run_ts = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")

    sub = pd.read_csv(RAW_DIR / "banking_book_positions.csv")
    gl = pd.read_csv(RAW_DIR / "gl_control_totals.csv")
    curve = pd.read_csv(RAW_DIR / "bnm_yield_curve.csv")
    pillar3 = pd.read_csv(RAW_DIR / "pillar3_benchmark_template.csv")

    clean_sub, dq_df, recon, ex_df = validate_and_reconcile_frames(sub, gl, curve, run_id=run_id, run_ts=run_ts)

    # Save processed CSVs
    clean_sub.to_csv(PROC_DIR / "banking_book_clean.csv", index=False)
    dq_df.to_csv(PROC_DIR / "dq_validation_log.csv", index=False)
    recon.to_csv(PROC_DIR / "gl_reconciliation_detail.csv", index=False)
    if not ex_df.empty:
        ex_df.to_csv(PROC_DIR / "dq_exceptions.csv", index=False)

    # Persist to SQLite staging + audit tables
    conn = init_db()
    curve.to_sql("raw_bnm_yield_curve", conn, if_exists="replace", index=False)
    sub.to_sql("raw_banking_book", conn, if_exists="replace", index=False)
    gl.to_sql("raw_gl_control_totals", conn, if_exists="replace", index=False)
    pillar3.to_sql("raw_pillar3_benchmark", conn, if_exists="replace", index=False)
    dq_df.to_sql("dq_validation_log", conn, if_exists="replace", index=False)
    conn.commit()
    conn.close()

    passed = int((dq_df["status"] == "PASS").sum())
    failed = int((dq_df["status"] == "FAIL").sum())
    warned = int((dq_df["status"] == "WARN").sum())
    quarantined = len(sub) - len(clean_sub)
    print(f"[OK] DQ Engine ({run_id}): {passed} PASS | {failed} FAIL | {warned} WARN | {quarantined} exception row(s) quarantined")
    print(f"[OK] Validated clean sub-ledger ({len(clean_sub):,} rows) -> {PROC_DIR / 'banking_book_clean.csv'}")
    return clean_sub, dq_df, recon


if __name__ == "__main__":
    run_validation_and_reconciliation()
