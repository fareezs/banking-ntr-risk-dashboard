"""
test_risk_and_controls.py
Automated unit tests verifying Basel III Liquidity (LCR & NSFR), BCBS d368 IRRBB
(Delta EVE 15% Tier 1 Outlier Test & 12M Delta NII), and Data Governance / GL
Reconciliation controls.
"""

from __future__ import annotations

import importlib.util
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT / "src"


def _load_src_module(filename: str):
    path = SRC_DIR / filename
    spec = importlib.util.spec_from_file_location(path.stem, path)
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(mod)
    return mod


m_prep = _load_src_module("02_prepare_datasets.py")
m_dq = _load_src_module("03_validate_reconcile.py")
m_risk = _load_src_module("04_risk_engine.py")


def _make_position(**overrides) -> dict:
    """Helper constructing a single valid banking-book row with sensible defaults."""
    base = {
        "account_id": "ACC-TEST-1",
        "report_date": "2026-09-30",
        "side": "Asset",
        "product_type": "Cash & BNM Reserves",
        "customer_segment": "Central Bank",
        "currency": "MYR",
        "book_value_rm_m": 100.0,
        "coupon_rate_pct": 3.0,
        "rate_type": "Floating",
        "repricing_date": "2026-10-15",
        "maturity_date": "2026-10-15",
        "pass_through_beta": 1.0,
        "hqla_level": "Level 1",
        "lcr_cashflow_type": "Not_Applicable",
        "lcr_factor": 1.0,
        "asf_factor": 0.0,
        "rsf_factor": 0.0,
    }
    base.update(overrides)
    return base


def _flat_curve(yield_pct: float = 3.5) -> pd.DataFrame:
    tenors = [
        ("3M", 0.25),
        ("6M", 0.5),
        ("1Y", 1.0),
        ("2Y", 2.0),
        ("3Y", 3.0),
        ("5Y", 5.0),
        ("7Y", 7.0),
        ("10Y", 10.0),
        ("15Y", 15.0),
        ("20Y", 20.0),
    ]
    return pd.DataFrame(
        [
            {
                "curve_date": "2026-09-30",
                "tenor_label": lbl,
                "tenor_years": yr,
                "yield_pct": yield_pct,
                "opr_pct": 2.75,
                "data_source": "Test_Curve",
            }
            for lbl, yr in tenors
        ]
    )


def _get_lcr_row(liq_df: pd.DataFrame, component: str, scenario: str = "Base Case") -> pd.Series:
    return liq_df.loc[
        (liq_df["scenario_name"] == scenario)
        & (liq_df["metric_group"] == "LCR")
        & (liq_df["component_name"] == component)
    ].iloc[0]


# ---------------------------------------------------------------------------
# 1. BASEL III LCR — HQLA HAIRCUTS & 40% / 15% CAPS
# ---------------------------------------------------------------------------


def test_hqla_level2a_and_level2b_haircuts():
    """Level 2A takes a 15% haircut (85% weight); Level 2B takes a 50% haircut (50% weight)."""
    df = pd.DataFrame(
        [
            _make_position(account_id="A1", book_value_rm_m=100.0, hqla_level="Level 1"),
            _make_position(
                account_id="A2",
                product_type="AAA Corporate Sukuk",
                book_value_rm_m=20.0,
                hqla_level="Level 2A",
            ),
            _make_position(
                account_id="A3",
                product_type="AAA Corporate Sukuk",
                book_value_rm_m=10.0,
                hqla_level="Level 2B",
            ),
            _make_position(
                account_id="L1",
                side="Liability",
                product_type="Wholesale Unsecured Funding",
                book_value_rm_m=130.0,
                hqla_level="Non-HQLA",
                lcr_cashflow_type="Outflow",
                lcr_factor=1.0,
                asf_factor=0.5,
                rsf_factor=0.0,
            ),
        ]
    )
    liq = m_risk.compute_liquidity_marts(df)
    l2_row = _get_lcr_row(liq, "HQLA Level 2 (Post-Haircut/Cap)")
    tot_row = _get_lcr_row(liq, "Total Stock of HQLA")

    # 20 * 0.85 + 10 * 0.50 = 17.0 + 5.0 = 22.0 (neither 40% nor 15% cap binds)
    assert l2_row["weighted_rm_m"] == pytest.approx(22.0, abs=0.01)
    assert tot_row["weighted_rm_m"] == pytest.approx(122.0, abs=0.01)


