//! Zero-dependency Basel III Liquidity (LCR & NSFR) and BCBS d368 IRRBB
//! stress-testing engine written in Rust.
//!
//! Compiles both as a native Rust library (`rlib`) and as a lightweight
//! WebAssembly module (`wasm32-unknown-unknown`, `cdylib`) powering the
//! interactive sandbox on `guide.html`.

/// Basel III traffic-light alert status.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum AlertStatus {
    Green,
    Amber,
    Red,
}

impl AlertStatus {
    pub fn as_str(self) -> &'static str {
        match self {
            AlertStatus::Green => "Green",
            AlertStatus::Amber => "Amber",
            AlertStatus::Red => "Red",
        }
    }
}

/// Raw un-haircutted High-Quality Liquid Assets (RM Million).
#[derive(Debug, Clone, Copy)]
pub struct HqlaInputs {
    pub level1_rm_m: f64,
    pub level2a_rm_m: f64,
    pub level2b_rm_m: f64,
}

/// Post-haircut & post-cap HQLA breakdown (Basel III Annex 1).
#[derive(Debug, Clone, Copy)]
pub struct HqlaBreakdown {
    pub level1_weighted_rm_m: f64,
    pub level2_capped_rm_m: f64,
    pub total_hqla_rm_m: f64,
}

/// Apply Basel III haircuts (L2A 15%, L2B 50%) and caps (L2B <= 15%, total L2 <= 40%).
pub fn compute_capped_hqla(inputs: HqlaInputs) -> HqlaBreakdown {
    let l1 = inputs.level1_rm_m.max(0.0);
    let l2a = inputs.level2a_rm_m.max(0.0) * 0.85;
    let l2b = inputs.level2b_rm_m.max(0.0) * 0.50;

    // Step 1: 40% total Level 2 cap -> L2 <= (40 / 60) * L1 = (2/3) * L1
    let max_l2_total = (2.0 / 3.0) * l1;

    // Step 2: 15% Level 2B cap -> L2B <= (15 / 85) * (L1 + effective L2A)
    let eff_l2a = l2a.min(max_l2_total);
    let max_l2b_standalone = (15.0 / 85.0) * (l1 + eff_l2a);
    let max_l2b_combined = (0.15 * (l1 + max_l2_total)).min(max_l2_total - eff_l2a).max(0.0);

    // If L2A + L2B exceeds the 40% total cap, trim L2B first then L2A.
    let mut capped_l2b = l2b.min(max_l2b_standalone);
    let mut capped_l2a = l2a;
    if capped_l2a + capped_l2b > max_l2_total {
        capped_l2b = capped_l2b.min(max_l2b_combined);
        capped_l2a = capped_l2a.min(max_l2_total - capped_l2b);
    }

    let level2_capped = (capped_l2a + capped_l2b).min(max_l2_total);
    HqlaBreakdown {
        level1_weighted_rm_m: l1,
        level2_capped_rm_m: level2_capped,
        total_hqla_rm_m: l1 + level2_capped,
    }
}

/// Evaluate liquidity ratio against regulatory floor (100%) and internal alert trigger.
pub fn liquidity_alert(ratio_pct: f64, floor_pct: f64, trigger_pct: f64) -> AlertStatus {
    if ratio_pct < floor_pct {
        AlertStatus::Red
    } else if ratio_pct < trigger_pct {
        AlertStatus::Amber
    } else {
        AlertStatus::Green
    }
}

/// Result of a 30-day LCR stress simulation.
#[derive(Debug, Clone, Copy)]
pub struct LcrStressResult {
    pub stressed_hqla_rm_m: f64,
    pub stressed_net_outflows_rm_m: f64,
    pub lcr_pct: f64,
    pub status: AlertStatus,
    pub plain_english_verdict: &'static str,
}

