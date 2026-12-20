"""
05_export_excel_pack.py
Auto-generates an executive, print-ready 6-tab Non-Traded Risk Management Committee
Excel Reporting Pack (`outputs/Non_Traded_Risk_Management_Pack.xlsx`) from validated marts.
"""

from __future__ import annotations

from pathlib import Path
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parents[1]
PROC_DIR = ROOT / "data" / "processed"
OUT_DIR = ROOT / "outputs"
OUT_DIR.mkdir(parents=True, exist_ok=True)

NAVY = "1F3864"
SLATE = "D9E1F2"
GREEN_BG = "E2EFDA"
AMBER_BG = "FFF2CC"
RED_BG = "FCE4D6"
BORDER_GRAY = "BFBFBF"

THIN_SIDE = Side(border_style="thin", color=BORDER_GRAY)
CELL_BORDER = Border(left=THIN_SIDE, right=THIN_SIDE, top=THIN_SIDE, bottom=THIN_SIDE)


def style_header_row(ws, row_idx: int, ncols: int) -> None:
    fill = PatternFill("solid", fgColor=NAVY)
    font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    for c in range(1, ncols + 1):
        cell = ws.cell(row=row_idx, column=c)
        cell.fill = fill
        cell.font = font
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = CELL_BORDER
    ws.row_dimensions[row_idx].height = 24


def apply_status_fill(cell, val: str | None) -> None:
    if not val:
        return
    u = str(val).upper()
    if u in ("GREEN", "PASS"):
        cell.fill = PatternFill("solid", fgColor=GREEN_BG)
        cell.font = Font(name="Calibri", size=10, bold=True, color="375623")
    elif u in ("AMBER", "WARN"):
        cell.fill = PatternFill("solid", fgColor=AMBER_BG)
        cell.font = Font(name="Calibri", size=10, bold=True, color="7F6000")
    elif u in ("RED", "FAIL"):
        cell.fill = PatternFill("solid", fgColor=RED_BG)
        cell.font = Font(name="Calibri", size=10, bold=True, color="9C0006")


def autofit(ws, max_width: int = 44) -> None:
    for col in ws.columns:
        col_letter = get_column_letter(col[0].column)
        longest = 10
        for cell in col:
            if cell.value is not None:
                longest = max(longest, len(str(cell.value)) + 3)
        ws.column_dimensions[col_letter].width = min(longest, max_width)


def write_df_sheet(ws, title: str, subtitle: str, df: pd.DataFrame, status_col: str | None = None) -> None:
    ws["A1"] = title
    ws["A1"].font = Font(name="Calibri", size=14, bold=True, color=NAVY)
    ws["A2"] = subtitle
    ws["A2"].font = Font(name="Calibri", size=9, italic=True, color="595959")

    start_row = 4
    for col_idx, col_name in enumerate(df.columns, start=1):
        ws.cell(row=start_row, column=col_idx, value=col_name.replace("_", " ").title())
    style_header_row(ws, start_row, len(df.columns))

    for r_offset, row in enumerate(df.itertuples(index=False), start=1):
        r_idx = start_row + r_offset
        for c_idx, val in enumerate(row, start=1):
            cell = ws.cell(row=r_idx, column=c_idx, value=None if pd.isna(val) else val)
            cell.font = Font(name="Calibri", size=10)
            cell.border = CELL_BORDER
            col_key = df.columns[c_idx - 1]
            if isinstance(val, (int, float)) and not pd.isna(val):
                if "pct" in col_key or "floor" in col_key or "trigger" in col_key:
                    cell.number_format = "0.00"
                elif "rm_m" in col_key:
                    cell.number_format = "#,##0.00"
                elif "bps" in col_key:
                    cell.number_format = "+#,##0;-#,##0;0"
                cell.alignment = Alignment(horizontal="right", vertical="center")
            else:
                cell.alignment = Alignment(horizontal="left", vertical="center")
            if status_col and col_key == status_col:
                cell.alignment = Alignment(horizontal="center", vertical="center")
                apply_status_fill(cell, val)

    ws.views.sheetView[0].showGridLines = True
    ws.freeze_panes = "A5"
    autofit(ws)