def test_hqla_40_percent_level2_cap():
    """Total Level 2 HQLA cannot exceed 40% of total post-cap HQLA (i.e., L2 <= 2/3 * L1)."""
    df = pd.DataFrame(
        [
            _make_position(account_id="A1", book_value_rm_m=100.0, hqla_level="Level 1"),
            _make_position(
                account_id="A2",
                product_type="AAA Corporate Sukuk",
                book_value_rm_m=200.0,  # 170 weighted, far above 66.67 cap
                hqla_level="Level 2A",
            ),
            _make_position(
                account_id="L1",
                side="Liability",
                product_type="Wholesale Unsecured Funding",
                book_value_rm_m=300.0,
                hqla_level="Non-HQLA",
                lcr_cashflow_type="Outflow",
                lcr_factor=0.5,
                asf_factor=0.5,
            ),
        ]
    )
    liq = m_risk.compute_liquidity_marts(df)
    l2_capped = _get_lcr_row(liq, "HQLA Level 2 (Post-Haircut/Cap)")["weighted_rm_m"]
    total_hqla = _get_lcr_row(liq, "Total Stock of HQLA")["weighted_rm_m"]

    assert l2_capped == pytest.approx(66.67, abs=0.01)
    assert total_hqla == pytest.approx(166.67, abs=0.01)
    assert (l2_capped / total_hqla) == pytest.approx(0.40, abs=1e-3)


def test_hqla_15_percent_level2b_cap_standalone():
    """Level 2B HQLA cannot exceed 15% of total post-cap HQLA (i.e., L2B <= (15/85) * L1 when L2A=0)."""
    df = pd.DataFrame(
        [
            _make_position(account_id="A1", book_value_rm_m=100.0, hqla_level="Level 1"),
            _make_position(
                account_id="A2",
                product_type="AAA Corporate Sukuk",
                book_value_rm_m=100.0,  # 50 weighted after 50% haircut -> capped to 17.65
                hqla_level="Level 2B",
            ),
            _make_position(
                account_id="L1",
                side="Liability",
                product_type="Wholesale Unsecured Funding",
                book_value_rm_m=200.0,
                hqla_level="Non-HQLA",
                lcr_cashflow_type="Outflow",
                lcr_factor=0.5,
                asf_factor=0.5,
            ),
        ]
    )
    liq = m_risk.compute_liquidity_marts(df)
    l2_capped = _get_lcr_row(liq, "HQLA Level 2 (Post-Haircut/Cap)")["weighted_rm_m"]
    total_hqla = _get_lcr_row(liq, "Total Stock of HQLA")["weighted_rm_m"]

    expected_l2b = (15.0 / 85.0) * 100.0
    assert l2_capped == pytest.approx(expected_l2b, abs=0.01)
    assert total_hqla == pytest.approx(100.0 + expected_l2b, abs=0.01)
    assert (l2_capped / total_hqla) == pytest.approx(0.15, abs=1e-3)


def test_hqla_15_percent_and_40_percent_caps_combined():
    """When both L2A and L2B are large, L2B <= 15% of post-cap HQLA and L2A+L2B <= 40%."""
    df = pd.DataFrame(
        [
            _make_position(account_id="A1", book_value_rm_m=100.0, hqla_level="Level 1"),
            _make_position(account_id="A2", book_value_rm_m=60.0, hqla_level="Level 2A"),  # 51 weighted
            _make_position(account_id="A3", book_value_rm_m=80.0, hqla_level="Level 2B"),  # 40 weighted
            _make_position(
                account_id="L1",
                side="Liability",
                product_type="Wholesale Unsecured Funding",
                book_value_rm_m=240.0,
                hqla_level="Non-HQLA",
                lcr_cashflow_type="Outflow",
                lcr_factor=0.5,
                asf_factor=0.5,
            ),
        ]
    )
    liq = m_risk.compute_liquidity_marts(df)
    l2_capped = _get_lcr_row(liq, "HQLA Level 2 (Post-Haircut/Cap)")["weighted_rm_m"]
    total_hqla = _get_lcr_row(liq, "Total Stock of HQLA")["weighted_rm_m"]

    assert l2_capped == pytest.approx(66.67, abs=0.01)
    assert total_hqla == pytest.approx(166.67, abs=0.01)


