"""
02_prepare_datasets.py
Generates a realistic, reproducible (seed=42) Malaysian banking-book sub-ledger
calibrated to Tier-1 banking ratios (~RM500bn illustrative balance sheet, LCR ~138%,
NSFR ~118%, Tier 1 Capital ~RM52bn), alongside GL control totals with intentionally
injected data-quality anomalies to prove automated validation & reconciliation.
"""

from __future__ import annotations

from datetime import date, timedelta
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
RAW_DIR.mkdir(parents=True, exist_ok=True)

REPORT_DATE = date(2026, 9, 30)  # Q3 2026 reporting cut-off

# Product master calibrated to BNM / Basel III LCR, NSFR & IRRBB conventions
PRODUCT_SPECS = [
    # --- ASSETS (Target Total Assets = RM 500,000m = RM 500bn, Malaysian Tier-1 Loan-Heavy Mix) ---
    {
        "side": "Asset",
        "product_type": "Cash & BNM Reserves",
        "segment": "Central Bank",
        "count": 80,
        "total_rm_m": 20_000.0,
        "rate_range": (0.0, 2.75),
        "rate_type": "Floating",
        "reprice_days": (1, 14),
        "maturity_days": (1, 14),
        "beta": 1.00,
        "hqla_level": "Level 1",
        "lcr_cf_type": "Not_Applicable",
        "lcr_factor": 1.00,
        "asf_factor": 0.00,
        "rsf_factor": 0.00,
    },
    {
        "side": "Asset",
        "product_type": "MGS & MGII Securities",
        "segment": "Sovereign",
        "count": 260,
        "total_rm_m": 62_000.0,
        "rate_range": (3.20, 4.10),
        "rate_type": "Fixed",
        "reprice_days": (180, 3650),
        "maturity_days": (180, 3650),
        "beta": 1.00,
        "hqla_level": "Level 1",
        "lcr_cf_type": "Not_Applicable",
        "lcr_factor": 1.00,
        "asf_factor": 0.00,
        "rsf_factor": 0.05,
    },
    {
        "side": "Asset",
        "product_type": "AAA Corporate Sukuk",
        "segment": "Corporate",
        "count": 180,
        "total_rm_m": 18_000.0,
        "rate_range": (3.85, 4.65),
        "rate_type": "Fixed",
        "reprice_days": (365, 2555),
        "maturity_days": (365, 2555),
        "beta": 1.00,
        "hqla_level": "Level 2A",
        "lcr_cf_type": "Not_Applicable",
        "lcr_factor": 0.85,  # 15% Basel III Level 2A haircut
        "asf_factor": 0.00,
        "rsf_factor": 0.15,
    },
    {
        "side": "Asset",
        "product_type": "Interbank Placements (<30D)",
        "segment": "Financial Institution",
        "count": 120,
        "total_rm_m": 10_000.0,
        "rate_range": (2.75, 3.15),
        "rate_type": "Floating",
        "reprice_days": (7, 30),
        "maturity_days": (7, 30),
        "beta": 1.00,
        "hqla_level": "Non-HQLA",
        "lcr_cf_type": "Inflow",
        "lcr_factor": 1.00,
        "asf_factor": 0.00,
        "rsf_factor": 0.15,
    },
    {
        "side": "Asset",
        "product_type": "Residential Mortgages",
        "segment": "Retail",
        "count": 900,
        "total_rm_m": 182_000.0,
        "rate_range": (3.85, 4.55),
        "rate_type": "Floating",
        "reprice_days": (30, 180),
        "maturity_days": (1825, 9125),
        "beta": 0.95,
        "hqla_level": "Non-HQLA",
        "lcr_cf_type": "Inflow",
        "lcr_factor": 0.02,  # 30-day contractual principal inflow approx
        "asf_factor": 0.00,
        "rsf_factor": 0.65,
    },
    {
        "side": "Asset",
        "product_type": "Corporate Term Loans",
        "segment": "Corporate",
        "count": 620,
        "total_rm_m": 140_000.0,
        "rate_range": (4.30, 5.70),
        "rate_type": "Floating",
        "reprice_days": (30, 365),
        "maturity_days": (365, 2555),
        "beta": 1.00,
        "hqla_level": "Non-HQLA",
        "lcr_cf_type": "Inflow",
        "lcr_factor": 0.04,
        "asf_factor": 0.00,
        "rsf_factor": 0.85,
    },
    {
        "side": "Asset",
        "product_type": "SME Fixed-Rate Financing",
        "segment": "SME",
        "count": 340,
        "total_rm_m": 68_000.0,
        "rate_range": (5.10, 6.70),
        "rate_type": "Fixed",
        "reprice_days": (365, 1825),
        "maturity_days": (365, 1825),
        "beta": 1.00,
        "hqla_level": "Non-HQLA",
        "lcr_cf_type": "Inflow",
        "lcr_factor": 0.03,
        "asf_factor": 0.00,
        "rsf_factor": 0.85,
    },
    # --- LIABILITIES & EQUITY (Target Total L + E = RM 500,000m) ---
    {
        "side": "Liability",
        "product_type": "Retail CASA Deposits",
        "segment": "Retail",
        "count": 500,
        "total_rm_m": 130_000.0,
        "rate_range": (0.25, 1.40),
        "rate_type": "Non-Maturing",
        "reprice_days": (30, 1095),  # Behavioural core vs non-core slotting
        "maturity_days": (365, 1825),
        "beta": 0.40,  # Sticky retail deposit pass-through
        "hqla_level": "Non-HQLA",
        "lcr_cf_type": "Outflow",
        "lcr_factor": 0.08,  # Blended stable (5%) & less-stable (10%) retail run-off
        "asf_factor": 0.92,
        "rsf_factor": 0.00,
    },
    {
        "side": "Liability",
        "product_type": "Retail Fixed Deposits",
        "segment": "Retail",
        "count": 420,
        "total_rm_m": 108_000.0,
        "rate_range": (2.65, 3.45),
        "rate_type": "Fixed",
        "reprice_days": (30, 365),
        "maturity_days": (30, 365),
        "beta": 0.85,
        "hqla_level": "Non-HQLA",
        "lcr_cf_type": "Outflow",
        "lcr_factor": 0.10,
        "asf_factor": 0.90,
        "rsf_factor": 0.00,
    },
    {
        "side": "Liability",
        "product_type": "Corporate Operational Deposits",
        "segment": "Corporate",
        "count": 260,
        "total_rm_m": 92_000.0,
        "rate_range": (1.10, 2.35),
        "rate_type": "Non-Maturing",
        "reprice_days": (15, 180),
        "maturity_days": (90, 730),
        "beta": 0.60,
        "hqla_level": "Non-HQLA",
        "lcr_cf_type": "Outflow",
        "lcr_factor": 0.25,
        "asf_factor": 0.50,
        "rsf_factor": 0.00,
    },
    {
        "side": "Liability",
        "product_type": "Wholesale Unsecured Funding",
        "segment": "Financial Institution",
        "count": 160,
        "total_rm_m": 82_000.0,
        "rate_range": (3.00, 3.70),
        "rate_type": "Fixed",
        "reprice_days": (14, 180),
        "maturity_days": (14, 180),
        "beta": 0.95,
        "hqla_level": "Non-HQLA",
        "lcr_cf_type": "Outflow",
        "lcr_factor": 0.55,
        "asf_factor": 0.00,  # Basel III NSFR: <6M financial institution funding receives 0% ASF
        "rsf_factor": 0.00,
    },
    {
        "side": "Liability",
        "product_type": "Senior Medium-Term Notes",
        "segment": "Wholesale",
        "count": 100,
        "total_rm_m": 36_000.0,
        "rate_range": (3.75, 4.50),
        "rate_type": "Fixed",
        "reprice_days": (730, 2555),
        "maturity_days": (730, 2555),
        "beta": 1.00,
        "hqla_level": "Non-HQLA",
        "lcr_cf_type": "Not_Applicable",
        "lcr_factor": 0.00,
        "asf_factor": 1.00,
        "rsf_factor": 0.00,
    },
    {
        "side": "Equity",
        "product_type": "CET1 & Tier 1 Capital",
        "segment": "Capital",
        "count": 10,
        "total_rm_m": 52_000.0,
        "rate_range": (0.0, 0.0),
        "rate_type": "Non-Interest",
        "reprice_days": (3650, 3650),
        "maturity_days": (3650, 3650),
        "beta": 0.00,
        "hqla_level": "Non-HQLA",
        "lcr_cf_type": "Not_Applicable",
        "lcr_factor": 0.00,
        "asf_factor": 1.00,
        "rsf_factor": 0.00,
    },
]


