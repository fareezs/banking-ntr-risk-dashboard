# Banking Liquidity & Interest Rate Risk Dashboard (Non-Traded Risk)

![Python](https://img.shields.io/badge/Python-3.11%2B-0F2942?style=flat-square)
![Rust](https://img.shields.io/badge/Rust-2021%20%7C%20WASM-CE422B?style=flat-square)
![Basel III](https://img.shields.io/badge/Framework-Basel%20III%20LCR%20%7C%20NSFR%20%7C%20BCBS%20d368-D99B00?style=flat-square)
[![CI](https://github.com/fareezs/banking-ntr-risk-dashboard/actions/workflows/ci.yml/badge.svg)](https://github.com/fareezs/banking-ntr-risk-dashboard/actions/workflows/ci.yml)
![Tests](https://img.shields.io/badge/pytest-19%2F19%20Passing-15803D?style=flat-square)
![Outputs](https://img.shields.io/badge/Outputs-Power%20BI%20%7C%206--Tab%20Excel%20%7C%20HTML%20ALCO-3B6E9C?style=flat-square)

An end-to-end **Non-Traded Risk Reporting & Analytics** pipeline covering **Basel III Liquidity Risk (LCR & NSFR)**, **Interest Rate Risk in the Banking Book (IRRBB: 8-Bucket Repricing Gap, $\Delta$EVE & 12-Month $\Delta$NII)**, **Automated Data Validation & GL Reconciliation Controls**, and **Executive Management Committee Reporting** (Power BI Desktop + Automated 6-Tab Excel Pack + Interactive HTML Workbench).

> **Data Lineage & Transparency Notice:**
> - **Verified Public Market & Regulatory Data:** Overnight Policy Rate (**OPR = `2.75%`**) is pulled live from **Bank Negara Malaysia (BNM) OpenAPI** (`api.bnm.gov.my/public/opr`), and peer liquidity benchmarks (**15 verified quarterly/annual rows**) are sourced directly from official public disclosures of **Maybank Group (`Q4 2024`–`Q3 2026`)**, **CIMB Bank / CIMB Islamic**, **Public Bank**, **RHB Bank**, and **BNM's Financial Stability Review & Monthly Highlights**.
> - **Calibrated Illustrative Sub-Ledger:** Account-level banking-book positions (`3,950` accounts, `RM 500bn` assets, `RM 52bn` Tier 1 Capital, `seed=42`) are **reproducible synthetic data** calibrated to Malaysian Tier-1 banking proportions with `6` intentionally injected data-quality anomalies to prove automated validation, exception quarantine, and GL reconciliation controls. No proprietary or confidential bank data is used.

---

## System Architecture

```mermaid
flowchart LR
    A["BNM OpenAPI (Live OPR 2.75%)<br/>+ Verified Pillar 3 Disclosures<br/>+ Illustrative Sub-Ledger & GL"] --> B["SQLite / PostgreSQL<br/>Staging Layer<br/>(sql/01_schema.sql)"]
    B --> C["DQ & GL Recon Gate<br/>(03_validate_reconcile.py)<br/>10 Automated Controls"]
    C -->|"3,945 Clean Rows"| D["Risk Analytics Engine<br/>(04_risk_engine.py)<br/>LCR | NSFR | 6 IRRBB Shocks"]
    C -->|"5 Quarantined + GL Breaks"| E["Audit Trail<br/>dq_validation_log.csv<br/>dq_exceptions.csv"]
    D --> F["BI Risk Marts<br/>mart_*.csv + SQL Views"]
    E --> F
    F --> G["6-Tab Excel Pack<br/>(05_export_excel_pack.py)"]
    F --> H["4-Page Power BI (.pbix)<br/>& Executive Visuals"]
```

---

## Executive Dashboard Outputs & Verified Results

### 1. Verified Malaysian Banking Liquidity Benchmarks (Pillar 3 & Official Disclosures)
![Verified Malaysian Banking Liquidity Benchmarks](outputs/charts/01_pillar3_liquidity_trend.png)

- **Maybank Group (`Q4 2024`–`Q3 2026`, 8 quarters):** LCR rose from `134.0%` (`Q4 2024`) to a `141.2%` peak (`Q3 2025`), then normalized to `126.6%` (`Q3 2026`), with NSFR holding steady at `113.3%`–`117.9%` — consistently above BNM's `100%` regulatory minimum.
- **Peer & System Snapshot (`Q4 2025`):** BNM Banking System `154.8%` (NSFR `115.7%`), CIMB Bank `146.0%`, Maybank Group `138.2%`, RHB Bank `136.7%`, CIMB Islamic `135.0%`, and Public Bank `133.4%` (`FY2024` avg). Exact filing citations are recorded in [pillar3_benchmark_template.csv](data/raw/pillar3_benchmark_template.csv) and [Reporting_SOP_and_Controls.md](docs/Reporting_SOP_and_Controls.md).

---

### 2. Basel III Liquidity Stress Testing (LCR & NSFR)
![Basel III LCR Stress Testing & NSFR Drivers](outputs/charts/02_lcr_stress_and_nsfr.png)

| Scenario | Metric | Ratio (%) | BNM Floor | Internal Trigger | Status |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Base Case | **LCR** | **`142.92%`** | 100.0% | 115.0% | Green |
| Moderate Deposit Run (`+15%` Outflow) | **LCR** | **`116.37%`** | 100.0% | 115.0% | Green |
| Severe Wholesale Freeze (`+30%` Outflow, `-5%` HQLA) | **LCR** | **`92.24%`** | 100.0% | 115.0% | **Red (Breach)** |
| Base Case (ASF `RM 350.8bn` / RSF `RM 302.0bn`) | **NSFR** | **`116.17%`** | 100.0% | 110.0% | Green |

*Enforces Basel III Level 2A (`15%`) & Level 2B (`50%`) haircuts, Annex 1 `40%` total Level 2 & `15%` Level 2B HQLA caps, and the `75%` 30-day cash inflow cap.*

---

### 3. IRRBB Repricing Maturity Gap & BCBS d368 6-Scenario Shocks
![IRRBB Repricing Gap, Delta EVE & Delta NII](outputs/charts/03_irrbb_gap_and_scenarios.png)

| ID | BCBS d368 Scenario | Short / Long (bps) | ΔEVE (RM m) | ΔEVE (% Tier 1) | 12M ΔNII (RM m) | Outlier Status |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: |
| **S1** | Parallel Up (+200 bps) | +200 / +200 | -3,557.04 | **`-6.84%`** | **`+1,471.01`** | Green (vs `-15%`) |
| **S2** | Parallel Down (-200 bps) | -200 / -200 | +4,073.17 | `+7.83%` | `-1,471.01` | Green |
| **S3** | Steepener | -150 / +150 | -1,900.08 | `-3.65%` | `-991.59` | Green |
| **S4** | Flattener | +150 / -150 | +1,999.36 | `+3.84%` | `+991.59` | Green |
| **S5** | Short Rate Up | +250 / 0 | -739.03 | `-1.42%` | `+1,745.71` | Green |
| **S6** | Short Rate Down | -250 / 0 | +768.74 | `+1.48%` | `-1,745.71` | Green |

> **ALCO Earnings vs. Value Trade-Off:** Positive short-term repricing gap (`+RM 28.1bn` within `0–12M`, floating mortgages & corporate loans repricing faster than sticky `40%`-beta Retail CASA) drives **+RM 1.47bn 12M ΔNII** under `+200 bps`, while long-duration fixed MGS/SME assets (`+RM 62.7bn` in `3–5Y` & `>5Y`) lose present value, lowering **ΔEVE by -6.84% of Tier 1 Capital** (comfortably inside the `-15%` BCBS supervisory outlier threshold).

---

### 4. Automated Data Quality Gate & GL-to-Subledger Reconciliation
![Data Governance Gate & GL Reconciliation Breaks](outputs/charts/04_dq_and_gl_controls.png)

- **10 Automated Controls (`DQ-01`–`DQ-10`):** Completeness, uniqueness, balance/coupon validity, product taxonomy integrity, date consistency, Basel factor bounds, GL reconciliation (`±RM 0.01m` tolerance), balance sheet identity, HQLA 40% cap, and BNM yield curve sanity.
- **Exception Quarantine:** `5` corrupted records (`2` null repricing dates, `1` negative `-RM 14.25m` SME loan, `1` unmapped `LEGACY_UNMAPPED_FACILITY`, `1` maturity < repricing date) are automatically isolated into `data/processed/dq_exceptions.csv` before risk calculation, alongside flagging the `-RM 12.50m` Wholesale Unsecured Funding GL variance.

---

## Project Structure

```text
banking-ntr-risk-dashboard/
├── data/
│   ├── raw/                  # Live BNM yield curve, verified Pillar 3 CSV, sub-ledger, GL totals
│   ├── processed/            # Clean validated sub-ledger, DQ audit log, exceptions, BI risk marts
│   └── ntr_risk.db           # SQLite warehouse mirroring PostgreSQL schema + 3 SQL views
├── docs/
│   ├── PowerBI_DAX_and_Setup_Guide.md
│   └── Reporting_SOP_and_Controls.md
├── outputs/
│   ├── charts/               # 4 high-resolution (300 DPI) executive PNG charts
│   ├── annotated/            # 4 annotated walkthrough snapshots for interview / ALCO review
│   ├── Non_Traded_Risk_Management_Pack.xlsx       # 6-tab formatted Excel Management Pack
│   ├── Non_Traded_Risk_Dashboard.pbix             # 4-page Power BI Desktop Dashboard
│   ├── Non_Traded_Risk_Interactive_Dashboard.html # Synced minimalist executive front page
│   ├── Non_Traded_Risk_Guide.html                 # Synced plain-English (ELI15) guide & sandbox
│   └── Non_Traded_Risk_Details.html               # Synced methodology, lineage & triage page
├── index.html                # Cloudflare Pages minimalist executive front page
├── guide.html                # Cloudflare Pages plain-English "What is NTR?" explainer & sandbox
├── details.html              # Cloudflare Pages methodology, data lineage & triage page
├── rust/
│   └── ntr-risk-engine/      # Zero-dependency Rust Basel III / IRRBB library, CLI & wasm32 target
├── _headers                  # Cloudflare Pages security & caching headers
├── sql/
│   ├── 01_schema.sql         # PostgreSQL / SQLite DDL
│   └── 02_analytics_views.sql# BI-ready SQL reporting views
├── src/
│   ├── 01_fetch_bnm_rates.py
│   ├── 02_prepare_datasets.py
│   ├── 03_validate_reconcile.py
│   ├── 04_risk_engine.py
│   ├── 05_export_excel_pack.py
│   ├── 06_generate_visuals.py
│   ├── web_dashboard.py
│   ├── build_powerbi_report.py
│   └── run_pipeline.py
├── tests/
│   └── test_risk_and_controls.py  # 19 pytest unit tests verifying Basel III, IRRBB & DQ rules
├── pyproject.toml
└── README.md
```

---

## Quick Start & Verification

```powershell
# 1. Create virtual environment & install dependencies (uv)
uv venv
uv pip install pandas numpy requests openpyxl matplotlib pytest --python .venv\Scripts\python.exe

# 2. Run the full end-to-end pipeline (BNM rates -> DQ -> Risk Engine -> Excel -> Visuals)
.venv\Scripts\python.exe src\run_pipeline.py

# 3. Run automated Basel III, IRRBB & DQ unit tests (19 tests)
.venv\Scripts\python.exe -m pytest tests -v

# 4. (Optional) Run the zero-dependency Rust stress engine & plain-English CLI
cargo test --manifest-path rust/ntr-risk-engine/Cargo.toml
cargo run --manifest-path rust/ntr-risk-engine/Cargo.toml
cargo run --manifest-path rust/ntr-risk-engine/Cargo.toml -- --stress 30 5 200
```

### Key Deliverables
1. **[index.html](index.html), [guide.html](guide.html) & [details.html](details.html)** — Three-page Cloudflare-Pages-ready web dashboard (also synced to `outputs/`): a minimalist executive front page, a jargon-free "What is Non-Traded Risk?" guide with an interactive stress sandbox, and a dedicated Details & Notes page housing Pillar 3 citations, exception triage, architecture, and ALCO sign-off.
2. **[rust/ntr-risk-engine](rust/ntr-risk-engine)** — Zero-dependency Rust library (`rlib` + `wasm32-unknown-unknown` `cdylib`) and `ntr-summary` CLI implementing Basel III HQLA haircuts/caps, LCR stress testing, BCBS d368 IRRBB sensitivities, and a 30-second plain-English terminal summary.
3. **[Non_Traded_Risk_Management_Pack.xlsx](outputs/Non_Traded_Risk_Management_Pack.xlsx)** — 6-tab formatted Management Committee Excel pack (`Executive_Summary`, `LCR_NSFR_Schedule`, `IRRBB_Repricing_Gap`, `IRRBB_Scenarios`, `DQ_Control_Log`, `GL_Reconciliation`).
4. **[Non_Traded_Risk_Dashboard.pbix](outputs/Non_Traded_Risk_Dashboard.pbix)** — 4-page Power BI Desktop report (`ALCO Executive Snapshot`, `Liquidity Deep Dive`, `IRRBB Sensitivity & Repricing Gap`, `Data Quality & GL Controls`) backed by 6 validated CSV marts and 11 DAX measures.
5. **[tests/test_risk_and_controls.py](tests/test_risk_and_controls.py)** — 19 automated `pytest` tests (run via GitHub Actions CI on Python 3.11 & 3.12, alongside the Rust Cargo test & WASM job) verifying HQLA 15%/50% haircuts, 40%/15% caps, 75% inflow cap, NSFR, BCBS 15% Tier 1 $\Delta$EVE outlier flag, $\Delta$NII betas, zero-rate flooring, all 8 repricing buckets, DQ quarantine controls, GL break detection, and Pillar 3 overwrite protection.

### Cloudflare Pages Deployment
Connect this repository directly to **Cloudflare Pages** with:
- **Framework preset:** `None`
- **Build command:** *(leave blank)*
- **Build output directory:** `/`