# ---------------------------------------------------------------------------
# 2. BASEL III LCR — 75% INFLOW CAP & ALERT THRESHOLDS, PLUS NSFR
# ---------------------------------------------------------------------------


def test_lcr_75_percent_inflow_cap():
    """Basel III caps 30-day LCR cash inflows at 75% of total weighted cash outflows."""
    df = pd.DataFrame(
        [
            _make_position(account_id="A1", book_value_rm_m=50.0, hqla_level="Level 1"),
            _make_position(
                account_id="A2",
                product_type="Interbank Placements (<30D)",
                book_value_rm_m=95.0,  # 95 weighted inflow vs 100 outflow -> must cap at 75
                hqla_level="Non-HQLA",
                lcr_cashflow_type="Inflow",
                lcr_factor=1.0,
                rsf_factor=0.15,
            ),
            _make_position(
                account_id="L1",
                side="Liability",
                product_type="Wholesale Unsecured Funding",
                book_value_rm_m=100.0,
                hqla_level="Non-HQLA",
                lcr_cashflow_type="Outflow",
                lcr_factor=1.0,
                asf_factor=0.5,
            ),
        ]
    )
    liq = m_risk.compute_liquidity_marts(df)
    capped_in = _get_lcr_row(liq, "Capped Cash Inflows (30D, <=75%)")["weighted_rm_m"]
    net_out = _get_lcr_row(liq, "Total Net Cash Outflows")["weighted_rm_m"]
    headline = _get_lcr_row(liq, "Headline LCR")

    assert capped_in == pytest.approx(75.0, abs=0.01)
    assert net_out == pytest.approx(25.0, abs=0.01)
    assert headline["ratio_pct"] == pytest.approx(200.0, abs=0.01)
    assert headline["alert_status"] == "Green"


def test_liquidity_alert_thresholds():
    assert m_risk.liquidity_alert(99.99, floor=100.0, trigger=115.0) == "Red"
    assert m_risk.liquidity_alert(100.0, floor=100.0, trigger=115.0) == "Amber"
    assert m_risk.liquidity_alert(114.99, floor=100.0, trigger=115.0) == "Amber"
    assert m_risk.liquidity_alert(115.0, floor=100.0, trigger=115.0) == "Green"


def test_nsfr_ratio_and_alert():
    """Verify ASF / RSF ratio and Green/Amber/Red thresholds."""
    df = pd.DataFrame(
        [
            _make_position(
                account_id="A1",
                product_type="Corporate Term Loans",
                book_value_rm_m=200.0,
                hqla_level="Non-HQLA",
                rsf_factor=0.85,  # RSF = 170
            ),
            _make_position(
                account_id="L1",
                side="Liability",
                product_type="Retail CASA Deposits",
                book_value_rm_m=150.0,
                hqla_level="Non-HQLA",
                asf_factor=0.92,  # ASF = 138
            ),
            _make_position(
                account_id="E1",
                side="Equity",
                product_type="CET1 & Tier 1 Capital",
                book_value_rm_m=50.0,
                rate_type="Non-Interest",
                hqla_level="Non-HQLA",
                asf_factor=1.0,  # ASF = 50 -> Total ASF = 188
            ),
        ]
    )
    liq = m_risk.compute_liquidity_marts(df)
    nsfr_row = liq.loc[liq["component_name"] == "Headline NSFR"].iloc[0]

    # 188 / 170 = 110.59% -> Green (>= 110% internal trigger)
    assert nsfr_row["ratio_pct"] == pytest.approx(110.59, abs=0.01)
    assert nsfr_row["alert_status"] == "Green"


# ---------------------------------------------------------------------------
# 3. BCBS d368 IRRBB — 15% TIER 1 EVE OUTLIER FLAG & 12M DELTA NII
# ---------------------------------------------------------------------------


