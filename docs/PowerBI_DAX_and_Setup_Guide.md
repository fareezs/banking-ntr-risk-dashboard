# Power BI Desktop Build Guide & Copy-Paste DAX Measures

Follow this step-by-step checklist in **Power BI Desktop** to build the 4-page **Non-Traded Risk Executive Dashboard** and save it as `outputs/Non_Traded_Risk_Dashboard.pbix`.

---

## 1. Import the 6 Clean Tables (Power Query)

1. Open **Power BI Desktop** → **Home** → **Get Data** → **Text/CSV**.
2. Import all **6 files** (use **Transform Data** to verify column types before clicking **Close & Apply**):
   - `data/processed/mart_liquidity_summary.csv`
   - `data/processed/mart_irrbb_repricing_gap.csv`
   - `data/processed/mart_irrbb_scenarios.csv`
   - `data/processed/dq_validation_log.csv`
   - `data/processed/gl_reconciliation_detail.csv`
   - `data/raw/pillar3_benchmark_template.csv` *(15 verified public rows — Maybank, CIMB, Public Bank, RHB, BNM Banking System)*
3. In **Power Query Editor**, verify data types:
   - `report_date`: **Date**
   - `bucket_order`, `quarter_sort`, `records_checked`, `records_failed`: **Whole Number**
   - All `*_rm_m`, `*_pct`, `*_bps`, `regulatory_floor`, `internal_trigger`, `midpoint_years`: **Decimal Number**
4. Click **Close & Apply**.
5. **Fix chronological axis sorting** in **Table View** (left sidebar):
   - Select `mart_irrbb_repricing_gap` → click `time_bucket` → **Column tools** → **Sort by column** → `bucket_order` (`0-1M` through `>5Y`).
   - Select `pillar3_benchmark_template` → click `report_quarter` → **Column tools** → **Sort by column** → `quarter_sort` (`Q4 2024` through `Q3 2026`).
6. *(Optional)* In **Model View**, leave these 6 aggregated mart tables standalone (no cross-table joins required because each page filters its dedicated mart cleanly; the Scenario slicer on Page 1 filters `mart_liquidity_summary[scenario_name]`).

---

## 2. Create `_Measures` Table & Copy-Paste DAX Measures

1. Go to **Home** → **Enter data** → name the table `_Measures` → click **Load**.
2. Right-click `_Measures` → **New measure** and paste each measure below (hide `Column1` afterwards so `_Measures` shows the calculator icon):

```dax
// === LIQUIDITY RISK (LCR & NSFR) ===
Headline LCR (%) =
CALCULATE(
    MAX(mart_liquidity_summary[ratio_pct]),
    mart_liquidity_summary[component_name] = "Headline LCR"
)

LCR Buffer vs BNM Floor (%) =
[Headline LCR (%)] - 100

LCR Alert Color =
SWITCH(
    TRUE(),
    [Headline LCR (%)] < 100, "#B91C1C",
    [Headline LCR (%)] < 115, "#B45309",
    "#15803D"
)

Headline NSFR (%) =
CALCULATE(
    MAX(mart_liquidity_summary[ratio_pct]),
    mart_liquidity_summary[component_name] = "Headline NSFR",
    mart_liquidity_summary[scenario_name] = "Base Case"
)

// === VERIFIED PILLAR 3 BENCHMARKS ===
Maybank Latest LCR (%) =
VAR LatestQ =
    CALCULATE(
        MAX(pillar3_benchmark_template[quarter_sort]),
        pillar3_benchmark_template[bank_name] = "Maybank Group"
    )
RETURN
    CALCULATE(
        MAX(pillar3_benchmark_template[lcr_pct]),
        pillar3_benchmark_template[bank_name] = "Maybank Group",
        pillar3_benchmark_template[quarter_sort] = LatestQ
    )

// === IRRBB (DELTA EVE & DELTA NII) ===
Worst Delta EVE (% Tier 1) =
MIN(mart_irrbb_scenarios[delta_eve_pct_tier1])

IRRBB Outlier Status =
IF(
    [Worst Delta EVE (% Tier 1)] <= -15,
    "BREACH (>15% Tier 1)",
    IF([Worst Delta EVE (% Tier 1)] <= -10, "WATCH (10-15%)", "WITHIN LIMIT")
)

Delta NII +200bps (RM m) =
CALCULATE(
    SUM(mart_irrbb_scenarios[delta_nii_12m_rm_m]),
    mart_irrbb_scenarios[scenario_id] = "S1"
)

// === DATA GOVERNANCE & CONTROLS ===
DQ Pass Rate (%) =
DIVIDE(
    CALCULATE(COUNTROWS(dq_validation_log), dq_validation_log[status] = "PASS"),
    COUNTROWS(dq_validation_log),
    0
) * 100

GL Breaks Count =
CALCULATE(
    COUNTROWS(gl_reconciliation_detail),
    ABS(gl_reconciliation_detail[variance_rm_m]) > 0.01
)

Total GL Abs Variance (RM m) =
SUMX(gl_reconciliation_detail, ABS(gl_reconciliation_detail[variance_rm_m]))
```

---

## 3. Page-by-Page Executive Visual Blueprint

Use a clean institutional theme: **Dark Navy `#0F2942`** header banner, **Maybank Gold `#D99B00`** accent underline, light canvas **`#F8FAFC`**, white cards with subtle `#E2E8F0` borders.