/// Simulate a 30-day LCR stress shock with the Basel III 75% cash inflow cap.
///
/// * `outflow_shock_pct` — extra percentage outflow (e.g., `15.0` for +15% deposit run)
/// * `hqla_drop_pct` — percentage drop in HQLA market value (e.g., `5.0` for -5% bond sell-off)
pub fn simulate_lcr_stress(
    hqla_base_rm_m: f64,
    weighted_outflows_base_rm_m: f64,
    weighted_inflows_base_rm_m: f64,
    outflow_shock_pct: f64,
    hqla_drop_pct: f64,
) -> LcrStressResult {
    let hqla_mult = (1.0 - hqla_drop_pct / 100.0).max(0.0);
    let out_mult = (1.0 + outflow_shock_pct / 100.0).max(0.01);
    let in_mult = (1.0 - (outflow_shock_pct * (5.0 / 6.0)).min(45.0) / 100.0).max(0.25);

    let stressed_hqla = hqla_base_rm_m * hqla_mult;
    let stressed_outflows = weighted_outflows_base_rm_m * out_mult;
    let raw_inflows = weighted_inflows_base_rm_m * in_mult;
    let capped_inflows = raw_inflows.min(0.75 * stressed_outflows);
    let net_outflows = (stressed_outflows - capped_inflows).max(1.0);

    let lcr_pct = (stressed_hqla / net_outflows) * 100.0;
    let status = liquidity_alert(lcr_pct, 100.0, 115.0);
    let plain_english_verdict = match status {
        AlertStatus::Green => "Safe — plenty of emergency cash to survive 30 rough days.",
        AlertStatus::Amber => "Watch closely — above the 100% legal floor, but inside the bank's early-warning buffer.",
        AlertStatus::Red => "Danger — below 100%. The bank must trigger its emergency cash plan.",
    };

    LcrStressResult {
        stressed_hqla_rm_m: stressed_hqla,
        stressed_net_outflows_rm_m: net_outflows,
        lcr_pct,
        status,
        plain_english_verdict,
    }
}

/// Calibrated IRRBB sensitivity output for an interactive parallel rate shock.
#[derive(Debug, Clone, Copy)]
pub struct IrrbbQuickResult {
    pub shock_bps: f64,
    pub delta_nii_12m_rm_m: f64,
    pub delta_eve_rm_m: f64,
    pub delta_eve_pct_tier1: f64,
    pub status: AlertStatus,
    pub plain_english_verdict: &'static str,
}

/// Approximate 12-month ΔNII and ΔEVE (% Tier 1 Capital) calibrated to the
/// bank's RM 500bn book (+RM 1,471.01m ΔNII & -6.84% ΔEVE at +200 bps).
pub fn simulate_irrbb_shock(parallel_bps: f64, tier1_capital_rm_m: f64) -> IrrbbQuickResult {
    let scale = parallel_bps / 200.0;
    // Short-term asset-sensitive gap (+RM 28.1bn in 0-12M) lifts NII when rates rise.
    let delta_nii = 1471.01 * scale;

    // Slight positive convexity: bond prices rise slightly faster on cuts than they fall on hikes.
    let delta_eve = if parallel_bps >= 0.0 {
        -3557.04 * scale
    } else {
        4073.17 * (-scale)
    };
    let delta_eve_pct_tier1 = if tier1_capital_rm_m > 0.0 {
        (delta_eve / tier1_capital_rm_m) * 100.0
    } else {
        0.0
    };

    let status = if delta_eve_pct_tier1 <= -15.0 {
        AlertStatus::Red
    } else if delta_eve_pct_tier1 <= -10.0 {
        AlertStatus::Amber
    } else {
        AlertStatus::Green
    };

    let plain_english_verdict = if status == AlertStatus::Red {
        "Danger — long-term value drops past the -15% international safety limit."
    } else if parallel_bps > 10.0 {
        "Higher rates boost this year's profit, while long fixed bonds dip inside safe limits."
    } else if parallel_bps < -10.0 {
        "Lower rates lift long-term bond values, but trim this year's loan interest profit."
    } else {
        "Calm interest rates — both earnings and long-term capital remain steady."
    };

    IrrbbQuickResult {
        shock_bps: parallel_bps,
        delta_nii_12m_rm_m: delta_nii,
        delta_eve_rm_m: delta_eve,
        delta_eve_pct_tier1,
        status,
        plain_english_verdict,
    }
}

/// Compute NSFR (%) from weighted Available Stable Funding and Required Stable Funding.
pub fn compute_nsfr_pct(asf_rm_m: f64, rsf_rm_m: f64) -> f64 {
    if rsf_rm_m <= 0.0 {
        return 0.0;
    }
    (asf_rm_m / rsf_rm_m) * 100.0
}

// ---------------------------------------------------------------------------
// Zero-glue WebAssembly FFI exports (built with --target wasm32-unknown-unknown)
// ---------------------------------------------------------------------------
#[cfg(target_arch = "wasm32")]
#[no_mangle]
pub extern "C" fn wasm_lcr_ratio(
    hqla_base: f64,
    outflows_base: f64,
    inflows_base: f64,
    outflow_shock_pct: f64,
    hqla_drop_pct: f64,
) -> f64 {
    simulate_lcr_stress(
        hqla_base,
        outflows_base,
        inflows_base,
        outflow_shock_pct,
        hqla_drop_pct,
    )
    .lcr_pct
}