def test_irrbb_15_percent_tier1_eve_outlier_flag():
    """
    A heavily duration-mismatched book (long-dated fixed assets funded by overnight liabilities
    with thin Tier 1 Capital) must breach the BCBS d368 -15% Tier 1 Capital EVE outlier threshold.
    """
    curve = _flat_curve(yield_pct=3.5)
    df = pd.DataFrame(
        [
            # Long-dated asset in >5Y bucket (midpoint 7.5y)
            _make_position(
                account_id="A1",
                product_type="MGS & MGII Securities",
                book_value_rm_m=1000.0,
                rate_type="Fixed",
                repricing_date="2034-09-30",
                maturity_date="2034-09-30",
            ),
            # Short-dated liability in 0-1M bucket (midpoint 1/24y)
            _make_position(
                account_id="L1",
                side="Liability",
                product_type="Wholesale Unsecured Funding",
                book_value_rm_m=950.0,
                rate_type="Fixed",
                repricing_date="2026-10-15",
                maturity_date="2026-10-15",
            ),
            # Thin Tier 1 Capital = RM 50m -> +200bps PV drop on 1000m @ 7.5y is ~RM 107m (> 200% of T1!)
            _make_position(
                account_id="E1",
                side="Equity",
                product_type="CET1 & Tier 1 Capital",
                book_value_rm_m=50.0,
                coupon_rate_pct=0.0,
                rate_type="Non-Interest",
                repricing_date="2036-09-30",
                maturity_date="2036-09-30",
                pass_through_beta=0.0,
            ),
        ]
    )

    _, scen_df = m_risk.compute_irrbb_marts(df, curve)
    s1 = scen_df.loc[scen_df["scenario_id"] == "S1"].iloc[0]

    assert s1["delta_eve_pct_tier1"] <= -15.0
    assert s1["alert_status"] == "Red"


def test_irrbb_delta_nii_reflects_repricing_and_betas():
    """Verify exact 12-month Delta NII calculation with product pass-through betas."""
    curve = _flat_curve(yield_pct=3.0)
    # Reprice exactly 182.5 days ahead (~182 days -> remaining_year_frac = (365 - 182)/365)
    df = pd.DataFrame(
        [
            _make_position(
                account_id="A1",
                product_type="Corporate Term Loans",
                book_value_rm_m=1000.0,
                rate_type="Floating",
                repricing_date="2027-03-31",  # 182 days from 2026-09-30
                maturity_date="2030-09-30",
                pass_through_beta=1.0,
            ),
            _make_position(
                account_id="L1",
                side="Liability",
                product_type="Retail CASA Deposits",
                book_value_rm_m=1000.0,
                rate_type="Non-Maturing",
                repricing_date="2027-03-31",  # 182 days from 2026-09-30
                maturity_date="2028-09-30",
                pass_through_beta=0.40,
            ),
            _make_position(
                account_id="E1",
                side="Equity",
                product_type="CET1 & Tier 1 Capital",
                book_value_rm_m=100.0,
                coupon_rate_pct=0.0,
                rate_type="Non-Interest",
                repricing_date="2036-09-30",
                maturity_date="2036-09-30",
                pass_through_beta=0.0,
            ),
        ]
    )

    _, scen_df = m_risk.compute_irrbb_marts(df, curve)
    s1 = scen_df.loc[scen_df["scenario_id"] == "S1"].iloc[0]

    rem_frac = (365.0 - 182.0) / 365.0
    # (+1000 * 1.0 - 1000 * 0.40) * 0.02 * rem_frac = 600 * 0.02 * (183/365) = +6.0164
    expected_nii = (1000.0 * 1.0 - 1000.0 * 0.40) * 0.02 * rem_frac
    assert s1["delta_nii_12m_rm_m"] == pytest.approx(expected_nii, abs=0.01)


# ---------------------------------------------------------------------------
# 4. DATA GOVERNANCE — DQ QUARANTINE, GL RECONCILIATION & PILLAR 3 GUARD
# ---------------------------------------------------------------------------