def generate_subledger() -> tuple[pd.DataFrame, pd.DataFrame]:
    rng = np.random.default_rng(42)
    records = []
    acct_seq = 100001

    for spec in PRODUCT_SPECS:
        n = spec["count"]
        weights = rng.lognormal(mean=0.0, sigma=0.45, size=n)
        balances = (weights / weights.sum()) * spec["total_rm_m"]
        # Ensure exact reconciliation to spec total
        balances = np.round(balances, 4)
        balances[-1] = round(spec["total_rm_m"] - balances[:-1].sum(), 4)

        rates = rng.uniform(spec["rate_range"][0], spec["rate_range"][1], size=n)
        rep_days = rng.integers(spec["reprice_days"][0], spec["reprice_days"][1] + 1, size=n)
        mat_days = rng.integers(spec["maturity_days"][0], spec["maturity_days"][1] + 1, size=n)
        mat_days = np.maximum(mat_days, rep_days)

        for i in range(n):
            records.append(
                {
                    "account_id": f"ACC-{acct_seq}",
                    "report_date": REPORT_DATE.isoformat(),
                    "side": spec["side"],
                    "product_type": spec["product_type"],
                    "customer_segment": spec["segment"],
                    "currency": "MYR",
                    "book_value_rm_m": float(balances[i]),
                    "coupon_rate_pct": round(float(rates[i]), 3),
                    "rate_type": spec["rate_type"],
                    "repricing_date": (REPORT_DATE + timedelta(days=int(rep_days[i]))).isoformat(),
                    "maturity_date": (REPORT_DATE + timedelta(days=int(mat_days[i]))).isoformat(),
                    "pass_through_beta": spec["beta"],
                    "hqla_level": spec["hqla_level"],
                    "lcr_cashflow_type": spec["lcr_cf_type"],
                    "lcr_factor": spec["lcr_factor"],
                    "asf_factor": spec["asf_factor"],
                    "rsf_factor": spec["rsf_factor"],
                }
            )
            acct_seq += 1

    df = pd.DataFrame(records)

    # Build exact GL control totals BEFORE injecting anomalies
    gl_df = (
        df.groupby(["report_date", "side", "product_type"], as_index=False)["book_value_rm_m"]
        .sum()
        .rename(columns={"book_value_rm_m": "gl_balance_rm_m"})
    )
    gl_df["gl_balance_rm_m"] = gl_df["gl_balance_rm_m"].round(2)

    # Inject 6 controlled, auditable data-quality anomalies so the Validation Engine catches them
    # 1-2: Two null repricing dates on floating mortgages
    mortgage_idxs = df.index[df["product_type"] == "Residential Mortgages"][:2]
    df.loc[mortgage_idxs, "repricing_date"] = None

    # 3: One negative balance error in SME Financing
    sme_idx = df.index[df["product_type"] == "SME Fixed-Rate Financing"][0]
    df.loc[sme_idx, "book_value_rm_m"] = -14.25

    # 4: One unmapped legacy product code
    corp_idx = df.index[df["product_type"] == "Corporate Term Loans"][0]
    df.loc[corp_idx, "product_type"] = "LEGACY_UNMAPPED_FACILITY"

    # 5: One maturity date earlier than repricing date
    bond_idx = df.index[df["product_type"] == "AAA Corporate Sukuk"][0]
    df.loc[bond_idx, "maturity_date"] = "2026-06-30"

    # 6: Deliberate RM12.50m GL control variance on Wholesale Unsecured Funding
    gl_df.loc[gl_df["product_type"] == "Wholesale Unsecured Funding", "gl_balance_rm_m"] += 12.50

    sub_path = RAW_DIR / "banking_book_positions.csv"
    gl_path = RAW_DIR / "gl_control_totals.csv"
    df.to_csv(sub_path, index=False)
    gl_df.to_csv(gl_path, index=False)
    print(f"[OK] Generated {len(df):,} banking-book records (6 controlled DQ anomalies) -> {sub_path}")
    print(f"[OK] Generated GL control totals ({len(gl_df)} product lines) -> {gl_path}")
    return df, gl_df


