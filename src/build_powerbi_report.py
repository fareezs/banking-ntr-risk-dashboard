"""
build_powerbi_report.py
Programmatically generates the complete 4-page executive Power BI Desktop report
(`outputs/Non_Traded_Risk_Dashboard.pbix`) by preserving the verified VertiPaq DataModel
(6 tables + _Measures DAX) from Fareez's base `.pbix` and building a clean, boardroom-ready
4-page `Report/Layout` JSON manifest.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[1]
BASE_PBIX = Path(r"C:\Users\faree\Documents\Banking_Risk_Liquidity_Dashboard Fareez.pbix")
OUT_PBIX = ROOT / "outputs" / "Non_Traded_Risk_Dashboard.pbix"

# Institutional banking palette
NAVY = "#0F2942"
GOLD = "#D99B00"
TEAL = "#0D9488"
STEEL = "#3B6E9C"
LIGHT_BLUE = "#93C5FD"
RED = "#B91C1C"
CANVAS_BG = "#F8FAFC"
BORDER = "#E2E8F0"
MUTED = "#64748B"


def _uid(seed: str) -> str:
    return hashlib.sha1(seed.encode("utf-8")).hexdigest()[:20]


def _lit(val: str) -> dict:
    return {"expr": {"Literal": {"Value": val}}}


def _solid(hex_color: str) -> dict:
    return {"solid": {"color": _lit(f"'{hex_color}'")}}


def _card_frame(title: str | None = None, show_border: bool = True, bg: str = "#FFFFFF") -> dict:
    vc = {
        "background": [{"properties": {"show": _lit("true"), "color": _solid(bg), "transparency": _lit("0D")}}],
        "border": [
            {
                "properties": {
                    "show": _lit("true" if show_border else "false"),
                    "color": _solid(BORDER),
                    "radius": _lit("8D"),
                }
            }
        ],
        "dropShadow": [{"properties": {"show": _lit("false")}}],
    }
    if title is not None:
        vc["title"] = [
            {
                "properties": {
                    "show": _lit("true"),
                    "text": _lit(f"'{title}'"),
                    "fontColor": _solid(NAVY),
                    "fontSize": _lit("11D"),
                    "bold": _lit("true"),
                }
            }
        ]
    else:
        vc["title"] = [{"properties": {"show": _lit("false")}}]
    return vc


def _wrap_vc(
    name: str,
    x: float,
    y: float,
    w: float,
    h: float,
    z: int,
    single_visual: dict,
    filters: list | None = None,
) -> dict:
    cfg = {
        "name": _uid(name),
        "layouts": [{"id": 0, "position": {"x": x, "y": y, "z": z, "width": w, "height": h, "tabOrder": z}}],
        "singleVisual": single_visual,
    }
    return {
        "x": x,
        "y": y,
        "z": z,
        "width": w,
        "height": h,
        "config": json.dumps(cfg, separators=(",", ":")),
        "filters": json.dumps(filters or [], separators=(",", ":")),
    }


def _header_banner(page_id: str, title: str, subtitle: str) -> list[dict]:
    """Navy header bar + gold accent underline + crisp white title textbox."""
    rect_navy = _wrap_vc(
        f"{page_id}_hdr_bg",
        0,
        0,
        1280,
        68,
        10,
        {
            "visualType": "shape",
            "drillFilterOtherVisuals": True,
            "objects": {
                "shape": [{"properties": {"tileShape": _lit("'rectangle'")}}],
                "fill": [{"properties": {"show": _lit("true"), "fillColor": _solid(NAVY)}}],
                "outline": [{"properties": {"show": _lit("false")}}],
            },
            "vcObjects": {"background": [{"properties": {"show": _lit("false")}}]},
        },
    )
    rect_gold = _wrap_vc(
        f"{page_id}_hdr_gold",
        0,
        68,
        1280,
        4,
        11,
        {
            "visualType": "shape",
            "drillFilterOtherVisuals": True,
            "objects": {
                "shape": [{"properties": {"tileShape": _lit("'rectangle'")}}],
                "fill": [{"properties": {"show": _lit("true"), "fillColor": _solid(GOLD)}}],
                "outline": [{"properties": {"show": _lit("false")}}],
            },
            "vcObjects": {"background": [{"properties": {"show": _lit("false")}}]},
        },
    )
    tb = _wrap_vc(
        f"{page_id}_hdr_txt",
        20,
        8,
        920,
        56,
        12,
        {
            "visualType": "textbox",
            "drillFilterOtherVisuals": True,
            "objects": {
                "general": [
                    {
                        "properties": {
                            "paragraphs": [
                                {
                                    "textRuns": [
                                        {
                                            "value": title,
                                            "textStyle": {
                                                "fontWeight": "bold",
                                                "fontSize": "16pt",
                                                "color": "#FFFFFF",
                                            },
                                        }
                                    ]
                                },
                                {
                                    "textRuns": [
                                        {
                                            "value": subtitle,
                                            "textStyle": {
                                                "fontSize": "9.5pt",
                                                "color": "#CBD5E1",
                                            },
                                        }
                                    ]
                                },
                            ]
                        }
                    }
                ]
            },
            "vcObjects": {"background": [{"properties": {"show": _lit("false")}}]},
        },
    )
    return [rect_navy, rect_gold, tb]


def _footer_textbox(page_id: str, text: str) -> dict:
    return _wrap_vc(
        f"{page_id}_footer",
        16,
        692,
        1248,
        24,
        90,
        {
            "visualType": "textbox",
            "drillFilterOtherVisuals": True,
            "objects": {
                "general": [
                    {
                        "properties": {
                            "paragraphs": [
                                {
                                    "textRuns": [
                                        {
                                            "value": text,
                                            "textStyle": {
                                                "fontStyle": "italic",
                                                "fontSize": "8.5pt",
                                                "color": MUTED,
                                            },
                                        }
                                    ]
                                }
                            ]
                        }
                    }
                ]
            },
            "vcObjects": {"background": [{"properties": {"show": _lit("false")}}]},
        },
    )


def _kpi_card(
    name: str,
    x: float,
    y: float,
    w: float,
    h: float,
    z: int,
    measure_name: str,
    title: str,
    color_measure: str | None = None,
    static_color: str = NAVY,
) -> dict:
    qref = f"_Measures.{measure_name}"
    label_props: dict = {
        "fontSize": _lit("26D"),
        "bold": _lit("true"),
        "labelDisplayUnits": _lit("1D"),  # None (exact numbers)
    }
    if color_measure:
        label_props["color"] = {
            "solid": {
                "color": {
                    "expr": {
                        "Measure": {
                            "Expression": {"SourceRef": {"Entity": "_Measures"}},
                            "Property": color_measure,
                        }
                    }
                }
            }
        }
    else:
        label_props["color"] = _solid(static_color)

    sv = {
        "visualType": "card",
        "projections": {"Values": [{"queryRef": qref}]},
        "prototypeQuery": {
            "Version": 2,
            "From": [{"Name": "m", "Entity": "_Measures", "Type": 0}],
            "Select": [
                {
                    "Measure": {"Expression": {"SourceRef": {"Source": "m"}}, "Property": measure_name},
                    "Name": qref,
                    "NativeReferenceName": measure_name,
                }
            ],
        },
        "drillFilterOtherVisuals": True,
        "objects": {
            "labels": [{"properties": label_props}],
            "categoryLabels": [{"properties": {"show": _lit("false")}}],
        },
        "vcObjects": _card_frame(title=title),
    }
    return _wrap_vc(name, x, y, w, h, z, sv)


def _cat_filter(name: str, entity: str, prop: str, values: list[str], exclude: bool = False) -> dict:
    in_cond = {
        "In": {
            "Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": "t"}}, "Property": prop}}],
            "Values": [[{"Literal": {"Value": f"'{v}'"}}] for v in values],
        }
    }
    cond = {"Not": {"Expression": in_cond}} if exclude else in_cond
    return {
        "name": _uid(name),
        "expression": {"Column": {"Expression": {"SourceRef": {"Entity": entity}}, "Property": prop}},
        "filter": {
            "Version": 2,
            "From": [{"Name": "t", "Entity": entity, "Type": 0}],
            "Where": [{"Condition": cond}],
        },
        "type": "Categorical",
        "howCreated": 0,
    }


def _const_line(line_id: str, display: str, val: float, color: str, style: str = "dashed") -> dict:
    return {
        "properties": {
            "show": _lit("true"),
            "displayName": _lit(f"'{display}'"),
            "value": _lit(f"{val}D"),
            "color": _solid(color),
            "style": _lit(f"'{style}'"),
            "dataLabelShow": _lit("true"),
            "dataLabelColor": _solid(color),
            "dataLabelText": _lit("'NameAndValue'"),
        },
        "selector": {"id": line_id},
    }


def _col_select(alias: str, entity: str, prop: str, func: int | None = None, display: str | None = None) -> tuple[str, dict]:
    col_expr = {"Column": {"Expression": {"SourceRef": {"Source": alias}}, "Property": prop}}
    if func is None:
        qref = f"{entity}.{prop}"
        return qref, {"Column": col_expr["Column"], "Name": qref, "NativeReferenceName": display or prop}
    fn_names = {0: "Sum", 1: "Avg", 3: "Min", 4: "Max"}
    fn = fn_names[func]
    qref = f"{fn}({entity}.{prop})"
    return qref, {
        "Aggregation": {"Expression": col_expr, "Function": func},
        "Name": qref,
        "NativeReferenceName": display or prop,
    }


def _table_visual(
    name: str,
    x: float,
    y: float,
    w: float,
    h: float,
    z: int,
    title: str,
    entity: str,
    columns: list[tuple[str, str]],
    filters: list | None = None,
) -> dict:
    """columns: list of (property_name, display_header)."""
    projections = []
    selects = []
    for prop, hdr in columns:
        qref, sel = _col_select("t", entity, prop, func=None, display=hdr)
        projections.append({"queryRef": qref})
        selects.append(sel)

    sv = {
        "visualType": "tableEx",
        "projections": {"Values": projections},
        "prototypeQuery": {
            "Version": 2,
            "From": [{"Name": "t", "Entity": entity, "Type": 0}],
            "Select": selects,
        },
        "drillFilterOtherVisuals": True,
        "objects": {
            "columnHeaders": [
                {
                    "properties": {
                        "fontColor": _solid("#FFFFFF"),
                        "backColor": _solid(NAVY),
                        "bold": _lit("true"),
                        "fontSize": _lit("9.5D"),
                    }
                }
            ],
            "values": [{"properties": {"fontSize": _lit("9D")}}],
            "total": [{"properties": {"totals": _lit("false")}}],
        },
        "vcObjects": _card_frame(title=title),
    }
    return _wrap_vc(name, x, y, w, h, z, sv, filters=filters)


def build_page_1() -> dict:
    visuals = _header_banner(
        "p1",
        "NON-TRADED RISK — ALCO EXECUTIVE SNAPSHOT",
        "Basel III Liquidity (LCR & NSFR) · BCBS d368 IRRBB (ΔEVE & ΔNII) · Data Controls | Cut-off: 30 Sep 2026 | BNM OPR: 2.75%",
    )

    # Top-right Scenario Slicer (inside header area / cleanly styled)
    q_scen, sel_scen = _col_select("m", "mart_liquidity_summary", "scenario_name")
    slicer = _wrap_vc(
        "p1_slicer",
        960,
        10,
        304,
        52,
        20,
        {
            "visualType": "slicer",
            "projections": {"Values": [{"queryRef": q_scen, "active": True}]},
            "prototypeQuery": {
                "Version": 2,
                "From": [{"Name": "m", "Entity": "mart_liquidity_summary", "Type": 0}],
                "Select": [sel_scen],
            },
            "drillFilterOtherVisuals": True,
            "objects": {
                "data": [{"properties": {"mode": _lit("'Dropdown'")}}],
                "selection": [{"properties": {"singleSelect": _lit("true")}}],
                "header": [{"properties": {"show": _lit("false")}}],
            },
            "vcObjects": _card_frame(title=None, show_border=False, bg="#FFFFFF"),
        },
    )
    visuals.append(slicer)

    # Row of 5 KPI Cards (y=86, h=110)
    kpi_specs = [
        ("p1_kpi_lcr", "Headline LCR (%)", "Headline LCR (%) — Active Scenario", "LCR Alert Color", NAVY),
        ("p1_kpi_nsfr", "Headline NSFR (%)", "Headline NSFR (%) — Base Case", None, TEAL),
        ("p1_kpi_eve", "Worst Delta EVE (% Tier 1)", "Worst ΔEVE (% Tier 1 vs -15% Limit)", None, NAVY),
        ("p1_kpi_nii", "Delta NII +200bps (RM m)", "12M ΔNII (+200 bps, RM m)", None, "#15803D"),
        ("p1_kpi_dq", "DQ Pass Rate (%)", "Automated DQ Control Pass Rate (%)", None, "#B45309"),
    ]
    card_w = 236
    gap_x = 16
    start_x = 18
    for idx, (cid, meas, ttl, cmeas, scol) in enumerate(kpi_specs):
        visuals.append(_kpi_card(cid, start_x + idx * (card_w + gap_x), 86, card_w, 110, 21 + idx, meas, ttl, cmeas, scol))

    # Bottom-Left: Line Chart — Maybank Group Verified LCR & NSFR Trend (Q4 2024 – Q3 2026)
    q_qtr, sel_qtr = _col_select("p", "pillar3_benchmark_template", "report_quarter")
    q_lcr, sel_lcr = _col_select("p", "pillar3_benchmark_template", "lcr_pct", func=1, display="Group LCR (%)")
    q_nsfr, sel_nsfr = _col_select("p", "pillar3_benchmark_template", "nsfr_pct", func=1, display="Group NSFR (%)")
    mb_line = _wrap_vc(
        "p1_mb_trend",
        18,
        212,
        710,
        468,
        30,
        {
            "visualType": "lineChart",
            "projections": {
                "Category": [{"queryRef": q_qtr, "active": True}],
                "Y": [{"queryRef": q_lcr}, {"queryRef": q_nsfr}],
            },
            "prototypeQuery": {
                "Version": 2,
                "From": [{"Name": "p", "Entity": "pillar3_benchmark_template", "Type": 0}],
                "Select": [sel_qtr, sel_lcr, sel_nsfr],
            },
            "drillFilterOtherVisuals": True,
            "objects": {
                "valueAxis": [{"properties": {"start": _lit("90D"), "end": _lit("152D"), "showAxisTitle": _lit("false")}}],
                "categoryAxis": [{"properties": {"showAxisTitle": _lit("false")}}],
                "labels": [{"properties": {"show": _lit("true"), "fontSize": _lit("9D")}}],
                "lineStyles": [{"properties": {"showMarker": _lit("true"), "strokeWidth": _lit("3D")}}],
                "dataPoint": [
                    {"properties": {"fill": _solid(NAVY)}, "selector": {"metadata": q_lcr}},
                    {"properties": {"fill": _solid(TEAL)}, "selector": {"metadata": q_nsfr}},
                ],
                "y1AxisReferenceLine": [
                    _const_line("bnm_floor", "BNM Floor", 100.0, RED, "dashed"),
                    _const_line("int_trig", "Internal Trigger", 115.0, GOLD, "dotted"),
                ],
            },
            "vcObjects": _card_frame(title="Maybank Group Verified Quarterly LCR & NSFR Trend (Q4 2024 – Q3 2026)"),
        },
        filters=[_cat_filter("f_mb", "pillar3_benchmark_template", "bank_name", ["Maybank Group"])],
    )
    visuals.append(mb_line)

    # Bottom-Right: Clustered Bar Chart — Malaysian Peer & System LCR Benchmark (Q4 2025 apples-to-apples)
    q_bank, sel_bank = _col_select("p", "pillar3_benchmark_template", "bank_name")
    q_plcr, sel_plcr = _col_select("p", "pillar3_benchmark_template", "lcr_pct", func=1, display="LCR (%)")
    peer_bar = _wrap_vc(
        "p1_peer_bar",
        744,
        212,
        518,
        468,
        31,
        {
            "visualType": "clusteredBarChart",
            "projections": {
                "Category": [{"queryRef": q_bank, "active": True}],
                "Y": [{"queryRef": q_plcr}],
            },
            "prototypeQuery": {
                "Version": 2,
                "From": [{"Name": "p", "Entity": "pillar3_benchmark_template", "Type": 0}],
                "Select": [sel_bank, sel_plcr],
                "OrderBy": [{"Direction": 2, "Expression": sel_plcr["Aggregation"]}],
            },
            "drillFilterOtherVisuals": True,
            "objects": {
                "labels": [{"properties": {"show": _lit("true"), "fontSize": _lit("9.5D")}}],
                "dataPoint": [{"properties": {"fill": _solid(STEEL)}}],
                "valueAxis": [{"properties": {"start": _lit("0D"), "end": _lit("175D"), "showAxisTitle": _lit("false")}}],
                "categoryAxis": [{"properties": {"showAxisTitle": _lit("false")}}],
                "xAxisReferenceLine": [_const_line("peer_floor", "BNM 100% Floor", 100.0, RED, "dashed")],
            },
            "vcObjects": _card_frame(title="Malaysian Peers & BNM Banking System LCR (Q4 2025 Verified)"),
        },
        filters=[_cat_filter("f_q425", "pillar3_benchmark_template", "report_quarter", ["Q4 2025"])],
    )
    visuals.append(peer_bar)

    visuals.append(
        _footer_textbox(
            "p1",
            "Data Lineage: BNM OPR (2.75%) & Pillar 3 ratios (Maybank, CIMB, Public Bank, RHB, BNM) are verified public disclosures; stress/IRRBB/DQ KPIs use a calibrated illustrative sub-ledger (3,945 accounts).",
        )
    )

    return {
        "id": 0,
        "name": _uid("page_alco_exec"),
        "displayName": "ALCO Executive Snapshot",
        "filters": "[]",
        "ordinal": 0,
        "visualContainers": visuals,
        "config": json.dumps(
            {"objects": {"background": [{"properties": {"color": _solid(CANVAS_BG), "transparency": _lit("0D")}}]}},
            separators=(",", ":"),
        ),
        "displayOption": 1,
        "width": 1280,
        "height": 720,
    }


def build_page_2() -> dict:
    visuals = _header_banner(
        "p2",
        "LIQUIDITY RISK DEEP DIVE — BASEL III LCR STRESS & NSFR PROFILE",
        "30-Day LCR Stress Testing (Level 2 Haircuts, 40%/15% HQLA Caps, 75% Inflow Cap) & 1-Year Structural Funding (ASF / RSF)",
    )

    # Top-Left: Clustered Column Chart — LCR across 3 Stress Scenarios
    q_s, sel_s = _col_select("l", "mart_liquidity_summary", "scenario_name")
    q_r, sel_r = _col_select("l", "mart_liquidity_summary", "ratio_pct", func=4, display="Headline LCR (%)")
    lcr_col = _wrap_vc(
        "p2_lcr_stress",
        18,
        88,
        590,
        305,
        20,
        {
            "visualType": "clusteredColumnChart",
            "projections": {"Category": [{"queryRef": q_s, "active": True}], "Y": [{"queryRef": q_r}]},
            "prototypeQuery": {
                "Version": 2,
                "From": [{"Name": "l", "Entity": "mart_liquidity_summary", "Type": 0}],
                "Select": [sel_s, sel_r],
                "OrderBy": [{"Direction": 2, "Expression": sel_r["Aggregation"]}],
            },
            "drillFilterOtherVisuals": True,
            "objects": {
                "labels": [{"properties": {"show": _lit("true"), "fontSize": _lit("10D")}}],
                "dataPoint": [{"properties": {"fill": _solid(NAVY)}}],
                "valueAxis": [{"properties": {"start": _lit("0D"), "end": _lit("170D"), "showAxisTitle": _lit("false")}}],
                "categoryAxis": [{"properties": {"showAxisTitle": _lit("false")}}],
                "y1AxisReferenceLine": [
                    _const_line("lcr_floor", "BNM Floor", 100.0, RED, "dashed"),
                    _const_line("lcr_trig", "Internal Trigger", 115.0, GOLD, "dotted"),
                ],
            },
            "vcObjects": _card_frame(title="30-Day LCR Under Liquidity Stress Scenarios (%)"),
        },
        filters=[_cat_filter("f_lcr_head", "mart_liquidity_summary", "component_name", ["Headline LCR"])],
    )
    visuals.append(lcr_col)

    # Top-Right: Clustered Bar Chart — NSFR ASF vs RSF by Product
    q_c, sel_c = _col_select("l", "mart_liquidity_summary", "component_name")
    q_w, sel_w = _col_select("l", "mart_liquidity_summary", "weighted_rm_m", func=0, display="Weighted Balance (RM m)")
    nsfr_bar = _wrap_vc(
        "p2_nsfr_bar",
        624,
        88,
        638,
        305,
        21,
        {
            "visualType": "clusteredBarChart",
            "projections": {"Category": [{"queryRef": q_c, "active": True}], "Y": [{"queryRef": q_w}]},
            "prototypeQuery": {
                "Version": 2,
                "From": [{"Name": "l", "Entity": "mart_liquidity_summary", "Type": 0}],
                "Select": [sel_c, sel_w],
                "OrderBy": [{"Direction": 2, "Expression": sel_w["Aggregation"]}],
            },
            "drillFilterOtherVisuals": True,
            "objects": {
                "labels": [{"properties": {"show": _lit("true"), "fontSize": _lit("8.5D")}}],
                "dataPoint": [{"properties": {"fill": _solid(TEAL)}}],
                "categoryAxis": [{"properties": {"showAxisTitle": _lit("false")}}],
                "valueAxis": [{"properties": {"showAxisTitle": _lit("false")}}],
            },
            "vcObjects": _card_frame(title="NSFR Structural Funding Drivers — Weighted ASF & RSF by Product (RM m)"),
        },
        filters=[
            _cat_filter("f_nsfr_grp", "mart_liquidity_summary", "metric_group", ["NSFR"]),
            _cat_filter(
                "f_nsfr_ex",
                "mart_liquidity_summary",
                "component_name",
                ["Headline NSFR", "Total Available Stable Funding (ASF)", "Total Required Stable Funding (RSF)"],
                exclude=True,
            ),
        ],
    )
    visuals.append(nsfr_bar)

    # Bottom Table: Full LCR Component Schedule
    lcr_tbl = _table_visual(
        "p2_lcr_tbl",
        18,
        408,
        1244,
        274,
        22,
        "Basel III 30-Day LCR Component Schedule Across Stress Scenarios (RM Million)",
        "mart_liquidity_summary",
        [
            ("scenario_name", "Stress Scenario"),
            ("component_name", "LCR Component"),
            ("gross_rm_m", "Gross / Numerator (RM m)"),
            ("weighted_rm_m", "Weighted / Denominator (RM m)"),
            ("ratio_pct", "Ratio (%)"),
            ("alert_status", "Alert Status"),
        ],
        filters=[_cat_filter("f_lcr_tbl", "mart_liquidity_summary", "metric_group", ["LCR"])],
    )
    visuals.append(lcr_tbl)

    visuals.append(
        _footer_textbox(
            "p2",
            "Key Insight: Severe Wholesale Freeze (+30% outflows, -5% HQLA haircut) pushes LCR to 92.24% (Red breach below 100% BNM floor), triggering ALCO contingency funding action.",
        )
    )

    return {
        "id": 1,
        "name": _uid("page_liq_deep"),
        "displayName": "Liquidity Deep Dive",
        "filters": "[]",
        "ordinal": 1,
        "visualContainers": visuals,
        "config": json.dumps(
            {"objects": {"background": [{"properties": {"color": _solid(CANVAS_BG), "transparency": _lit("0D")}}]}},
            separators=(",", ":"),
        ),
        "displayOption": 1,
        "width": 1280,
        "height": 720,
    }


def build_page_3() -> dict:
    visuals = _header_banner(
        "p3",
        "IRRBB SENSITIVITY & REPRICING GAP (BCBS d368)",
        "8-Bucket Repricing Maturity Gap · 6 Standard Interest Rate Shock Scenarios · ΔEVE (% Tier 1 vs -15% Outlier Limit) & 12M ΔNII",
    )

    # Left: Line & Clustered Column Combo Chart — 8-Bucket Repricing Maturity Gap
    q_b, sel_b = _col_select("g", "mart_irrbb_repricing_gap", "time_bucket")
    q_a, sel_a = _col_select("g", "mart_irrbb_repricing_gap", "assets_rm_m", func=0, display="Assets (RM m)")
    q_l, sel_l = _col_select("g", "mart_irrbb_repricing_gap", "liabilities_rm_m", func=0, display="Liabilities (RM m)")
    q_cg, sel_cg = _col_select("g", "mart_irrbb_repricing_gap", "cumulative_gap_rm_m", func=0, display="Cumulative Gap (RM m)")
    gap_combo = _wrap_vc(
        "p3_gap_combo",
        18,
        88,
        628,
        594,
        20,
        {
            "visualType": "lineClusteredColumnComboChart",
            "projections": {
                "Category": [{"queryRef": q_b, "active": True}],
                "Y": [{"queryRef": q_a}, {"queryRef": q_l}],
                "Y2": [{"queryRef": q_cg}],
            },
            "prototypeQuery": {
                "Version": 2,
                "From": [{"Name": "g", "Entity": "mart_irrbb_repricing_gap", "Type": 0}],
                "Select": [sel_b, sel_a, sel_l, sel_cg],
            },
            "drillFilterOtherVisuals": True,
            "objects": {
                "dataPoint": [
                    {"properties": {"fill": _solid(NAVY)}, "selector": {"metadata": q_a}},
                    {"properties": {"fill": _solid(LIGHT_BLUE)}, "selector": {"metadata": q_l}},
                    {"properties": {"fill": _solid(GOLD)}, "selector": {"metadata": q_cg}},
                ],
                "lineStyles": [{"properties": {"showMarker": _lit("true"), "strokeWidth": _lit("3D")}}],
                "categoryAxis": [{"properties": {"showAxisTitle": _lit("false")}}],
            },
            "vcObjects": _card_frame(title="8-Bucket Interest Rate Repricing Maturity Gap (Assets vs Liabilities + Cumulative Gap)"),
        },
    )
    visuals.append(gap_combo)

    # Top-Right: Clustered Bar Chart — Delta EVE (% Tier 1) vs -15% Limit
    q_sn, sel_sn = _col_select("s", "mart_irrbb_scenarios", "scenario_name")
    q_eve, sel_eve = _col_select("s", "mart_irrbb_scenarios", "delta_eve_pct_tier1", func=0, display="ΔEVE (% Tier 1)")
    eve_bar = _wrap_vc(
        "p3_eve_bar",
        662,
        88,
        600,
        300,
        21,
        {
            "visualType": "clusteredBarChart",
            "projections": {"Category": [{"queryRef": q_sn, "active": True}], "Y": [{"queryRef": q_eve}]},
            "prototypeQuery": {
                "Version": 2,
                "From": [{"Name": "s", "Entity": "mart_irrbb_scenarios", "Type": 0}],
                "Select": [sel_sn, sel_eve],
                "OrderBy": [{"Direction": 1, "Expression": sel_eve["Aggregation"]}],
            },
            "drillFilterOtherVisuals": True,
            "objects": {
                "labels": [{"properties": {"show": _lit("true"), "fontSize": _lit("9D")}}],
                "dataPoint": [{"properties": {"fill": _solid(STEEL)}}],
                "valueAxis": [{"properties": {"start": _lit("-18D"), "end": _lit("12D"), "showAxisTitle": _lit("false")}}],
                "categoryAxis": [{"properties": {"showAxisTitle": _lit("false")}}],
                "xAxisReferenceLine": [_const_line("eve_lim", "BCBS -15% Limit", -15.0, RED, "dashed")],
            },
            "vcObjects": _card_frame(title="ΔEVE (% of Tier 1 Capital) Across 6 BCBS d368 Shocks vs. -15% Limit"),
        },
    )
    visuals.append(eve_bar)

    # Bottom-Right: Table — 6-Scenario Summary (Delta EVE & 12M Delta NII)
    irrbb_tbl = _table_visual(
        "p3_irrbb_tbl",
        662,
        402,
        600,
        280,
        22,
        "BCBS d368 6-Scenario Shock Summary (ΔEVE & 12-Month ΔNII)",
        "mart_irrbb_scenarios",
        [
            ("scenario_id", "ID"),
            ("scenario_name", "Shock Scenario"),
            ("delta_eve_rm_m", "ΔEVE (RM m)"),
            ("delta_eve_pct_tier1", "ΔEVE (% T1)"),
            ("delta_nii_12m_rm_m", "12M ΔNII (RM m)"),
            ("alert_status", "Status"),
        ],
    )
    visuals.append(irrbb_tbl)

    visuals.append(
        _footer_textbox(
            "p3",
            "ALCO Trade-Off: Short-term asset sensitivity (+RM 28.1bn 0-12M gap) boosts 12M NII (+RM 1,471m on +200bps), while long fixed assets lower EVE (-6.84% of Tier 1, well inside -15% limit).",
        )
    )

    return {
        "id": 2,
        "name": _uid("page_irrbb"),
        "displayName": "IRRBB Sensitivity & Repricing Gap",
        "filters": "[]",
        "ordinal": 2,
        "visualContainers": visuals,
        "config": json.dumps(
            {"objects": {"background": [{"properties": {"color": _solid(CANVAS_BG), "transparency": _lit("0D")}}]}},
            separators=(",", ":"),
        ),
        "displayOption": 1,
        "width": 1280,
        "height": 720,
    }


def build_page_4() -> dict:
    visuals = _header_banner(
        "p4",
        "DATA QUALITY & GL-TO-SUBLEDGER RECONCILIATION CONTROLS",
        "Pre-Calculation Data Governance Gate · 10 Automated Controls (DQ-01 to DQ-10) · Exception Quarantine & ±RM 0.01m GL Tolerance",
    )

    # Top 3 Governance KPI Cards
    visuals.append(_kpi_card("p4_kpi_dq", 18, 86, 404, 102, 20, "DQ Pass Rate (%)", "Automated DQ Check Pass Rate (%)", None, "#B45309"))
    visuals.append(_kpi_card("p4_kpi_brk", 438, 86, 404, 102, 21, "GL Breaks Count", "Product Lines with GL Recon Breaks", None, RED))
    visuals.append(_kpi_card("p4_kpi_var", 858, 86, 404, 102, 22, "Total GL Abs Variance (RM m)", "Total Absolute GL Variance (RM m)", None, NAVY))

    # Bottom-Left: DQ Validation Audit Log Table
    dq_tbl = _table_visual(
        "p4_dq_tbl",
        18,
        204,
        662,
        478,
        23,
        "Automated Data Validation Control Log (DQ-01 to DQ-10)",
        "dq_validation_log",
        [
            ("check_id", "ID"),
            ("check_name", "Control Check"),
            ("dimension", "Dimension"),
            ("records_failed", "Failed"),
            ("status", "Status"),
            ("details", "Audit Details"),
        ],
    )
    visuals.append(dq_tbl)

    # Bottom-Right: GL-to-Subledger Reconciliation Table
    recon_tbl = _table_visual(
        "p4_recon_tbl",
        696,
        204,
        566,
        478,
        24,
        "GL-to-Subledger Product Reconciliation (Tolerance ±RM 0.01m)",
        "gl_reconciliation_detail",
        [
            ("side", "Side"),
            ("product_type", "Product Line"),
            ("gl_balance_rm_m", "GL (RM m)"),
            ("subledger_rm_m", "Sub-Ledger (RM m)"),
            ("variance_rm_m", "Variance (RM m)"),
        ],
    )
    visuals.append(recon_tbl)

    visuals.append(
        _footer_textbox(
            "p4",
            "Governance Proof: 5 corrupted accounts (null repricing dates, negative balance, unmapped facility, invalid maturity) were automatically quarantined before LCR/NSFR/IRRBB calculation, and the RM -12.50m Wholesale GL break was isolated.",
        )
    )

    return {
        "id": 3,
        "name": _uid("page_dq_gl"),
        "displayName": "Data Quality & GL Controls",
        "filters": "[]",
        "ordinal": 3,
        "visualContainers": visuals,
        "config": json.dumps(
            {"objects": {"background": [{"properties": {"color": _solid(CANVAS_BG), "transparency": _lit("0D")}}]}},
            separators=(",", ":"),
        ),
        "displayOption": 1,
        "width": 1280,
        "height": 720,
    }


def build_pbix() -> Path:
    assert BASE_PBIX.exists(), f"Base PBIX not found: {BASE_PBIX}"
    OUT_PBIX.parent.mkdir(parents=True, exist_ok=True)

    with zipfile.ZipFile(BASE_PBIX, "r") as zin:
        base_layout = json.loads(zin.read("Report/Layout").decode("utf-16-le"))
        content_types = zin.read("[Content_Types].xml").decode("utf-8")

        # Replace sections with our complete 4-page executive layout
        base_layout["sections"] = [
            build_page_1(),
            build_page_2(),
            build_page_3(),
            build_page_4(),
        ]
        new_layout_bytes = json.dumps(base_layout, separators=(",", ":")).encode("utf-16-le")

        # Remove SecurityBindings override from [Content_Types].xml so OPC package is valid
        new_ct = content_types.replace('<Override PartName="/SecurityBindings" ContentType="" />', "")

        with zipfile.ZipFile(OUT_PBIX, "w", compression=zipfile.ZIP_DEFLATED) as zout:
            for item in zin.infolist():
                if item.filename == "SecurityBindings":
                    continue
                elif item.filename == "Report/Layout":
                    zout.writestr(item, new_layout_bytes)
                elif item.filename == "[Content_Types].xml":
                    zout.writestr(item, new_ct.encode("utf-8"))
                else:
                    zout.writestr(item, zin.read(item.filename))

    print(f"[OK] Built complete 4-page Power BI Dashboard -> {OUT_PBIX} ({OUT_PBIX.stat().st_size:,} bytes)")
    return OUT_PBIX


if __name__ == "__main__":
    build_pbix()
