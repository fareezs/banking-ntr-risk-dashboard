-- =============================================================================
-- Analytical Reporting Views for Power BI / Management Committee Reporting
-- =============================================================================

-- 1. Executive Liquidity KPI View (Headline LCR & NSFR across Stress Scenarios)
CREATE VIEW IF NOT EXISTS vw_executive_liquidity_kpis AS
SELECT
    report_date,
    scenario_name,
    metric_group,
    ROUND(ratio_pct, 2) AS ratio_pct,
    regulatory_floor,
    internal_trigger,
    ROUND(ratio_pct - regulatory_floor, 2) AS regulatory_buffer_pct,
    alert_status
FROM mart_liquidity_summary
WHERE component_name IN ('Headline LCR', 'Headline NSFR');

-- 2. IRRBB Supervisory Outlier Monitor (BCBS d368 15% Tier 1 Capital Test)
CREATE VIEW IF NOT EXISTS vw_irrbb_outlier_monitor AS
SELECT
    report_date,
    scenario_name,
    short_shock_bps,
    long_shock_bps,
    ROUND(delta_eve_rm_m, 2) AS delta_eve_rm_m,
    ROUND(delta_eve_pct_tier1, 2) AS delta_eve_pct_tier1,
    ROUND(delta_nii_12m_rm_m, 2) AS delta_nii_12m_rm_m,
    outlier_threshold_pct,
    alert_status
FROM mart_irrbb_scenarios
ORDER BY delta_eve_pct_tier1 ASC;

-- 3. Data Quality & Reconciliation Control Dashboard View
CREATE VIEW IF NOT EXISTS vw_dq_control_summary AS
SELECT
    run_id,
    run_timestamp,
    COUNT(*) AS total_checks,
    SUM(CASE WHEN status = 'PASS' THEN 1 ELSE 0 END) AS checks_passed,
    SUM(CASE WHEN status = 'FAIL' THEN 1 ELSE 0 END) AS checks_failed,
    SUM(CASE WHEN status = 'WARN' THEN 1 ELSE 0 END) AS checks_warn,
    ROUND(100.0 * SUM(CASE WHEN status = 'PASS' THEN 1 ELSE 0 END) / COUNT(*), 1) AS pass_rate_pct,
    ROUND(SUM(ABS(variance_rm_m)), 2) AS total_abs_variance_rm_m
FROM dq_validation_log
GROUP BY run_id, run_timestamp;