#[cfg(target_arch = "wasm32")]
#[no_mangle]
pub extern "C" fn wasm_delta_nii(parallel_bps: f64) -> f64 {
    simulate_irrbb_shock(parallel_bps, 52_000.0).delta_nii_12m_rm_m
}

#[cfg(target_arch = "wasm32")]
#[no_mangle]
pub extern "C" fn wasm_delta_eve_pct_t1(parallel_bps: f64, tier1_rm_m: f64) -> f64 {
    simulate_irrbb_shock(parallel_bps, tier1_rm_m).delta_eve_pct_tier1
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn hqla_haircuts_without_cap_binding() {
        let res = compute_capped_hqla(HqlaInputs {
            level1_rm_m: 100.0,
            level2a_rm_m: 20.0,
            level2b_rm_m: 10.0,
        });
        assert!((res.level2_capped_rm_m - 22.0).abs() < 0.01);
        assert!((res.total_hqla_rm_m - 122.0).abs() < 0.01);
    }

    #[test]
    fn hqla_40_percent_level2_cap_enforced() {
        let res = compute_capped_hqla(HqlaInputs {
            level1_rm_m: 100.0,
            level2a_rm_m: 200.0,
            level2b_rm_m: 0.0,
        });
        assert!((res.level2_capped_rm_m - 66.67).abs() < 0.02);
        assert!((res.level2_capped_rm_m / res.total_hqla_rm_m - 0.40).abs() < 0.001);
    }

    #[test]
    fn hqla_15_percent_level2b_cap_enforced() {
        let res = compute_capped_hqla(HqlaInputs {
            level1_rm_m: 100.0,
            level2a_rm_m: 0.0,
            level2b_rm_m: 100.0,
        });
        let expected = (15.0 / 85.0) * 100.0;
        assert!((res.level2_capped_rm_m - expected).abs() < 0.02);
        assert!((res.level2_capped_rm_m / res.total_hqla_rm_m - 0.15).abs() < 0.001);
    }

    #[test]
    fn lcr_base_case_matches_dashboard() {
        let res = simulate_lcr_stress(97_235.56, 89_300.0, 21_264.66, 0.0, 0.0);
        assert!((res.lcr_pct - 142.92).abs() < 0.05);
        assert_eq!(res.status, AlertStatus::Green);
    }

    #[test]
    fn lcr_severe_freeze_triggers_red_breach() {
        // +30% outflows, -5% HQLA (inflows reduced by 15% under 0.5x inflow scaling -> ~94% or less)
        let res = simulate_lcr_stress(97_235.56, 89_300.0, 21_264.66, 30.0, 5.0);
        assert!(res.lcr_pct < 100.0);
        assert_eq!(res.status, AlertStatus::Red);
    }

    #[test]
    fn lcr_inflow_75_percent_cap_enforced() {
        let res = simulate_lcr_stress(50.0, 100.0, 95.0, 0.0, 0.0);
        assert!((res.stressed_net_outflows_rm_m - 25.0).abs() < 0.01);
        assert!((res.lcr_pct - 200.0).abs() < 0.01);
    }

    #[test]
    fn irrbb_parallel_up_matches_bcbs_s1() {
        let res = simulate_irrbb_shock(200.0, 52_000.0);
        assert!((res.delta_nii_12m_rm_m - 1471.01).abs() < 0.05);
        assert!((res.delta_eve_pct_tier1 - (-6.84)).abs() < 0.02);
        assert_eq!(res.status, AlertStatus::Green);
    }

    #[test]
    fn irrbb_extreme_hike_triggers_15_pct_outlier() {
        let res = simulate_irrbb_shock(500.0, 52_000.0);
        assert!(res.delta_eve_pct_tier1 <= -15.0);
        assert_eq!(res.status, AlertStatus::Red);
    }

    #[test]
    fn nsfr_ratio_verified() {
        let nsfr = compute_nsfr_pct(350_800.0, 302_000.0);
        assert!((nsfr - 116.16).abs() < 0.05);
        assert_eq!(liquidity_alert(nsfr, 100.0, 110.0), AlertStatus::Green);
    }
}