def export_excel_pack() -> Path:
    liq_df = pd.read_csv(PROC_DIR / "mart_liquidity_summary.csv")
    gap_df = pd.read_csv(PROC_DIR / "mart_irrbb_repricing_gap.csv")
    scen_df = pd.read_csv(PROC_DIR / "mart_irrbb_scenarios.csv")
    dq_df = pd.read_csv(PROC_DIR / "dq_validation_log.csv")
    recon_df = pd.read_csv(PROC_DIR / "gl_reconciliation_detail.csv")

    wb = Workbook()

    # TAB 1: Executive Summary
    ws_exec = wb.active
    ws_exec.title = "Executive_Summary"
    report_date = str(liq_df["report_date"].iloc[0])

    ws_exec["A1"] = "NON-TRADED RISK MANAGEMENT COMMITTEE PACK (ILLUSTRATIVE)"
    ws_exec["A1"].font = Font(name="Calibri", size=15, bold=True, color=NAVY)
    ws_exec["A2"] = f"Reporting Cut-Off: {report_date} | Framework: BNM / Basel III (LCR, NSFR, IRRBB BCBS d368) | Auto-Generated via Python Pipeline"
    ws_exec["A2"].font = Font(name="Calibri", size=9.5, italic=True, color="595959")

    base_lcr = liq_df.loc[(liq_df["scenario_name"] == "Base Case") & (liq_df["component_name"] == "Headline LCR")].iloc[0]
    sev_lcr = liq_df.loc[(liq_df["scenario_name"].str.startswith("Severe")) & (liq_df["component_name"] == "Headline LCR")].iloc[0]
    base_nsfr = liq_df.loc[liq_df["component_name"] == "Headline NSFR"].iloc[0]
    worst_eve_row = scen_df.loc[scen_df["delta_eve_pct_tier1"].idxmin()]
    nii_up_row = scen_df.loc[scen_df["scenario_id"] == "S1"].iloc[0]
    dq_pass_rate = 100.0 * (dq_df["status"] == "PASS").sum() / len(dq_df)

    exec_rows = [
        ("Liquidity Coverage Ratio (LCR — Base)", f"{base_lcr['ratio_pct']:.2f}%", ">= 100.0% (Internal >= 115%)", base_lcr["alert_status"], "30-day acute liquidity stress buffer"),
        ("Liquidity Coverage Ratio (LCR — Severe Freeze)", f"{sev_lcr['ratio_pct']:.2f}%", ">= 100.0% (Internal >= 115%)", sev_lcr["alert_status"], "+30% outflows, -5% HQLA market haircut"),
        ("Net Stable Funding Ratio (NSFR — Base)", f"{base_nsfr['ratio_pct']:.2f}%", ">= 100.0% (Internal >= 110%)", base_nsfr["alert_status"], "1-year structural funding stability"),
        ("IRRBB Worst-Case Delta EVE (% Tier 1)", f"{worst_eve_row['delta_eve_pct_tier1']:+.2f}%", "> -15.0% BCBS Outlier Limit", worst_eve_row["alert_status"], f"Driven by {worst_eve_row['scenario_name']}"),
        ("IRRBB 12M Delta NII (+200 bps Parallel)", f"RM {nii_up_row['delta_nii_12m_rm_m']:+,.2f}m", "Earnings Sensitivity Monitor", "Green", "Reflects floating-rate asset sensitivity & sticky CASA betas"),
        ("Automated Data Validation Pass Rate", f"{dq_pass_rate:.1f}% ({int((dq_df['status']=='PASS').sum())}/{len(dq_df)})", "100% Clean (Zero Unresolved Fails)", "Amber" if dq_pass_rate < 100 else "Green", "Controlled anomalies quarantined; see DQ_Control_Log tab"),
    ]

    headers = ["Key Risk Metric", "Current Value", "Regulatory / Internal Threshold", "Status", "Management Commentary"]
    for c_idx, h in enumerate(headers, start=1):
        ws_exec.cell(row=4, column=c_idx, value=h)
    style_header_row(ws_exec, 4, len(headers))

    for idx, r in enumerate(exec_rows, start=5):
        for c_idx, val in enumerate(r, start=1):
            cell = ws_exec.cell(row=idx, column=c_idx, value=val)
            cell.font = Font(name="Calibri", size=10, bold=(c_idx in (1, 2)))
            cell.border = CELL_BORDER
            cell.alignment = Alignment(horizontal="center" if c_idx in (2, 4) else "left", vertical="center")
            if c_idx == 4:
                apply_status_fill(cell, val)

    ws_exec["A13"] = "Data Lineage Note: BNM OPR/MGS yield curve sourced from BNM OpenAPI/Benchmark; banking-book positions are calibrated illustrative data."
    ws_exec["A13"].font = Font(name="Calibri", size=9, italic=True, color="595959")
    autofit(ws_exec, max_width=58)

    # TAB 2-6
    write_df_sheet(wb.create_sheet("LCR_NSFR_Schedule"), "Basel III Liquidity Risk Schedule (LCR & NSFR)", "Includes Level 2 HQLA haircuts/caps, 75% inflow cap, and 3 stress scenarios (RM Million)", liq_df, status_col="alert_status")
    write_df_sheet(wb.create_sheet("IRRBB_Repricing_Gap"), "IRRBB Interest Rate Repricing Maturity Gap", "Banking-book assets and liabilities slotted into 8 repricing buckets (RM Million)", gap_df)
    write_df_sheet(wb.create_sheet("IRRBB_Scenarios"), "IRRBB 6-Scenario Shock Analysis (BCBS d368)", "Delta EVE (% Tier 1 Capital Outlier Test) & 12-Month Delta NII Sensitivity (RM Million)", scen_df, status_col="alert_status")
    write_df_sheet(wb.create_sheet("DQ_Control_Log"), "Data Validation, Reconciliation & Governance Control Log", "10 automated completeness, validity, regulatory, and GL reconciliation checks", dq_df, status_col="status")
    write_df_sheet(wb.create_sheet("GL_Reconciliation"), "GL-to-Subledger Product Reconciliation Detail", "Product-level comparison between General Ledger control totals and Sub-Ledger extract (RM Million)", recon_df)

    out_path = OUT_DIR / "Non_Traded_Risk_Management_Pack.xlsx"
    wb.save(out_path)
    print(f"[OK] Exported 6-tab formatted Management Pack -> {out_path}")
    return out_path


if __name__ == "__main__":
    export_excel_pack()