def test_dq_quarantine_and_gl_reconciliation_break_detection():
    """Verify DQ quarantine catches bad accounts and GL recon flags variance with clean report_date."""
    curve = _flat_curve(yield_pct=3.5)
    sub = pd.DataFrame(
        [
            # Valid asset & liability
            _make_position(account_id="ACC-1", book_value_rm_m=500.0),
            _make_position(
                account_id="ACC-2",
                side="Liability",
                product_type="Wholesale Unsecured Funding",
                book_value_rm_m=500.0,
                hqla_level="Non-HQLA",
                lcr_cashflow_type="Outflow",
                lcr_factor=0.55,
            ),
            # DQ-01: Missing repricing date
            _make_position(
                account_id="ACC-BAD-NULL",
                product_type="Residential Mortgages",
                book_value_rm_m=100.0,
                repricing_date=None,
                hqla_level="Non-HQLA",
            ),
            # DQ-03: Negative balance
            _make_position(
                account_id="ACC-BAD-NEG",
                product_type="SME Fixed-Rate Financing",
                book_value_rm_m=-25.0,
                hqla_level="Non-HQLA",
            ),
            # DQ-04: Unmapped product code
            _make_position(
                account_id="ACC-BAD-PROD",
                product_type="UNKNOWN_LEGACY_LOAN",
                book_value_rm_m=75.0,
                hqla_level="Non-HQLA",
            ),
            # DQ-05: Maturity precedes repricing date
            _make_position(
                account_id="ACC-BAD-DATE",
                product_type="AAA Corporate Sukuk",
                book_value_rm_m=50.0,
                repricing_date="2028-01-01",
                maturity_date="2026-06-30",
                hqla_level="Level 2A",
            ),
        ]
    )

    gl = pd.DataFrame(
        [
            {"report_date": "2026-09-30", "side": "Asset", "product_type": "Cash & BNM Reserves", "gl_balance_rm_m": 500.0},
            {"report_date": "2026-09-30", "side": "Asset", "product_type": "Residential Mortgages", "gl_balance_rm_m": 100.0},
            {"report_date": "2026-09-30", "side": "Asset", "product_type": "SME Fixed-Rate Financing", "gl_balance_rm_m": 100.0},
            {"report_date": "2026-09-30", "side": "Asset", "product_type": "AAA Corporate Sukuk", "gl_balance_rm_m": 50.0},
            # Deliberate RM 12.50m GL control variance on Wholesale Unsecured Funding
            {"report_date": "2026-09-30", "side": "Liability", "product_type": "Wholesale Unsecured Funding", "gl_balance_rm_m": 512.50},
        ]
    )

    clean_sub, dq_df, recon, ex_df = m_dq.validate_and_reconcile_frames(sub, gl, curve)
    status_by_id = dict(zip(dq_df["check_id"], dq_df["status"]))

    assert status_by_id["DQ-01"] == "FAIL"
    assert status_by_id["DQ-03"] == "FAIL"
    assert status_by_id["DQ-04"] == "FAIL"
    assert status_by_id["DQ-05"] == "FAIL"
    assert status_by_id["DQ-07"] == "FAIL"
    assert status_by_id["DQ-02"] == "PASS"
    assert status_by_id["DQ-10"] == "PASS"

    # Exactly 4 invalid rows quarantined; 2 valid rows remain
    assert len(clean_sub) == 2
    assert set(clean_sub["account_id"]) == {"ACC-1", "ACC-2"}
    assert len(ex_df) == 4

    # Verify GL reconciliation caught the exact RM -12.50m variance & preserved valid ISO report_date
    ws_row = recon.loc[recon["product_type"] == "Wholesale Unsecured Funding"].iloc[0]
    assert ws_row["variance_rm_m"] == pytest.approx(-12.50, abs=0.01)

    unmapped_row = recon.loc[recon["product_type"] == "UNKNOWN_LEGACY_LOAN"].iloc[0]
    assert unmapped_row["report_date"] == "2026-09-30"
    assert unmapped_row["variance_rm_m"] == pytest.approx(75.0, abs=0.01)


def test_pillar3_verified_data_not_overwritten(tmp_path: Path):
    """Running the pipeline must never overwrite verified Pillar 3 bank disclosures."""
    p3_file = tmp_path / "pillar3_benchmark_template.csv"
    verified_df = pd.DataFrame(
        [
            {
                "bank_name": "Maybank Group",
                "report_quarter": "Q2 2026",
                "lcr_pct": 141.5,
                "nsfr_pct": 118.2,
                "hqla_rm_bn": 200.0,
                "net_outflows_rm_bn": 141.3,
                "data_status": "Verified_Pillar3",
            }
        ]
    )
    verified_df.to_csv(p3_file, index=False)

    result = m_prep.generate_pillar3_benchmark_template(out_path=p3_file)
    assert len(result) == 1
    assert result.iloc[0]["data_status"] == "Verified_Pillar3"
    assert result.iloc[0]["lcr_pct"] == pytest.approx(141.5, abs=0.01)