def generate_pillar3_benchmark_template(
    out_path: Path | None = None,
    force_overwrite: bool = False,
) -> pd.DataFrame:
    """
    Create a structured multi-quarter template for tracking real reported Malaysian bank
    Pillar 3 LCR & NSFR ratios (replace placeholder rows directly from Maybank / CIMB / PBB PDFs).
    Preserves existing files that already contain Verified_Pillar3 records unless force_overwrite=True.
    """
    out = out_path or (RAW_DIR / "pillar3_benchmark_template.csv")
    if out.exists() and not force_overwrite:
        existing = pd.read_csv(out)
        if "data_status" in existing.columns and (existing["data_status"] == "Verified_Pillar3").any():
            print(f"[INFO] Preserving verified Pillar 3 benchmark data ({len(existing)} rows) -> {out}")
            return existing

    rows = [
        ("Maybank Group", "Q4 2024", 136.5, 117.2, 185.0, 135.5, "Template_Illustrative"),
        ("Maybank Group", "Q1 2025", 138.2, 117.8, 190.4, 137.8, "Template_Illustrative"),
        ("Maybank Group", "Q2 2025", 140.1, 118.4, 194.2, 138.6, "Template_Illustrative"),
        ("Maybank Group", "Q3 2025", 137.9, 118.0, 192.1, 139.3, "Template_Illustrative"),
        ("Maybank Group", "Q4 2025", 141.4, 119.1, 198.5, 140.4, "Template_Illustrative"),
        ("Maybank Group", "Q1 2026", 139.6, 118.7, 197.0, 141.1, "Template_Illustrative"),
        ("Maybank Group", "Q2 2026", 142.0, 119.3, 201.4, 141.8, "Template_Illustrative"),
        ("Peer Bank A (MY)", "Q2 2026", 134.8, 115.6, 128.0, 95.0, "Template_Illustrative"),
        ("Peer Bank B (MY)", "Q2 2026", 131.5, 116.4, 102.5, 77.9, "Template_Illustrative"),
    ]
    p3 = pd.DataFrame(
        rows,
        columns=[
            "bank_name",
            "report_quarter",
            "lcr_pct",
            "nsfr_pct",
            "hqla_rm_bn",
            "net_outflows_rm_bn",
            "data_status",
        ],
    )
    p3.to_csv(out, index=False)
    print(f"[OK] Saved Pillar 3 quarterly benchmark template ({len(p3)} rows) -> {out}")
    return p3


if __name__ == "__main__":
    generate_subledger()
    generate_pillar3_benchmark_template()
