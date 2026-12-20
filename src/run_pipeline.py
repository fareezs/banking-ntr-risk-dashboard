"""
run_pipeline.py
One-command orchestrator executing the complete Non-Traded Risk Reporting pipeline:
  1. Fetch BNM OPR & MGS Yield Curve
  2. Prepare Calibrated Banking-Book Sub-Ledger, GL Controls & Pillar 3 Template
  3. Execute 10 Automated Data Quality & Reconciliation Checks
  4. Compute Basel III LCR, NSFR, IRRBB Repricing Gap & 6 BCBS Shock Scenarios
  5. Export Executive Management Committee Excel Reporting Pack
  6. Generate Executive PNG Charts & Interactive HTML ALCO Dashboard
"""

from __future__ import annotations

import importlib.util
from pathlib import Path

SRC_DIR = Path(__file__).resolve().parent


def load_module(filename: str):
    path = SRC_DIR / filename
    spec = importlib.util.spec_from_file_location(path.stem, path)
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(mod)
    return mod


def main() -> None:
    print("=" * 72)
    print("  NON-TRADED RISK REPORTING & ANALYTICS PIPELINE (LCR | NSFR | IRRBB)")
    print("=" * 72)

    m1 = load_module("01_fetch_bnm_rates.py")
    m2 = load_module("02_prepare_datasets.py")
    m3 = load_module("03_validate_reconcile.py")
    m4 = load_module("04_risk_engine.py")
    m5 = load_module("05_export_excel_pack.py")
    m6 = load_module("06_generate_visuals.py")

    print("\n[Step 1/6] Fetching BNM OPR & MGS Yield Curve...")
    m1.build_yield_curve()

    print("\n[Step 2/6] Generating Banking-Book Sub-Ledger, GL Controls & Pillar 3 Template...")
    m2.generate_subledger()
    m2.generate_pillar3_benchmark_template()

    print("\n[Step 3/6] Running 10 Automated Data Validation & Reconciliation Checks...")
    m3.run_validation_and_reconciliation()

    print("\n[Step 4/6] Computing Basel III LCR, NSFR & 6-Scenario IRRBB Risk Marts...")
    m4.run_risk_engine()

    print("\n[Step 5/6] Exporting Formatted Management Committee Excel Pack...")
    m5.export_excel_pack()

    print("\n[Step 6/6] Generating Executive PNG Charts & Interactive HTML Dashboard...")
    m6.generate_all_visuals()

    print("\n" + "=" * 72)
    print("  PIPELINE COMPLETE — READY FOR POWER BI DESKTOP & ALCO REVIEW")
    print("=" * 72)


if __name__ == "__main__":
    main()