def test_real_pillar3_csv_has_verified_data_only():
    """Ensure the repository's Pillar 3 benchmark CSV contains only verified public disclosures."""
    p3 = pd.read_csv(ROOT / "data" / "raw" / "pillar3_benchmark_template.csv")
    assert len(p3) >= 10
    assert (p3["data_status"] == "Verified_Pillar3").all()
    assert (p3["lcr_pct"] >= 100.0).all()
    assert p3["source_filing"].notna().all()
    assert p3.loc[p3["bank_name"] == "Maybank Group", "report_quarter"].nunique() >= 8


# ---------------------------------------------------------------------------
# 5. ADDITIONAL DQ QUARANTINE & IRRBB EDGE-CASE COVERAGE
# ---------------------------------------------------------------------------


def test_dq02_duplicate_account_id_quarantined():
    """DQ-02 must fail and quarantine duplicate (account_id, report_date) rows."""
    curve = _flat_curve(yield_pct=3.5)
    sub = pd.DataFrame(
        [
            _make_position(account_id="ACC-DUP", book_value_rm_m=100.0),
            _make_position(account_id="ACC-DUP", book_value_rm_m=100.0),
            _make_position(account_id="ACC-OK", book_value_rm_m=200.0),
        ]
    )
    gl = pd.DataFrame(
        [{"report_date": "2026-09-30", "side": "Asset", "product_type": "Cash & BNM Reserves", "gl_balance_rm_m": 400.0}]
    )

    clean_sub, dq_df, _, ex_df = m_dq.validate_and_reconcile_frames(sub, gl, curve)
    dq02 = dq_df.loc[dq_df["check_id"] == "DQ-02"].iloc[0]

    assert dq02["status"] == "FAIL"
    assert dq02["records_failed"] == 2
    assert set(clean_sub["account_id"]) == {"ACC-OK"}
    assert len(ex_df) == 2
    assert ex_df["dq_error_reason"].str.contains("DQ-02").all()


def test_dq06_invalid_hqla_and_factor_bounds_quarantined():
    """DQ-06 must fail and quarantine rows with invalid HQLA tags or out-of-bounds [0, 1] factors."""
    curve = _flat_curve(yield_pct=3.5)
    sub = pd.DataFrame(
        [
            _make_position(account_id="ACC-VALID", book_value_rm_m=100.0),
            _make_position(account_id="ACC-BAD-HQLA", book_value_rm_m=50.0, hqla_level="Level 3"),
            _make_position(account_id="ACC-BAD-FACTOR", book_value_rm_m=50.0, lcr_factor=1.25),
        ]
    )
    gl = pd.DataFrame(
        [{"report_date": "2026-09-30", "side": "Asset", "product_type": "Cash & BNM Reserves", "gl_balance_rm_m": 200.0}]
    )

    clean_sub, dq_df, _, ex_df = m_dq.validate_and_reconcile_frames(sub, gl, curve)
    dq06 = dq_df.loc[dq_df["check_id"] == "DQ-06"].iloc[0]

    assert dq06["status"] == "FAIL"
    assert dq06["records_failed"] == 2
    assert set(clean_sub["account_id"]) == {"ACC-VALID"}
    assert len(ex_df) == 2
    assert ex_df["dq_error_reason"].str.contains("DQ-06").all()


def test_dq09_hqla_level2_cap_breach_message():
    """DQ-09 must FAIL with an accurate exceedance message when Level 2 HQLA exceeds 40%."""
    curve = _flat_curve(yield_pct=3.5)
    sub = pd.DataFrame(
        [
            _make_position(account_id="A1", book_value_rm_m=50.0, hqla_level="Level 1"),
            _make_position(
                account_id="A2",
                product_type="AAA Corporate Sukuk",
                book_value_rm_m=100.0,  # 85 weighted -> 85 / 135 = 62.96% > 40%
                hqla_level="Level 2A",
            ),
        ]
    )
    gl = pd.DataFrame(
        [
            {"report_date": "2026-09-30", "side": "Asset", "product_type": "Cash & BNM Reserves", "gl_balance_rm_m": 50.0},
            {"report_date": "2026-09-30", "side": "Asset", "product_type": "AAA Corporate Sukuk", "gl_balance_rm_m": 100.0},
        ]
    )

    _, dq_df, _, _ = m_dq.validate_and_reconcile_frames(sub, gl, curve)
    dq09 = dq_df.loc[dq_df["check_id"] == "DQ-09"].iloc[0]

    assert dq09["status"] == "FAIL"
    assert "exceeds 40.0% Basel III cap" in dq09["details"]