### Page 1 — `ALCO Executive Snapshot`
1. **Top Slicer (Dropdown / Tile):** `mart_liquidity_summary[scenario_name]` (default to `Base Case`).
2. **Row of 5 KPI Cards:**
   - `Headline LCR (%)` → Format → Callout value color → `fx` → **Field value** → `[LCR Alert Color]`
   - `Headline NSFR (%)`
   - `Worst Delta EVE (% Tier 1)` *(add subtitle `[IRRBB Outlier Status]`)*
   - `Delta NII +200bps (RM m)`
   - `DQ Pass Rate (%)`
3. **Left Visual — Line Chart (`Maybank Group Verified LCR & NSFR Trend`):**
   - **X-axis:** `pillar3_benchmark_template[report_quarter]` (sorted by `quarter_sort`)
   - **Y-axis:** `lcr_pct` (Navy `#0F2942`) and `nsfr_pct` (Teal `#0D9488`)
   - **Visual Filter:** `bank_name = "Maybank Group"`
   - **Analytics Pane:** Add **Y-axis constant line** at `100` (Red dashed, label *"BNM Floor 100%"*) and `115` (Amber dotted, *"Internal Trigger 115%"*).
4. **Right Visual — Clustered Bar Chart (`Malaysian Peers & System LCR Benchmark`):**
   - **Y-axis:** `bank_name` (or concatenate `bank_name & " (" & report_quarter & ")"` as a calculated column for exact quarter labels)
   - **X-axis:** `lcr_pct`
   - **Visual Filter:** Keep `Q4 2025` rows (plus `Public Bank Group` `Q4 2024` and `Maybank Group` `Q3 2026`)
   - **Analytics Pane:** Add **X-axis constant line** at `100` (Red dashed).
5. **Footer Text Box:** *"Data Lineage: BNM OPR & Pillar 3 peer ratios are verified public disclosures; stress/IRRBB metrics use a calibrated illustrative sub-ledger."*

### Page 2 — `Liquidity Deep Dive`
1. **Left Visual — Clustered Column Chart (`LCR Across 3 Stress Scenarios`):**
   - **X-axis:** `mart_liquidity_summary[scenario_name]`
   - **Y-axis:** `mart_liquidity_summary[ratio_pct]`
   - **Visual Filter:** `component_name = "Headline LCR"`
   - **Analytics Pane:** Constant line at `100` (Red dashed) and `115` (Amber dotted).
   - **Conditional Formatting on Columns:** Red `<100`, Amber `100–115`, Green `>=115`.
2. **Right Visual — Clustered Bar Chart (`NSFR Structural Funding: ASF vs. RSF`):**
   - **Y-axis:** `mart_liquidity_summary[component_name]`
   - **X-axis:** `mart_liquidity_summary[weighted_rm_m]`
   - **Visual Filter:** `metric_group = "NSFR"` and exclude `Headline NSFR`, `Total Available Stable Funding (ASF)`, `Total Required Stable Funding (RSF)`.
3. **Bottom Visual — Table (`30-Day LCR Schedule`):**
   - Columns: `scenario_name`, `component_name`, `gross_rm_m`, `weighted_rm_m`, `ratio_pct`, `alert_status`.

### Page 3 — `IRRBB Sensitivity & Repricing Gap`
1. **Left Visual — Line and Clustered Column Chart (`8-Bucket Repricing Maturity Gap`):**
   - **X-axis:** `mart_irrbb_repricing_gap[time_bucket]` (sorted by `bucket_order`)
   - **Column Y-axis:** `assets_rm_m` (Navy) and `liabilities_rm_m` (Light Blue)
   - **Line Y-axis:** `cumulative_gap_rm_m` (Gold `#D99B00`, markers ON)
2. **Top-Right Visual — Clustered Bar Chart (`ΔEVE % Tier 1 vs. BCBS -15% Limit`):**
   - **Y-axis:** `mart_irrbb_scenarios[scenario_name]`
   - **X-axis:** `mart_irrbb_scenarios[delta_eve_pct_tier1]`
   - **Analytics Pane:** X-axis constant line at **`-15`** (Red dashed, *"BCBS Outlier Limit -15%"*).
3. **Bottom-Right Visual — Table (`6-Scenario IRRBB Summary`):**
   - Columns: `scenario_id`, `scenario_name`, `delta_eve_rm_m`, `delta_eve_pct_tier1`, `delta_nii_12m_rm_m`, `alert_status`.
   - Apply conditional font color on `delta_nii_12m_rm_m` (Green `>0`, Red `<0`).

### Page 4 — `Data Quality & GL Controls`
1. **Top KPI Strip:** `DQ Pass Rate (%)`, `GL Breaks Count`, `Total GL Abs Variance (RM m)`.
2. **Left Visual — Table (`Automated Data Validation Audit Log`):**
   - Columns: `check_id`, `check_name`, `dimension`, `records_failed`, `status`, `details`.
   - Conditional background color on `status`: `PASS` = `#DCFCE7`, `WARN` = `#FEF3C7`, `FAIL` = `#FEE2E2`.
3. **Right Visual — Table (`GL-to-Subledger Reconciliation Detail`):**
   - Columns: `side`, `product_type`, `gl_balance_rm_m`, `subledger_rm_m`, `variance_rm_m`.
   - Conditional font color on `variance_rm_m`: Red when `<> 0` (instantly spotlights the `-RM 12.50m` Wholesale Unsecured Funding GL break!).

---

## 4. Save & Export Screenshots for GitHub / Portfolio
1. Save the file as `outputs/Non_Traded_Risk_Dashboard.pbix`.
2. Capture 16:9 screenshots of each of the 4 pages (`docs/screenshots/pbi_page1_alco.png` … `pbi_page4_dq.png`) — we will link them right into `README.md` in Phase 4!
