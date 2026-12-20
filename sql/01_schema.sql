-- =============================================================================
-- Non-Traded Risk Reporting & Analytics Schema (PostgreSQL / SQLite Compatible)
-- Covers: BNM Market Rates, Pillar 3 Disclosures, Banking Book Sub-Ledger,
--         Data Quality & Reconciliation Audit Log, and BI Risk Marts
-- =============================================================================

-- 1. RAW / STAGING TABLES
CREATE TABLE IF NOT EXISTS raw_bnm_yield_curve (
    curve_date      TEXT NOT NULL,
    tenor_label     TEXT NOT NULL,
    tenor_years     REAL NOT NULL,
    yield_pct       REAL NOT NULL,
    opr_pct         REAL NOT NULL,
    data_source     TEXT NOT NULL,
    PRIMARY KEY (curve_date, tenor_label)
);

CREATE TABLE IF NOT EXISTS raw_banking_book (
    account_id              TEXT,
    report_date             TEXT,
    side                    TEXT,       -- 'Asset' | 'Liability' | 'Equity'
    product_type            TEXT,
    customer_segment        TEXT,
    currency                TEXT,
    book_value_rm_m         REAL,
    coupon_rate_pct         REAL,
    rate_type               TEXT,       -- 'Floating' | 'Fixed' | 'Non-Maturing' | 'Non-Interest'
    repricing_date          TEXT,
    maturity_date           TEXT,
    pass_through_beta       REAL,       -- Behavioral rate pass-through for NII
    hqla_level              TEXT,       -- 'Level 1' | 'Level 2A' | 'Level 2B' | 'Non-HQLA'
    lcr_cashflow_type       TEXT,       -- 'Outflow' | 'Inflow' | 'Not_Applicable'
    lcr_factor              REAL,
    asf_factor              REAL,
    rsf_factor              REAL
);

CREATE TABLE IF NOT EXISTS raw_gl_control_totals (
    report_date         TEXT NOT NULL,
    side                TEXT NOT NULL,
    product_type        TEXT NOT NULL,
    gl_balance_rm_m     REAL NOT NULL,
    PRIMARY KEY (report_date, side, product_type)
);

CREATE TABLE IF NOT EXISTS raw_pillar3_benchmark (
    bank_name           TEXT NOT NULL,
    report_quarter      TEXT NOT NULL,
    quarter_sort        INTEGER NOT NULL,
    lcr_pct             REAL,
    nsfr_pct            REAL,
    hqla_rm_bn          REAL,
    net_outflows_rm_bn  REAL,
    data_status         TEXT NOT NULL,  -- 'Template_Illustrative' | 'Verified_Pillar3'
    source_filing       TEXT,
    PRIMARY KEY (bank_name, report_quarter)
);

-- 2. DATA GOVERNANCE & CONTROL LOG
CREATE TABLE IF NOT EXISTS dq_validation_log (
    run_id              TEXT NOT NULL,
    run_timestamp       TEXT NOT NULL,
    check_id            TEXT NOT NULL,
    check_name          TEXT NOT NULL,
    dimension           TEXT NOT NULL,  -- Completeness | Uniqueness | Validity | Reconciliation | Regulatory
    severity            TEXT NOT NULL,  -- Critical | High | Warning
    records_checked     INTEGER NOT NULL,
    records_failed      INTEGER NOT NULL,
    variance_rm_m       REAL DEFAULT 0.0,
    status              TEXT NOT NULL,  -- PASS | FAIL | WARN
    details             TEXT
);

-- 3. REPORTING MARTS (BI-READY)
CREATE TABLE IF NOT EXISTS mart_liquidity_summary (
    report_date         TEXT NOT NULL,
    scenario_name       TEXT NOT NULL,
    metric_group        TEXT NOT NULL,  -- 'LCR' | 'NSFR'
    component_name      TEXT NOT NULL,
    gross_rm_m          REAL NOT NULL,
    weighted_rm_m       REAL NOT NULL,
    ratio_pct           REAL,
    regulatory_floor    REAL,
    internal_trigger    REAL,
    alert_status        TEXT            -- 'Green' | 'Amber' | 'Red'
);

CREATE TABLE IF NOT EXISTS mart_irrbb_repricing_gap (
    report_date             TEXT NOT NULL,
    bucket_order            INTEGER NOT NULL,
    time_bucket             TEXT NOT NULL,
    midpoint_years          REAL NOT NULL,
    assets_rm_m             REAL NOT NULL,
    liabilities_rm_m        REAL NOT NULL,
    periodic_gap_rm_m       REAL NOT NULL,
    cumulative_gap_rm_m     REAL NOT NULL
);

CREATE TABLE IF NOT EXISTS mart_irrbb_scenarios (
    report_date                 TEXT NOT NULL,
    scenario_id                 TEXT NOT NULL,
    scenario_name               TEXT NOT NULL,
    short_shock_bps             REAL NOT NULL,
    long_shock_bps              REAL NOT NULL,
    base_eve_rm_m               REAL NOT NULL,
    shocked_eve_rm_m            REAL NOT NULL,
    delta_eve_rm_m              REAL NOT NULL,
    delta_eve_pct_tier1         REAL NOT NULL,
    delta_nii_12m_rm_m          REAL NOT NULL,
    outlier_threshold_pct       REAL NOT NULL,
    alert_status                TEXT NOT NULL   -- 'Green' | 'Amber' | 'Red'
);