def test_dq10_yield_curve_missing_tenor_and_nonpositive_yield():
    """DQ-10 must FAIL when required MGS tenors are missing or yields are non-positive."""
    bad_curve = _flat_curve(yield_pct=3.5)
    bad_curve = bad_curve[bad_curve["tenor_label"] != "20Y"].copy()
    bad_curve.loc[bad_curve["tenor_label"] == "3M", "yield_pct"] = -0.25

    sub = pd.DataFrame([_make_position(account_id="A1", book_value_rm_m=100.0)])
    gl = pd.DataFrame(
        [{"report_date": "2026-09-30", "side": "Asset", "product_type": "Cash & BNM Reserves", "gl_balance_rm_m": 100.0}]
    )

    _, dq_df, _, _ = m_dq.validate_and_reconcile_frames(sub, gl, bad_curve)
    dq10 = dq_df.loc[dq_df["check_id"] == "DQ-10"].iloc[0]

    assert dq10["status"] == "FAIL"
    assert dq10["records_failed"] == 2
    assert "20Y" in dq10["details"]


def test_irrbb_assign_bucket_boundaries():
    """Verify exact upper-bound transitions across all 8 IRRBB repricing buckets."""
    expected = [
        (1, (1, "0-1M")),
        (30, (1, "0-1M")),
        (31, (2, "1-3M")),
        (90, (2, "1-3M")),
        (180, (3, "3-6M")),
        (365, (4, "6-12M")),
        (730, (5, "1-2Y")),
        (1095, (6, "2-3Y")),
        (1825, (7, "3-5Y")),
        (1826, (8, ">5Y")),
    ]
    for days, (exp_idx, exp_label) in expected:
        idx, label, _ = m_risk.assign_bucket(days)
        assert (idx, label) == (exp_idx, exp_label)


def test_irrbb_shock_bps_at_tenor_all_bcbs_shapes():
    """Verify BCBS d368 exponential decay (tau = 4y) across parallel, rotational, and short shocks."""
    assert m_risk.shock_bps_at_tenor(4.0, 200.0, 200.0, "parallel") == pytest.approx(200.0)
    # At t = 0, short_up applies full short shock and steepener starts at short_bps
    assert m_risk.shock_bps_at_tenor(0.0, 250.0, 0.0, "short_up") == pytest.approx(250.0)
    assert m_risk.shock_bps_at_tenor(0.0, -150.0, 150.0, "steepener") == pytest.approx(-150.0)
    # Steepener monotonically increases with tenor; Flattener monotonically decreases
    assert m_risk.shock_bps_at_tenor(10.0, -150.0, 150.0, "steepener") > m_risk.shock_bps_at_tenor(
        0.5, -150.0, 150.0, "steepener"
    )
    assert m_risk.shock_bps_at_tenor(10.0, 150.0, -150.0, "flattener") < m_risk.shock_bps_at_tenor(
        0.5, 150.0, -150.0, "flattener"
    )
    # Short Rate Down decays smoothly toward 0 bps at long tenors
    assert m_risk.shock_bps_at_tenor(20.0, -250.0, 0.0, "short_down") > -5.0


def test_irrbb_parallel_down_floors_shocked_yields_at_zero():
    """Under a low-rate curve (<2%), Parallel Down (-200 bps) floors discount rates at 0.0%."""
    low_curve = _flat_curve(yield_pct=1.0)
    df = pd.DataFrame(
        [
            _make_position(
                account_id="A1",
                product_type="MGS & MGII Securities",
                book_value_rm_m=500.0,
                rate_type="Fixed",
                repricing_date="2034-09-30",
                maturity_date="2034-09-30",
            ),
            _make_position(
                account_id="E1",
                side="Equity",
                product_type="CET1 & Tier 1 Capital",
                book_value_rm_m=100.0,
                coupon_rate_pct=0.0,
                rate_type="Non-Interest",
                repricing_date="2036-09-30",
                maturity_date="2036-09-30",
                pass_through_beta=0.0,
            ),
        ]
    )
    _, scen_df = m_risk.compute_irrbb_marts(df, low_curve)
    s2 = scen_df.loc[scen_df["scenario_id"] == "S2"].iloc[0]

    # Floored at 0.0%, PV of RM500m equals exactly RM500.0m (would exceed 500m if negative yields allowed)
    assert s2["shocked_eve_rm_m"] == pytest.approx(500.0, abs=0.01)

