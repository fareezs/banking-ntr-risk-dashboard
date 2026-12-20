# Non-Traded Risk Reporting — Standard Operating Procedure (SOP) & Controls

## 1. Purpose & Scope
Documents the automated data ingestion, validation, reconciliation, calculation, and reporting controls for the **Non-Traded Risk Dashboard** covering Basel III Liquidity Risk (**LCR**, **NSFR**) and Interest Rate Risk in the Banking Book (**IRRBB**: $\Delta\text{EVE}$, $\Delta\text{NII}$).

## 2. End-to-End Control Workflow
1. **Rate Ingestion (`01_fetch_bnm_rates.py`):** Pulls latest BNM OPR and normalized MGS yield curve (3M–20Y) with deterministic offline benchmark fallback and source stamping.
2. **Sub-Ledger & GL Control Staging (`02_prepare_datasets.py`):** Stages contract-level banking-book balances alongside independent General Ledger (GL) product control totals.
3. **Pre-Calculation Validation Gate (`03_validate_reconcile.py`):** Runs **10 automated checks** across Completeness, Uniqueness, Validity, Regulatory Bounds, and GL Reconciliation:
   - Critical account-level errors (null repricing dates, negative balances, unmapped product codes, maturity < repricing date) are automatically **quarantined** into `data/processed/dq_exceptions.csv` so corrupted rows cannot silently distort regulatory ratios.
   - All product lines are reconciled against `gl_control_totals.csv` at an **RM0.01m** tolerance; any variance triggers a `FAIL` status in `dq_validation_log.csv` requiring Finance/Treasury investigation prior to Board sign-off.
4. **Risk Calculation (`04_risk_engine.py`):** Computes Basel III LCR (enforcing 15%/50% Level 2 haircuts, 40%/15% HQLA caps, and 75% inflow cap), NSFR, 8-bucket Repricing Gap, and 6 BCBS d368 IRRBB shock scenarios against a **15% Tier 1 Capital supervisory outlier threshold**.
5. **Automated Management Reporting (`05_export_excel_pack.py` + Power BI):** Generates a formatted 6-tab Excel Management Committee pack and refreshes BI-ready mart CSVs + SQLite database tables with zero manual copy-paste.

## 3. Data Lineage & Verified Public Benchmark Sources

This project strictly separates **verified public Malaysian market & regulatory disclosures** from the **calibrated illustrative sub-ledger** used for stress testing and IRRBB modelling:

| Dataset | Scope / Lineage | Official Source & Verification Notes |
| :--- | :--- | :--- |
| `data/raw/bnm_yield_curve.csv` | **Real Public Market Rate + Benchmark Spreads** | Live Overnight Policy Rate (**OPR**) fetched via Bank Negara Malaysia OpenAPI (`https://api.bnm.gov.my/public/opr`), paired with normalized MGS tenor spreads (`3M`–`20Y`) and deterministic offline fallback. |
| `data/raw/pillar3_benchmark_template.csv` | **Verified Public Bank Disclosures (`Verified_Pillar3`)** | **Maybank Group (`Q4 2024`–`Q3 2026`, 8 quarters):** Official Maybank Financial Results & Analyst Presentations (`maybank.com`) — Group LCR (12-month rolling average per BNM guidelines) from `134.0%` (`Q4 2024`) to `141.2%` (`Q3 2025`) to `126.6%` (`Q3 2026`), and Group NSFR from `116.4%` (`Q4 2024`) to `113.4%` (`Q2 2026`). **Peer & System Benchmarks:** CIMB Bank Berhad (`133.0%` FY24, `146.0%` FY25 avg LCR) & CIMB Islamic Bank (`135.0%` FY25 avg LCR) from CIMB FY25 Analyst Presentation (`cimb.com`); Public Bank Group (`133.4%` FY24 avg LCR) from FY24 Financial Results; RHB Bank Group (`136.7%` FY25 LCR) from FY25 Annual Report (`rhbgroup.com`); BNM Banking System aggregate (`154.8%` LCR / `115.7%` NSFR at end-2025; `145.9%` mid-2026 LCR) from BNM Financial Stability Review 2H 2025 & 2026 Monthly Highlights (`bnm.gov.my`). |
| `data/raw/banking_book_positions.csv` & `gl_control_totals.csv` | **Calibrated Illustrative Sub-Ledger (Synthetic)** | 3,950 reproducible (`seed=42`) banking-book accounts calibrated to Malaysian Tier-1 banking proportions (~RM 500bn assets, RM 52bn Tier 1 Capital) with 6 intentionally injected data-quality anomalies to prove automated controls. **Not** internal Maybank customer or GL data. |

> **Methodology & Scope Integrity Notes on Pillar 3 Columns:**
> - **Why `hqla_rm_bn` and `net_outflows_rm_bn` are intentionally `NULL`:** Group-level quarterly investor releases disclose headline LCR (%) and NSFR (%) ratios, whereas RM-denominated HQLA and Net Cash Outflow tables are published at individual legal-entity Pillar 3 levels (e.g., Malayan Banking Berhad, Maybank Islamic, Maybank Singapore). Rather than back-solving or mixing entity scopes, unverified sub-components are kept `NULL`.
> - **Why Maybank `Q3 2026` NSFR and certain peer NSFR cells are `NULL`:** Those interim headline releases reported LCR without publishing a consolidated Group NSFR figure. Only explicitly verified public figures are recorded.
> - **Overwrite Protection:** `02_prepare_datasets.py` automatically preserves `pillar3_benchmark_template.csv` whenever `Verified_Pillar3` rows are present so re-running the pipeline never overwrites verified disclosures.

## 4. Known Model Simplifications (Transparent Methodology Disclosure)
* **Constant Balance Sheet:** 12-month $\Delta\text{NII}$ assumes maturing assets/liabilities roll over at constant volumes without dynamic balance-sheet growth.
* **Simplified Behavioural Modelling:** Non-maturing deposits (CASA) use static pass-through betas (40% Retail / 60% Corporate) and fixed behavioural slotting rather than econometric core/non-core decay curves or loan prepayment optionality.
* **Non-Negative Rate Floor on $\Delta$EVE vs. $\Delta$NII:** Shocked discount curves in $\Delta\text{EVE}$ are floored at `0.0%`; 12-month $\Delta\text{NII}$ uses linear pass-through beta scaling without individual account zero-floor optionality.
