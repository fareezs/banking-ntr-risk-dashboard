"""
web_dashboard.py
Generates the production-grade, Cloudflare-Pages-ready Landing Page & Live ALCO
Executive Workbench (`index.html` and `outputs/Non_Traded_Risk_Interactive_Dashboard.html`)
from verified pipeline CSV outputs.

Design principles:
  - Executive institutional fintech aesthetic (Light + Dark mode).
  - Strict >=13px typographic floor (zero micro-fonts, zero scattered text).
  - All 10 high-craft transitions integrated organically into real NTR workflows:
      1) Dark mode wipe      6) Toast stack
      2) Number odometer     7) Swipe actions
      3) Text decode         8) Checkmark draw
      4) Drag lift           9) Carousel depth
      5) Avatar fan-out     10) Delete collapse
"""

from __future__ import annotations

import json
from pathlib import Path
import pandas as pd


def _clean_records(frame: pd.DataFrame) -> list[dict]:
    return json.loads(frame.to_json(orient="records"))


def render_dashboard_html(
    curve: pd.DataFrame,
    p3: pd.DataFrame,
    liq: pd.DataFrame,
    gap: pd.DataFrame,
    scen: pd.DataFrame,
    dq: pd.DataFrame,
    recon: pd.DataFrame,
    ex: pd.DataFrame,
    excel_href: str = "outputs/Non_Traded_Risk_Management_Pack.xlsx",
) -> str:
    """Build the complete self-contained HTML string with embedded verified data."""
    payload = {
        "meta": {
            "report_date": str(liq["report_date"].iloc[0]),
            "curve_date": str(curve["curve_date"].iloc[0]),
            "opr_pct": float(curve["opr_pct"].iloc[0]),
            "curve_source": str(curve["data_source"].iloc[0]),
        },
        "curve": _clean_records(curve),
        "pillar3": _clean_records(p3),
        "liquidity": _clean_records(liq),
        "gap": _clean_records(gap),
        "scenarios": _clean_records(scen),
        "dq": _clean_records(dq),
        "recon": _clean_records(recon),
        "exceptions": _clean_records(ex),
    }
    data_json = json.dumps(payload).replace("</", "<\\/")

    template = r"""<!DOCTYPE html>
<html lang="en" data-theme="light">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Non-Traded Risk Command — Basel III Liquidity &amp; IRRBB Executive Dashboard</title>
  <meta name="description" content="Institutional Non-Traded Risk analytics platform covering Basel III LCR &amp; NSFR stress testing, BCBS d368 IRRBB (Delta EVE &amp; 12M Delta NII), Malaysian D-SIB Pillar 3 benchmarks, and automated GL reconciliation controls." />
  <meta property="og:title" content="Non-Traded Risk Command — Basel III LCR, NSFR &amp; IRRBB" />
  <meta property="og:description" content="Live ALCO risk workbench powered by verified Bank Negara Malaysia OPR, Malaysian bank Pillar 3 disclosures, and automated Basel III stress engines." />
  <meta property="og:type" content="website" />
  <link rel="icon" type="image/svg+xml" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' rx='16' fill='%230B1F33'/%3E%3Cpath d='M16 44V26l10 8 12-16 10 9v17H16z' fill='%23EAB308'/%3E%3Ccircle cx='38' cy='18' r='4' fill='%2334D399'/%3E%3C/svg%3E" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@500;600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet" />
  <style>
    /* =====================================================================
       DESIGN TOKENS — Institutional Clarity, Strict >=13px Typography Floor
       ===================================================================== */
    :root {
      --bg: #F6F8FB;
      --bg-subtle: #EEF2F7;
      --surface: #FFFFFF;
      --surface-elevated: #FFFFFF;
      --surface-muted: #F1F5F9;
      --border: #E2E8F0;
      --border-strong: #CBD5E1;

      --ink: #0B1F33;
      --ink-secondary: #334155;
      --ink-muted: #52637A;

      --navy: #0B1F33;
      --navy-soft: #163756;
      --gold: #C98A00;
      --gold-bright: #EAB308;
      --gold-soft: rgba(201, 138, 0, 0.11);
      --teal: #0F766E;
      --teal-soft: rgba(15, 118, 110, 0.11);
      --steel: #2563EB;
      --steel-soft: rgba(37, 99, 235, 0.10);

      --green: #15803D;
      --green-bg: #DCFCE7;
      --amber: #B45309;
      --amber-bg: #FEF3C7;
      --red: #B91C1C;
      --red-bg: #FEE2E2;

      --shadow-xs: 0 1px 2px rgba(11, 31, 51, 0.05);
      --shadow-sm: 0 4px 14px -4px rgba(11, 31, 51, 0.08);
      --shadow-md: 0 12px 30px -10px rgba(11, 31, 51, 0.12);
      --shadow-lift: 0 28px 54px -14px rgba(11, 31, 51, 0.26);

      --hero-glow: radial-gradient(900px 460px at 82% 8%, rgba(201, 138, 0, 0.12), transparent 60%),
                   radial-gradient(760px 440px at 14% 22%, rgba(37, 99, 235, 0.09), transparent 62%);
      --grid-line: rgba(11, 31, 51, 0.045);

      --font-sans: 'Plus Jakarta Sans', 'Segoe UI', system-ui, -apple-system, sans-serif;
      --font-mono: 'JetBrains Mono', ui-monospace, SFMono-Regular, Consolas, monospace;

      --radius-sm: 10px;
      --radius-md: 16px;
      --radius-lg: 22px;
      --ease-spring: cubic-bezier(0.22, 1, 0.36, 1);
      --ease-pop: cubic-bezier(0.34, 1.56, 0.64, 1);
    }

    html[data-theme="dark"] {
      --bg: #07101C;
      --bg-subtle: #0B1626;
      --surface: #0F1D30;
      --surface-elevated: #14253D;
      --surface-muted: #162842;
      --border: rgba(148, 163, 184, 0.16);
      --border-strong: rgba(148, 163, 184, 0.28);

      --ink: #F1F5F9;
      --ink-secondary: #CBD5E1;
      --ink-muted: #94A3B8;

      --navy: #F8FAFC;
      --navy-soft: #1E3A5F;
      --gold: #F5B82E;
      --gold-bright: #FACC15;
      --gold-soft: rgba(245, 184, 46, 0.15);
      --teal: #2DD4BF;
      --teal-soft: rgba(45, 212, 191, 0.14);
      --steel: #60A5FA;
      --steel-soft: rgba(96, 165, 250, 0.14);

      --green: #34D399;
      --green-bg: rgba(16, 185, 129, 0.16);
      --amber: #FBBF24;
      --amber-bg: rgba(245, 158, 11, 0.17);
      --red: #F87171;
      --red-bg: rgba(239, 68, 68, 0.18);

      --shadow-xs: 0 1px 2px rgba(0, 0, 0, 0.35);
      --shadow-sm: 0 8px 22px -6px rgba(0, 0, 0, 0.45);
      --shadow-md: 0 18px 40px -12px rgba(0, 0, 0, 0.55);
      --shadow-lift: 0 32px 64px -14px rgba(0, 0, 0, 0.72);

      --hero-glow: radial-gradient(900px 480px at 82% 8%, rgba(245, 184, 46, 0.13), transparent 60%),
                   radial-gradient(760px 440px at 14% 22%, rgba(56, 189, 248, 0.11), transparent 62%);
      --grid-line: rgba(148, 163, 184, 0.065);
    }

    /* =====================================================================
       1) DARK MODE WIPE — View Transition API + Fallback Veil
       ===================================================================== */
    ::view-transition-old(root),
    ::view-transition-new(root) {
      animation: none;
      mix-blend-mode: normal;
    }
    ::view-transition-old(root) { z-index: 1; }
    ::view-transition-new(root) { z-index: 9999; }

    .theme-wipe-veil {
      position: fixed;
      inset: 0;
      z-index: 9998;
      pointer-events: none;
      clip-path: circle(0px at var(--wipe-x, 50%) var(--wipe-y, 50%));
      transition: clip-path 620ms var(--ease-spring), opacity 220ms ease;
    }
    .theme-wipe-veil.expanding {
      clip-path: circle(var(--wipe-r, 150vmax) at var(--wipe-x, 50%) var(--wipe-y, 50%));
    }

    /* =====================================================================
       BASE RESET & ACCESSIBLE TYPOGRAPHY (NO MICRO FONTS)
       ===================================================================== */
    *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
    html { scroll-behavior: smooth; font-size: 16px; }
    body {
      font-family: var(--font-sans);
      background: var(--bg);
      color: var(--ink);
      line-height: 1.6;
      font-size: 15px;
      -webkit-font-smoothing: antialiased;
      overflow-x: hidden;
    }
    a { color: inherit; text-decoration: none; }
    button, select { font-family: inherit; }

    .container {
      width: 100%;
      max-width: 1320px;
      margin: 0 auto;
      padding: 0 24px;
    }

    /* =====================================================================
       TOP STICKY NAVIGATION
       ===================================================================== */
    .topbar {
      position: sticky;
      top: 0;
      z-index: 400;
      background: color-mix(in srgb, var(--surface) 84%, transparent);
      backdrop-filter: blur(16px);
      -webkit-backdrop-filter: blur(16px);
      border-bottom: 1px solid var(--border);
    }
    .topbar-inner {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 20px;
      min-height: 70px;
    }
    .brand {
      display: flex;
      align-items: center;
      gap: 12px;
      font-weight: 800;
      font-size: 16px;
      color: var(--ink);
      letter-spacing: -0.02em;
      white-space: nowrap;
    }
    .brand-mark {
      width: 36px;
      height: 36px;
      border-radius: 10px;
      background: linear-gradient(135deg, #0B1F33 0%, #1C4268 100%);
      border: 1px solid rgba(234, 179, 8, 0.45);
      display: grid;
      place-items: center;
      color: #FACC15;
      box-shadow: var(--shadow-xs);
      flex-shrink: 0;
    }
    .nav-links {
      display: flex;
      align-items: center;
      gap: 6px;
    }
    .nav-link {
      padding: 8px 14px;
      border-radius: 10px;
      font-size: 14px;
      font-weight: 600;
      color: var(--ink-muted);
      transition: color 180ms ease, background 180ms ease;
      white-space: nowrap;
    }
    .nav-link:hover { color: var(--ink); background: var(--surface-muted); }

    .topbar-actions {
      display: flex;
      align-items: center;
      gap: 12px;
    }
    .opr-chip {
      display: inline-flex;
      align-items: center;
      gap: 8px;
      padding: 7px 14px;
      border-radius: 999px;
      background: var(--gold-soft);
      border: 1px solid color-mix(in srgb, var(--gold) 35%, transparent);
      color: var(--ink);
      font-size: 13.5px;
      font-weight: 700;
      white-space: nowrap;
    }
    .opr-dot {
      width: 8px;
      height: 8px;
      border-radius: 50%;
      background: var(--green);
      box-shadow: 0 0 0 4px var(--green-bg);
    }

    .theme-btn {
      display: inline-flex;
      align-items: center;
      gap: 8px;
      padding: 8px 14px;
      border-radius: 999px;
      border: 1px solid var(--border-strong);
      background: var(--surface);
      color: var(--ink);
      font-size: 13.5px;
      font-weight: 600;
      cursor: pointer;
      transition: transform 180ms var(--ease-spring), border-color 180ms ease, background 180ms ease;
      white-space: nowrap;
    }
    .theme-btn:hover { transform: translateY(-1px); border-color: var(--gold); }
    .theme-btn svg { width: 17px; height: 17px; flex-shrink: 0; }

    /* =====================================================================
       EXECUTIVE LANDING HERO
       ===================================================================== */
    .hero {
      position: relative;
      padding: 64px 0 56px;
      background-image:
        var(--hero-glow),
        linear-gradient(to right, var(--grid-line) 1px, transparent 1px),
        linear-gradient(to bottom, var(--grid-line) 1px, transparent 1px);
      background-size: 100% 100%, 48px 48px, 48px 48px;
      border-bottom: 1px solid var(--border);
    }
    .hero-grid {
      display: grid;
      grid-template-columns: 1.15fr 0.85fr;
      gap: 44px;
      align-items: center;
    }
    .hero-pill {
      display: inline-flex;
      align-items: center;
      gap: 10px;
      padding: 8px 16px;
      border-radius: 999px;
      background: var(--surface);
      border: 1px solid var(--border);
      box-shadow: var(--shadow-xs);
      font-size: 13.5px;
      font-weight: 600;
      color: var(--ink-secondary);
      margin-bottom: 22px;
    }
    .hero-pill .accent { color: var(--gold); font-weight: 700; }

    .hero h1 {
      font-size: clamp(2.35rem, 4.4vw, 3.55rem);
      font-weight: 800;
      line-height: 1.12;
      letter-spacing: -0.03em;
      color: var(--ink);
      margin-bottom: 18px;
      max-width: 18ch;
    }
    .hero-lead {
      font-size: 17px;
      line-height: 1.65;
      color: var(--ink-secondary);
      max-width: 58ch;
      margin-bottom: 24px;
    }

    /* 3) TEXT DECODE LIVE TICKER */
    .decode-banner {
      display: flex;
      align-items: center;
      gap: 12px;
      padding: 13px 16px;
      border-radius: var(--radius-sm);
      background: var(--surface);
      border: 1px solid var(--border);
      box-shadow: var(--shadow-xs);
      margin-bottom: 28px;
      max-width: 640px;
    }
    .decode-tag {
      padding: 4px 10px;
      border-radius: 8px;
      background: var(--steel-soft);
      color: var(--steel);
      font-size: 13px;
      font-weight: 700;
      white-space: nowrap;
      flex-shrink: 0;
    }
    .decode-text {
      font-family: var(--font-mono);
      font-size: 13.5px;
      font-weight: 500;
      color: var(--ink);
      line-height: 1.45;
      min-height: 1.45em;
    }

    .hero-cta-row {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 14px;
      margin-bottom: 30px;
    }
    .btn {
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 10px;
      padding: 13px 22px;
      border-radius: 12px;
      font-size: 15px;
      font-weight: 700;
      cursor: pointer;
      border: 1px solid transparent;
      transition: transform 200ms var(--ease-spring), box-shadow 200ms ease, background 200ms ease, border-color 200ms ease;
      white-space: nowrap;
    }
    .btn:active { transform: translateY(0) scale(0.98); }
    .btn-primary {
      background: #0B1F33;
      color: #FFFFFF;
      box-shadow: 0 10px 24px -8px rgba(11, 31, 51, 0.45);
    }
    html[data-theme="dark"] .btn-primary {
      background: #F5B82E;
      color: #07101C;
      box-shadow: 0 10px 24px -8px rgba(245, 184, 46, 0.35);
    }
    .btn-primary:hover { transform: translateY(-2px); }
    .btn-secondary {
      background: var(--surface);
      color: var(--ink);
      border-color: var(--border-strong);
    }
    .btn-secondary:hover { transform: translateY(-2px); border-color: var(--gold); }
    .btn-sm { padding: 9px 15px; font-size: 13.5px; border-radius: 10px; }

    /* =====================================================================
       5) AVATAR FAN-OUT — ALCO Governance Committee
       ===================================================================== */
    .alco-trust {
      display: flex;
      align-items: center;
      flex-wrap: wrap;
      gap: 16px;
    }
    .avatar-fan {
      display: inline-flex;
      align-items: center;
      padding: 6px 4px;
      cursor: pointer;
    }
    .avatar-item {
      position: relative;
      margin-left: -12px;
      transition:
        margin 340ms var(--ease-pop),
        transform 340ms var(--ease-pop),
        z-index 0ms;
    }
    .avatar-item:first-child { margin-left: 0; }
    .avatar-fan:hover .avatar-item,
    .avatar-fan:focus-within .avatar-item,
    .avatar-fan.fanned .avatar-item {
      margin-left: 8px;
    }
    .avatar-fan:hover .avatar-item:first-child,
    .avatar-fan:focus-within .avatar-item:first-child,
    .avatar-fan.fanned .avatar-item:first-child {
      margin-left: 0;
    }
    .avatar-fan:hover .avatar-item:nth-child(odd),
    .avatar-fan.fanned .avatar-item:nth-child(odd) {
      transform: translateY(-3px);
    }
    .avatar-fan:hover .avatar-item:nth-child(even),
    .avatar-fan.fanned .avatar-item:nth-child(even) {
      transform: translateY(2px);
    }
    .avatar-item:hover {
      z-index: 30;
      transform: translateY(-8px) scale(1.1) !important;
    }
    .avatar-disc {
      width: 44px;
      height: 44px;
      border-radius: 50%;
      border: 3px solid var(--surface);
      display: grid;
      place-items: center;
      color: #FFFFFF;
      font-size: 14px;
      font-weight: 800;
      letter-spacing: -0.02em;
      box-shadow: var(--shadow-sm);
      position: relative;
    }
    .avatar-status {
      position: absolute;
      right: -1px;
      bottom: -1px;
      width: 13px;
      height: 13px;
      border-radius: 50%;
      background: #10B981;
      border: 2px solid var(--surface);
    }
    .avatar-tooltip {
      position: absolute;
      bottom: calc(100% + 12px);
      left: 50%;
      transform: translateX(-50%) translateY(6px) scale(0.95);
      opacity: 0;
      pointer-events: none;
      background: var(--surface-elevated);
      border: 1px solid var(--border-strong);
      border-radius: 12px;
      padding: 10px 14px;
      min-width: 210px;
      box-shadow: var(--shadow-md);
      transition: opacity 200ms ease, transform 240ms var(--ease-spring);
      z-index: 50;
      text-align: left;
    }
    .avatar-item:hover .avatar-tooltip,
    .avatar-item:focus-within .avatar-tooltip {
      opacity: 1;
      transform: translateX(-50%) translateY(0) scale(1);
    }
    .avatar-tooltip strong {
      display: block;
      font-size: 14px;
      color: var(--ink);
      line-height: 1.3;
    }
    .avatar-tooltip span {
      display: block;
      font-size: 13px;
      color: var(--ink-muted);
      margin-top: 2px;
    }
    .alco-trust-copy {
      font-size: 14px;
      color: var(--ink-muted);
      line-height: 1.45;
    }
    .alco-trust-copy strong { color: var(--ink); }

    /* =====================================================================
       HERO LIVE TELEMETRY PANEL (WITH NUMBER ODOMETERS)
       ===================================================================== */
    .hero-panel {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius-lg);
      padding: 26px;
      box-shadow: var(--shadow-md);
    }
    .hero-panel-head {
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 12px;
      margin-bottom: 18px;
      flex-wrap: wrap;
    }
    .hero-panel-title {
      font-size: 16px;
      font-weight: 700;
      color: var(--ink);
    }
    .scenario-pills {
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      margin-bottom: 20px;
    }
    .scen-pill {
      padding: 8px 14px;
      border-radius: 10px;
      border: 1px solid var(--border);
      background: var(--surface-muted);
      color: var(--ink-secondary);
      font-size: 13.5px;
      font-weight: 600;
      cursor: pointer;
      transition: all 180ms var(--ease-spring);
    }
    .scen-pill:hover { border-color: var(--gold); color: var(--ink); }
    .scen-pill.active {
      background: #0B1F33;
      color: #FFFFFF;
      border-color: #0B1F33;
    }
    html[data-theme="dark"] .scen-pill.active {
      background: #F5B82E;
      color: #07101C;
      border-color: #F5B82E;
    }

    .hero-metrics {
      display: grid;
      grid-template-columns: repeat(2, 1fr);
      gap: 14px;
    }
    .hero-metric {
      background: var(--bg);
      border: 1px solid var(--border);
      border-radius: 14px;
      padding: 16px 18px;
    }
    .hero-metric-label {
      font-size: 13.5px;
      font-weight: 600;
      color: var(--ink-muted);
      margin-bottom: 6px;
    }
    .hero-metric-val {
      font-size: clamp(1.55rem, 2.0vw, 1.95rem);
      font-weight: 800;
      color: var(--ink);
      letter-spacing: -0.02em;
      line-height: 1.2;
      margin-bottom: 8px;
      white-space: nowrap;
    }
    .hero-metric-foot {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      font-size: 13px;
      color: var(--ink-muted);
    }

    /* =====================================================================
       2) NUMBER ODOMETER — Rolling Vertical Digit Drums
       ===================================================================== */
    .odo {
      display: inline-flex;
      align-items: center;
      font-variant-numeric: tabular-nums;
      font-feature-settings: "tnum" 1;
      line-height: 1.15;
    }
    .odo-slot {
      display: inline-block;
      height: 1.15em;
      overflow: hidden;
    }
    .odo-track {
      display: flex;
      flex-direction: column;
      transform: translateY(calc(var(--digit, 0) * -10%));
      transition: transform 680ms var(--ease-spring);
      transition-delay: var(--delay, 0ms);
      will-change: transform;
    }
    .odo-track span {
      display: flex;
      align-items: center;
      justify-content: center;
      height: 1.15em;
      line-height: 1.15em;
    }
    .odo-sep {
      display: inline-flex;
      align-items: center;
      height: 1.15em;
      line-height: 1.15em;
    }

    /* =====================================================================
       STATUS PILLS (Clean >=13px, Never Microscopic)
       ===================================================================== */
    .pill {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      padding: 4px 11px;
      border-radius: 999px;
      font-size: 13px;
      font-weight: 700;
      white-space: nowrap;
      line-height: 1.3;
    }
    .pill.green, .pill.pass { background: var(--green-bg); color: var(--green); }
    .pill.amber, .pill.warn { background: var(--amber-bg); color: var(--amber); }
    .pill.red, .pill.fail { background: var(--red-bg); color: var(--red); }

    /* =====================================================================
       SECTION HEADERS
       ===================================================================== */
    .section { padding: 64px 0; }
    .section-alt { background: var(--bg-subtle); border-top: 1px solid var(--border); border-bottom: 1px solid var(--border); }
    .section-head {
      display: flex;
      justify-content: space-between;
      align-items: flex-end;
      gap: 20px;
      flex-wrap: wrap;
      margin-bottom: 32px;
    }
    .section-title {
      font-size: clamp(1.6rem, 2.6vw, 2.15rem);
      font-weight: 800;
      letter-spacing: -0.025em;
      color: var(--ink);
      line-height: 1.2;
      margin-bottom: 8px;
    }
    .section-sub {
      font-size: 15.5px;
      color: var(--ink-muted);
      max-width: 62ch;
    }

    /* =====================================================================
       9) CAROUSEL DEPTH — 3D Perspective Showcase
       ===================================================================== */
    .carousel-shell {
      position: relative;
      padding: 16px 0 28px;
      user-select: none;
    }
    .carousel-stage {
      position: relative;
      height: 400px;
      perspective: 1300px;
      transform-style: preserve-3d;
      display: grid;
      place-items: center;
      overflow: hidden;
      touch-action: pan-y;
    }
    .carousel-card {
      position: absolute;
      width: min(560px, 88vw);
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius-lg);
      padding: 28px 30px;
      box-shadow: var(--shadow-md);
      transition:
        transform 520ms var(--ease-spring),
        opacity 420ms ease,
        filter 420ms ease,
        border-color 220ms ease;
      cursor: pointer;
      will-change: transform, opacity;
    }
    .carousel-card.is-center {
      border-color: color-mix(in srgb, var(--gold) 55%, var(--border));
      box-shadow: var(--shadow-lift);
      cursor: default;
    }
    .carousel-top {
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 12px;
      margin-bottom: 14px;
    }
    .carousel-kicker {
      font-size: 13.5px;
      font-weight: 700;
      color: var(--gold);
    }
    .carousel-card h3 {
      font-size: 21px;
      font-weight: 800;
      color: var(--ink);
      line-height: 1.28;
      margin-bottom: 10px;
    }
    .carousel-card p {
      font-size: 15px;
      color: var(--ink-secondary);
      line-height: 1.58;
      margin-bottom: 20px;
    }
    .carousel-stat-row {
      display: flex;
      flex-wrap: wrap;
      gap: 20px;
      padding: 14px 16px;
      border-radius: 12px;
      background: var(--bg);
      border: 1px solid var(--border);
      margin-bottom: 20px;
    }
    .carousel-stat strong {
      display: block;
      font-size: 18px;
      font-weight: 800;
      color: var(--ink);
      font-variant-numeric: tabular-nums;
    }
    .carousel-stat span {
      display: block;
      font-size: 13px;
      color: var(--ink-muted);
    }
    .carousel-controls {
      display: flex;
      align-items: center;
      justify-content: center;
      gap: 16px;
      margin-top: 12px;
    }
    .carousel-nav-btn {
      width: 44px;
      height: 44px;
      border-radius: 50%;
      border: 1px solid var(--border-strong);
      background: var(--surface);
      color: var(--ink);
      font-size: 18px;
      font-weight: 700;
      cursor: pointer;
      display: grid;
      place-items: center;
      transition: transform 180ms var(--ease-spring), border-color 180ms ease;
    }
    .carousel-nav-btn:hover { transform: scale(1.06); border-color: var(--gold); }
    .carousel-dots { display: flex; gap: 8px; align-items: center; }
    .carousel-dot {
      width: 10px;
      height: 10px;
      border-radius: 999px;
      border: none;
      background: var(--border-strong);
      cursor: pointer;
      transition: width 260ms var(--ease-spring), background 200ms ease;
    }
    .carousel-dot.active { width: 32px; background: var(--gold); }

    /* =====================================================================
       LIVE WORKBENCH SHELL & TABS
       ===================================================================== */
    .workbench-tabs {
      display: flex;
      gap: 8px;
      flex-wrap: wrap;
      padding: 8px;
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 16px;
      margin-bottom: 22px;
      box-shadow: var(--shadow-xs);
    }
    .tab-btn {
      border: none;
      background: transparent;
      padding: 11px 18px;
      border-radius: 11px;
      font-size: 14.5px;
      font-weight: 700;
      color: var(--ink-muted);
      cursor: pointer;
      transition: background 180ms ease, color 180ms ease, transform 180ms var(--ease-spring);
      white-space: nowrap;
    }
    .tab-btn:hover { color: var(--ink); background: var(--surface-muted); }
    .tab-btn.active {
      background: #0B1F33;
      color: #FFFFFF;
    }
    html[data-theme="dark"] .tab-btn.active {
      background: #F5B82E;
      color: #07101C;
    }

    .lineage-bar {
      background: var(--surface);
      border: 1px solid var(--border);
      border-left: 4px solid var(--steel);
      border-radius: 14px;
      padding: 15px 20px;
      font-size: 14px;
      color: var(--ink-secondary);
      margin-bottom: 22px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 12px;
    }
    .lineage-bar strong { color: var(--ink); }

    .page { display: none; }
    .page.active { display: block; animation: pageFadeIn 280ms var(--ease-spring); }
    @keyframes pageFadeIn {
      from { opacity: 0; transform: translateY(8px); }
      to { opacity: 1; transform: translateY(0); }
    }

    .toolbar {
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 14px;
      margin-bottom: 20px;
      padding: 14px 18px;
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 14px;
    }
    .toolbar-group {
      display: flex;
      align-items: center;
      flex-wrap: wrap;
      gap: 12px;
    }
    .toolbar label {
      font-size: 14px;
      font-weight: 700;
      color: var(--ink);
    }
    select {
      padding: 9px 14px;
      border-radius: 10px;
      border: 1px solid var(--border-strong);
      font-size: 14px;
      font-weight: 600;
      color: var(--ink);
      background: var(--bg);
      cursor: pointer;
    }

    /* =====================================================================
       4) DRAG LIFT — Reorderable KPI Executive Board
       ===================================================================== */
    .kpi-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
      gap: 16px;
      margin-bottom: 24px;
      position: relative;
    }
    .kpi-card {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius-md);
      padding: 20px 22px;
      box-shadow: var(--shadow-xs);
      cursor: grab;
      user-select: none;
      touch-action: none;
      transition:
        box-shadow 220ms var(--ease-spring),
        border-color 200ms ease,
        transform 220ms var(--ease-spring);
      position: relative;
    }
    .kpi-card:hover {
      border-color: color-mix(in srgb, var(--gold) 45%, var(--border));
      box-shadow: var(--shadow-sm);
    }
    .kpi-card.is-placeholder {
      opacity: 0.25;
      border: 2px dashed var(--gold);
      background: var(--gold-soft);
      box-shadow: none;
    }
    .kpi-card.is-dragging {
      position: fixed;
      z-index: 900;
      cursor: grabbing;
      pointer-events: none;
      border-color: var(--gold);
      box-shadow: var(--shadow-lift);
      transition: box-shadow 180ms ease;
      will-change: transform;
    }
    .kpi-head {
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 10px;
      margin-bottom: 10px;
    }
    .kpi-label {
      font-size: 14px;
      font-weight: 700;
      color: var(--ink-muted);
    }
    .drag-grip {
      color: var(--ink-muted);
      font-size: 15px;
      letter-spacing: 1px;
      opacity: 0.65;
      transition: opacity 150ms ease, color 150ms ease;
    }
    .kpi-card:hover .drag-grip { opacity: 1; color: var(--gold); }
    .kpi-val {
      font-size: clamp(1.55rem, 1.9vw, 1.85rem);
      font-weight: 800;
      color: var(--ink);
      letter-spacing: -0.02em;
      margin-bottom: 12px;
      line-height: 1.2;
      white-space: nowrap;
    }
    .kpi-foot {
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 10px;
      font-size: 13.5px;
      color: var(--ink-muted);
      flex-wrap: wrap;
    }

    /* =====================================================================
       CARDS, CHARTS & SPACIOUS TABLES
       ===================================================================== */
    .grid-2 {
      display: grid;
      grid-template-columns: 1.15fr 0.85fr;
      gap: 20px;
      margin-bottom: 20px;
    }
    .grid-2.equal { grid-template-columns: 1fr 1fr; }

    .card {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius-md);
      padding: 24px 26px;
      box-shadow: var(--shadow-xs);
      margin-bottom: 20px;
    }
    .grid-2 .card { margin-bottom: 0; }
    .card h3 {
      font-size: 18px;
      font-weight: 800;
      color: var(--ink);
      margin-bottom: 6px;
      line-height: 1.3;
    }
    .card-hint {
      font-size: 14px;
      color: var(--ink-muted);
      margin-bottom: 20px;
      line-height: 1.5;
    }

    .bar-list { display: flex; flex-direction: column; gap: 14px; }
    .bar-row {
      display: grid;
      grid-template-columns: minmax(175px, 210px) 1fr 92px;
      align-items: center;
      gap: 14px;
      font-size: 14px;
    }
    .bar-row.interactive {
      padding: 8px 10px;
      margin: -8px -10px;
      border-radius: 10px;
      cursor: pointer;
      transition: background 160ms ease;
    }
    .bar-row.interactive:hover { background: var(--surface-muted); }
    .bar-name strong { display: block; color: var(--ink); font-weight: 700; line-height: 1.3; }
    .bar-name span { display: block; font-size: 13px; color: var(--ink-muted); }
    .bar-track {
      background: var(--surface-muted);
      border-radius: 999px;
      height: 16px;
      position: relative;
      overflow: hidden;
    }
    .bar-fill {
      height: 100%;
      border-radius: 999px;
      transition: width 520ms var(--ease-spring);
    }
    .bar-ref {
      position: absolute;
      top: 0;
      bottom: 0;
      width: 2.5px;
      background: var(--red);
      z-index: 2;
    }
    .bar-val {
      text-align: right;
      font-weight: 700;
      font-variant-numeric: tabular-nums;
      color: var(--ink);
      white-space: nowrap;
    }

    .svg-wrap { position: relative; width: 100%; }
    .svg-wrap svg { width: 100%; height: auto; display: block; }
    .chart-legend {
      display: flex;
      flex-wrap: wrap;
      gap: 18px;
      font-size: 13.5px;
      color: var(--ink-muted);
      margin-top: 14px;
      font-weight: 600;
    }
    .chart-tooltip {
      position: absolute;
      pointer-events: none;
      opacity: 0;
      transform: translate(-50%, -100%) translateY(-10px);
      background: var(--surface-elevated);
      border: 1px solid var(--border-strong);
      border-radius: 12px;
      padding: 10px 14px;
      box-shadow: var(--shadow-md);
      font-size: 13.5px;
      color: var(--ink);
      z-index: 40;
      transition: opacity 150ms ease;
      white-space: nowrap;
    }
    .chart-tooltip.show { opacity: 1; }

    .table-wrap {
      width: 100%;
      overflow-x: auto;
      border: 1px solid var(--border);
      border-radius: 12px;
    }
    table {
      width: 100%;
      border-collapse: collapse;
      font-size: 14px;
    }
    th {
      background: var(--surface-muted);
      color: var(--ink);
      text-align: left;
      padding: 13px 16px;
      font-weight: 700;
      font-size: 13.5px;
      border-bottom: 1px solid var(--border);
      white-space: nowrap;
    }
    td {
      padding: 13px 16px;
      border-bottom: 1px solid var(--border);
      color: var(--ink-secondary);
      vertical-align: middle;
    }
    tr:last-child td { border-bottom: none; }
    tbody tr:hover td { background: color-mix(in srgb, var(--surface-muted) 55%, transparent); }
    tr.row-highlight td { background: var(--gold-soft); font-weight: 700; color: var(--ink); }
    tr.row-break td { background: color-mix(in srgb, var(--red-bg) 45%, transparent); }
    .num { text-align: right; font-variant-numeric: tabular-nums; white-space: nowrap; font-family: var(--font-mono); font-size: 13.5px; }
    .center { text-align: center; }

    /* =====================================================================
       IRRBB INTERACTIVE SCENARIO INSPECTOR
       ===================================================================== */
    .shock-inspector {
      display: grid;
      grid-template-columns: 1fr auto auto;
      align-items: center;
      gap: 20px;
      padding: 20px 24px;
      border-radius: var(--radius-md);
      background: var(--surface);
      border: 1px solid var(--border);
      margin-bottom: 20px;
    }
    .shock-readout {
      padding: 12px 18px;
      border-radius: 12px;
      background: var(--bg);
      border: 1px solid var(--border);
      min-width: 175px;
    }
    .shock-readout span { display: block; font-size: 13px; font-weight: 600; color: var(--ink-muted); margin-bottom: 4px; }
    .shock-readout strong { display: block; font-size: 22px; font-weight: 800; color: var(--ink); }

    /* =====================================================================
       8) CHECKMARK DRAW — Animated SVG Stroke-Dashoffset
       ===================================================================== */
    .check-seal {
      width: 28px;
      height: 28px;
      display: inline-grid;
      place-items: center;
      flex-shrink: 0;
    }
    .check-seal svg { width: 28px; height: 28px; overflow: visible; }
    .check-ring {
      fill: none;
      stroke: var(--green);
      stroke-width: 2.2;
      stroke-dasharray: 82;
      stroke-dashoffset: 82;
      transition: stroke-dashoffset 480ms var(--ease-spring);
    }
    .check-path {
      fill: none;
      stroke: var(--green);
      stroke-width: 2.6;
      stroke-linecap: round;
      stroke-linejoin: round;
      stroke-dasharray: 28;
      stroke-dashoffset: 28;
      transition: stroke-dashoffset 360ms var(--ease-spring) 180ms;
    }
    .check-seal.drawn .check-ring,
    .check-seal.drawn .check-path {
      stroke-dashoffset: 0;
    }
    .btn-primary .check-ring,
    .btn-primary .check-path {
      stroke: #34D399;
    }
    html[data-theme="dark"] .btn-primary .check-ring,
    html[data-theme="dark"] .btn-primary .check-path {
      stroke: #07101C;
    }

    .verify-btn {
      display: inline-flex;
      align-items: center;
      gap: 8px;
      padding: 6px 12px;
      border-radius: 999px;
      border: 1px solid var(--border-strong);
      background: var(--surface);
      color: var(--ink);
      font-size: 13px;
      font-weight: 700;
      cursor: pointer;
      transition: all 180ms ease;
      white-space: nowrap;
    }
    .verify-btn:hover { border-color: var(--green); color: var(--green); }
    .verify-btn.verified {
      border-color: color-mix(in srgb, var(--green) 40%, transparent);
      background: var(--green-bg);
      color: var(--green);
    }

    /* =====================================================================
       7) SWIPE ACTIONS & 10) DELETE COLLAPSE — Interactive Triage Queue
       ===================================================================== */
    .triage-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 14px;
      margin-bottom: 18px;
    }
    .triage-counter {
      display: inline-flex;
      align-items: center;
      gap: 10px;
      padding: 8px 16px;
      border-radius: 999px;
      background: var(--bg);
      border: 1px solid var(--border);
      font-size: 14px;
      font-weight: 700;
      color: var(--ink);
    }
    .triage-list {
      display: flex;
      flex-direction: column;
    }
    /* 10) Delete Collapse Wrapper */
    .collapse-wrap {
      display: grid;
      grid-template-rows: 1fr;
      margin-bottom: 12px;
      transition:
        grid-template-rows 360ms var(--ease-spring),
        margin-bottom 360ms var(--ease-spring),
        opacity 240ms ease;
    }
    .collapse-wrap.is-collapsing {
      grid-template-rows: 0fr;
      margin-bottom: 0;
      opacity: 0;
      pointer-events: none;
    }
    .collapse-inner {
      overflow: hidden;
      border-radius: 14px;
    }

    /* 7) Swipe Actions Container */
    .swipe-item {
      position: relative;
      border-radius: 14px;
      overflow: hidden;
      border: 1px solid var(--border);
      background: var(--surface-muted);
      user-select: none;
      touch-action: pan-y;
    }
    .swipe-trays {
      position: absolute;
      inset: 0;
      display: flex;
      justify-content: space-between;
      align-items: center;
      pointer-events: none;
    }
    .swipe-tray {
      height: 100%;
      width: 50%;
      display: flex;
      align-items: center;
      padding: 0 24px;
      font-size: 14px;
      font-weight: 800;
      gap: 10px;
      color: #FFFFFF;
    }
    .swipe-tray.left { background: #15803D; justify-content: flex-start; }
    .swipe-tray.right { background: #B91C1C; justify-content: flex-end; }

    .swipe-card {
      position: relative;
      z-index: 2;
      background: var(--surface);
      padding: 16px 20px;
      display: grid;
      grid-template-columns: 1fr auto;
      align-items: center;
      gap: 16px;
      cursor: grab;
      will-change: transform;
      transition: transform 320ms var(--ease-spring), opacity 220ms ease;
    }
    .swipe-card.is-swiping { transition: none; cursor: grabbing; }
    .swipe-meta {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 10px;
      margin-bottom: 5px;
    }
    .swipe-id {
      font-family: var(--font-mono);
      font-size: 13.5px;
      font-weight: 700;
      color: var(--ink);
    }
    .swipe-title {
      font-size: 15px;
      font-weight: 700;
      color: var(--ink);
    }
    .swipe-desc {
      font-size: 14px;
      color: var(--ink-muted);
      line-height: 1.45;
    }
    .swipe-actions-inline {
      display: flex;
      align-items: center;
      gap: 8px;
      flex-wrap: wrap;
    }
    .triage-empty {
      text-align: center;
      padding: 36px 24px;
      border-radius: 14px;
      border: 1px dashed var(--border-strong);
      background: var(--bg);
      color: var(--ink-secondary);
      font-size: 15px;
    }

    /* =====================================================================
       ARCHITECTURE, LINEAGE & ALCO SIGN-OFF SECTION
       ===================================================================== */
    .arch-grid {
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 20px;
      margin-bottom: 28px;
    }
    .arch-card {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius-md);
      padding: 24px;
      box-shadow: var(--shadow-xs);
    }
    .arch-step {
      display: inline-flex;
      align-items: center;
      justify-content: center;
      width: 38px;
      height: 38px;
      border-radius: 11px;
      background: var(--gold-soft);
      color: var(--gold);
      font-weight: 800;
      font-size: 15px;
      margin-bottom: 14px;
    }
    .arch-card h3 {
      font-size: 18px;
      font-weight: 800;
      color: var(--ink);
      margin-bottom: 8px;
    }
    .arch-card p {
      font-size: 14.5px;
      color: var(--ink-secondary);
      line-height: 1.6;
    }

    .signoff-card {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius-lg);
      padding: 28px 32px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 24px;
      box-shadow: var(--shadow-sm);
    }
    .signoff-left { max-width: 560px; }
    .signoff-left h3 {
      font-size: 20px;
      font-weight: 800;
      color: var(--ink);
      margin-bottom: 6px;
    }
    .signoff-left p {
      font-size: 14.5px;
      color: var(--ink-muted);
    }
    .signoff-right {
      display: flex;
      align-items: center;
      flex-wrap: wrap;
      gap: 20px;
    }

    /* =====================================================================
       6) TOAST STACK — Depth-Stacked Notifications (Expands on Hover)
       ===================================================================== */
    .toast-stack {
      position: fixed;
      right: 24px;
      bottom: 24px;
      width: min(390px, calc(100vw - 32px));
      height: 82px;
      z-index: 950;
      pointer-events: none;
    }
    .toast-stack.has-toasts { pointer-events: auto; }
    .toast-item {
      position: absolute;
      left: 0;
      right: 0;
      bottom: 0;
      background: var(--surface-elevated);
      border: 1px solid var(--border-strong);
      border-radius: 14px;
      padding: 14px 16px;
      box-shadow: var(--shadow-md);
      display: flex;
      align-items: flex-start;
      gap: 12px;
      transform-origin: bottom center;
      transform:
        translateY(calc(var(--idx, 0) * -13px))
        scale(calc(1 - var(--idx, 0) * 0.055));
      opacity: calc(1 - var(--idx, 0) * 0.16);
      z-index: calc(100 - var(--idx, 0));
      transition:
        transform 340ms var(--ease-spring),
        opacity 260ms ease;
    }
    .toast-item.entering {
      transform: translateY(24px) scale(0.95);
      opacity: 0;
    }
    .toast-item.leaving {
      transform: translateX(36px) scale(0.94);
      opacity: 0;
      pointer-events: none;
    }
    .toast-stack:hover .toast-item,
    .toast-stack:focus-within .toast-item {
      transform: translateY(calc(var(--idx, 0) * -90px)) scale(1);
      opacity: 1;
    }
    .toast-dot {
      width: 11px;
      height: 11px;
      border-radius: 50%;
      margin-top: 6px;
      flex-shrink: 0;
      background: var(--steel);
    }
    .toast-item.green .toast-dot { background: var(--green); }
    .toast-item.amber .toast-dot { background: var(--amber); }
    .toast-item.red .toast-dot { background: var(--red); }

    .toast-body { flex: 1; min-width: 0; }
    .toast-title {
      font-size: 14px;
      font-weight: 700;
      color: var(--ink);
      line-height: 1.3;
    }
    .toast-msg {
      font-size: 13.5px;
      color: var(--ink-muted);
      margin-top: 2px;
      line-height: 1.4;
    }
    .toast-actions {
      display: flex;
      align-items: center;
      gap: 6px;
      flex-shrink: 0;
    }
    .toast-undo {
      padding: 5px 11px;
      border-radius: 8px;
      border: 1px solid var(--border-strong);
      background: var(--bg);
      color: var(--ink);
      font-size: 13px;
      font-weight: 700;
      cursor: pointer;
    }
    .toast-undo:hover { border-color: var(--gold); }
    .toast-close {
      border: none;
      background: transparent;
      color: var(--ink-muted);
      font-size: 18px;
      line-height: 1;
      padding: 4px;
      cursor: pointer;
    }
    .toast-close:hover { color: var(--ink); }

    /* =====================================================================
       FOOTER
       ===================================================================== */
    footer {
      border-top: 1px solid var(--border);
      background: var(--surface);
      padding: 32px 0;
      color: var(--ink-muted);
      font-size: 14px;
    }
    .footer-inner {
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 16px;
    }
    .footer-links {
      display: flex;
      flex-wrap: wrap;
      gap: 18px;
      font-weight: 600;
    }
    .footer-links a:hover { color: var(--gold); }

    /* Optional study-guide annotation overlay (?annotate=1) */
    body.annotated [data-ann] { position: relative; outline: 2.5px dashed #E11D48; outline-offset: 4px; border-radius: 14px; }
    body.annotated [data-ann]::before {
      content: attr(data-ann);
      position: absolute;
      top: -15px;
      left: 12px;
      padding: 2px 10px;
      border-radius: 999px;
      background: #E11D48;
      color: #FFFFFF;
      font-size: 13px;
      font-weight: 800;
      z-index: 50;
    }

    /* =====================================================================
       RESPONSIVE BREAKPOINTS
       ===================================================================== */
    @media (max-width: 1080px) {
      .hero-grid { grid-template-columns: 1fr; }
      .grid-2, .grid-2.equal { grid-template-columns: 1fr; }
      .arch-grid { grid-template-columns: 1fr; }
      .shock-inspector { grid-template-columns: 1fr; }
    }
    @media (max-width: 780px) {
      .nav-links, .opr-chip { display: none; }
      .hero { padding: 42px 0 40px; }
      .hero-metrics { grid-template-columns: 1fr; }
      .bar-row { grid-template-columns: 1fr; gap: 6px; }
      .bar-val { text-align: left; }
      .swipe-card { grid-template-columns: 1fr; }
      .carousel-stage { height: 460px; }
    }
    @media (prefers-reduced-motion: reduce) {
      *, *::before, *::after {
        transition-duration: 0.01ms !important;
        animation-duration: 0.01ms !important;
      }
    }
  </style>
</head>
<body>

  <!-- TOP STICKY HEADER -->
  <header class="topbar">
    <div class="container topbar-inner">
      <a class="brand" href="#top">
        <span class="brand-mark" aria-hidden="true">
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
            <path d="M3 20h18"/><path d="M5 16l5-6 4 3 5-7"/>
          </svg>
        </span>
        <span>NTR Risk Command</span>
      </a>

      <nav class="nav-links" aria-label="Primary navigation">
        <a class="nav-link" href="#showcase">Risk Modules</a>
        <a class="nav-link" href="#workbench">Live Workbench</a>
        <a class="nav-link" href="#governance">Data Lineage</a>
      </nav>

      <div class="topbar-actions">
        <div class="opr-chip" id="topOprChip">
          <span class="opr-dot" aria-hidden="true"></span>
          <span id="topOprText">BNM OPR 2.75%</span>
        </div>
        <button class="theme-btn" id="themeToggle" type="button" aria-label="Toggle dark mode">
          <svg id="themeIcon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/>
          </svg>
          <span id="themeLabel">Dark Mode</span>
        </button>
      </div>
    </div>
  </header>

  <!-- EXECUTIVE LANDING HERO -->
  <section class="hero" id="top">
    <div class="container hero-grid">
      <div>
        <div class="hero-pill">
          <span class="accent">Basel III &amp; BCBS d368</span>
          <span>Malaysian Banking Non-Traded Risk Platform</span>
        </div>

        <h1>Treasury Liquidity &amp; IRRBB Risk Intelligence</h1>

        <p class="hero-lead">
          An executive ALCO reporting workbench uniting verified Bank Negara Malaysia OPR and Pillar 3 peer disclosures with automated 30-day LCR stress testing, NSFR structural funding, 6-scenario IRRBB valuation, and GL reconciliation controls.
        </p>

        <!-- 3) TEXT DECODE BANNER -->
        <div class="decode-banner" role="status" aria-live="polite">
          <span class="decode-tag">Live Feed</span>
          <div class="decode-text" id="heroDecodeText">Initializing verified BNM OPR and Basel III risk marts...</div>
        </div>

        <div class="hero-cta-row">
          <a class="btn btn-primary" href="#workbench" id="launchWorkbenchBtn">
            Open Live ALCO Workbench
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14"/><path d="m12 5 7 7-7 7"/></svg>
          </a>
          <button class="btn btn-secondary" type="button" id="runStressDemoBtn">
            Simulate Severe Liquidity Stress
          </button>
        </div>

        <!-- 5) AVATAR FAN-OUT -->
        <div class="alco-trust">
          <div class="avatar-fan" id="heroAvatarFan" tabindex="0" aria-label="ALCO Governance Committee"></div>
          <div class="alco-trust-copy">
            <strong>ALCO Governance Ready</strong><br />
            Hover committee stack to inspect sign-off owners
          </div>
        </div>
      </div>

      <!-- HERO LIVE TELEMETRY PANEL WITH 2) NUMBER ODOMETERS -->
      <div class="hero-panel">
        <div class="hero-panel-head">
          <div class="hero-panel-title">Executive Risk Telemetry</div>
          <span class="pill green" id="heroRegimePill">All Ratios Compliant</span>
        </div>

        <div class="scenario-pills" id="heroScenPills" role="group" aria-label="Quick stress scenario switch"></div>

        <div class="hero-metrics">
          <div class="hero-metric">
            <div class="hero-metric-label">30-Day Headline LCR</div>
            <div class="hero-metric-val" id="heroOdoLcr"></div>
            <div class="hero-metric-foot">
              <span id="heroLcrBuffer">Buffer vs 100% floor</span>
              <span id="heroLcrStatus"></span>
            </div>
          </div>
          <div class="hero-metric">
            <div class="hero-metric-label">Structural NSFR</div>
            <div class="hero-metric-val" id="heroOdoNsfr"></div>
            <div class="hero-metric-foot">
              <span>ASF / RSF (1-Year)</span>
              <span class="pill green">Green</span>
            </div>
          </div>
          <div class="hero-metric">
            <div class="hero-metric-label">Worst ΔEVE (% Tier 1)</div>
            <div class="hero-metric-val" id="heroOdoEve"></div>
            <div class="hero-metric-foot">
              <span>vs -15.0% BCBS Limit</span>
              <span class="pill green">Green</span>
            </div>
          </div>
          <div class="hero-metric">
            <div class="hero-metric-label">12M ΔNII (+200 bps)</div>
            <div class="hero-metric-val" id="heroOdoNii"></div>
            <div class="hero-metric-foot">
              <span>Asset-sensitive 0–12M</span>
              <span class="pill green">Upside</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  </section>

  <!-- 9) 3D CAROUSEL DEPTH — RISK MODULES SHOWCASE -->
  <section class="section section-alt" id="showcase">
    <div class="container">
      <div class="section-head">
        <div>
          <h2 class="section-title">Five Core Risk &amp; Governance Modules</h2>
          <p class="section-sub">Navigate the depth deck with arrow keys, drag gestures, or click any card to jump directly into that live analytical module.</p>
        </div>
        <div class="carousel-controls" style="margin-top:0;">
          <button class="carousel-nav-btn" id="carouselPrev" type="button" aria-label="Previous module">←</button>
          <div class="carousel-dots" id="carouselDots"></div>
          <button class="carousel-nav-btn" id="carouselNext" type="button" aria-label="Next module">→</button>
        </div>
      </div>

      <div class="carousel-shell">
        <div class="carousel-stage" id="carouselStage"></div>
      </div>
    </div>
  </section>

  <!-- LIVE INTERACTIVE ALCO WORKBENCH -->
  <section class="section" id="workbench">
    <div class="container">
      <div class="section-head">
        <div>
          <h2 class="section-title">Live ALCO Executive Workbench</h2>
          <p class="section-sub" id="workbenchDecodeSub">Verified Malaysian banking benchmarks paired with live Basel III stress testing, IRRBB shock valuation, and exception triage.</p>
        </div>
      </div>

      <div class="workbench-tabs" role="tablist" aria-label="Workbench pages">
        <button class="tab-btn active" role="tab" aria-selected="true" data-tab="p1">1. ALCO Executive Snapshot</button>
        <button class="tab-btn" role="tab" aria-selected="false" data-tab="p2">2. Liquidity Deep Dive</button>
        <button class="tab-btn" role="tab" aria-selected="false" data-tab="p3">3. IRRBB &amp; Repricing Gap</button>
        <button class="tab-btn" role="tab" aria-selected="false" data-tab="p4">4. DQ Controls &amp; Swipe Triage</button>
      </div>

      <div class="lineage-bar" data-ann="5  DATA LINEAGE">
        <div>
          <strong>Data Lineage Separation:</strong> BNM OPR and Malaysian peer Pillar 3 ratios are <strong>100% verified public disclosures</strong>. Account-level sub-ledger positions (3,945 validated accounts, RM 500bn assets) are <strong>calibrated illustrative data</strong> for stress and IRRBB modelling.
        </div>
        <div id="lineageDate"></div>
      </div>

      <!-- PAGE 1: ALCO EXECUTIVE SNAPSHOT -->
      <div id="p1" class="page active">
        <div class="toolbar" data-ann="1  SCENARIO SWITCHER">
          <div class="toolbar-group">
            <label for="scenSelect">LCR Stress Scenario:</label>
            <select id="scenSelect"></select>
          </div>
          <div class="toolbar-group">
            <span style="font-size:13.5px;color:var(--ink-muted);font-weight:600;">Tip: Drag any KPI card below to customize your board</span>
            <button class="btn btn-secondary btn-sm" id="resetKpiOrderBtn" type="button">Reset Card Order</button>
          </div>
        </div>

        <!-- 4) DRAG LIFT KPI BOARD -->
        <div class="kpi-grid" id="kpiGrid" data-ann="2  5 EXECUTIVE KPI CARDS"></div>

        <div class="grid-2">
          <div class="card" data-ann="3  MAYBANK 8-QUARTER VERIFIED TREND">
            <h3>Maybank Group Verified LCR &amp; NSFR Trend</h3>
            <p class="card-hint">Eight verified quarterly disclosures (Q4 2024 – Q3 2026) tracked against the 100% BNM regulatory floor. Hover points for exact figures.</p>
            <div class="svg-wrap" id="mbTrendChart"></div>
          </div>

          <div class="card" data-ann="4  MALAYSIAN PEER &amp; SYSTEM BENCHMARK">
            <h3>Malaysian Peer &amp; System LCR Benchmark</h3>
            <p class="card-hint">Verified Pillar 3 disclosures across Malaysian D-SIBs and BNM Banking System. Red marker indicates the 100% floor.</p>
            <div class="bar-list" id="peerBars"></div>
          </div>
        </div>
      </div>

      <!-- PAGE 2: LIQUIDITY DEEP DIVE -->
      <div id="p2" class="page">
        <div class="grid-2 equal">
          <div class="card" data-ann="1  30-DAY LCR STRESS SCENARIOS">
            <h3>30-Day LCR Stress Testing</h3>
            <p class="card-hint">Click any scenario bar to apply it across the dashboard. Enforces 15% Level 2A, 50% Level 2B haircuts, 40%/15% HQLA caps, and 75% inflow cap.</p>
            <div class="bar-list" id="lcrStressBars"></div>
          </div>

          <div class="card" data-ann="2  NSFR STRUCTURAL FUNDING">
            <h3>NSFR Structural Funding Drivers (ASF vs. RSF)</h3>
            <p class="card-hint">One-year weighted funding stability by product category (RM Billion). Teal indicates Available Stable Funding; Navy indicates Required Stable Funding.</p>
            <div class="bar-list" id="nsfrBars"></div>
          </div>
        </div>

        <div class="card" style="margin-top:20px;" data-ann="3  FULL 30-DAY LCR SCHEDULE">
          <h3 id="lcrScheduleTitle">LCR Component Breakdown</h3>
          <p class="card-hint">Complete 30-day HQLA buffer and Net Cash Outflow schedule in RM Million for the active stress scenario.</p>
          <div class="table-wrap">
            <table id="lcrDetailTable"></table>
          </div>
        </div>
      </div>

      <!-- PAGE 3: IRRBB & REPRICING GAP -->
      <div id="p3" class="page">
        <!-- Interactive Shock Inspector with Text Decode + Number Odometer -->
        <div class="shock-inspector">
          <div>
            <div style="font-size:13.5px;font-weight:700;color:var(--gold);margin-bottom:4px;">Selected BCBS d368 Shock Analysis</div>
            <div style="font-size:15.5px;font-weight:700;color:var(--ink);min-height:2.9em;line-height:1.45;" id="irrbbDecodeInsight">Select any shock scenario below to inspect valuation and earnings impact.</div>
          </div>
          <div class="shock-readout">
            <span>ΔEVE (% Tier 1 Capital)</span>
            <strong id="irrbbOdoEve"></strong>
          </div>
          <div class="shock-readout">
            <span>12-Month ΔNII Impact</span>
            <strong id="irrbbOdoNii"></strong>
          </div>
        </div>

        <div class="grid-2">
          <div class="card" data-ann="1  8-BUCKET REPRICING MATURITY GAP">
            <h3>8-Bucket Interest Rate Repricing Maturity Gap</h3>
            <p class="card-hint">Rate-sensitive assets vs. liabilities (bars, RM bn) overlaid with the cumulative repricing gap (gold line). Hover buckets for full detail.</p>
            <div class="svg-wrap" id="gapChart"></div>
          </div>

          <div class="card" data-ann="2  ΔEVE vs BCBS -15% OUTLIER LIMIT">
            <h3>BCBS d368 6-Scenario ΔEVE (% Tier 1)</h3>
            <p class="card-hint">Click any scenario bar to inspect it above. Adverse EVE decline of 15% or more of Tier 1 Capital (RM 52bn) triggers a Red outlier flag.</p>
            <div class="bar-list" id="eveBars"></div>
          </div>
        </div>

        <div class="card" style="margin-top:20px;" data-ann="3  6-SCENARIO ΔEVE &amp; 12M ΔNII TABLE">
          <h3>BCBS d368 6-Scenario IRRBB Summary</h3>
          <p class="card-hint">Click any row to roll the live inspector above. Illustrates short-term asset-sensitive NII upside vs. long-duration fixed-asset EVE sensitivity.</p>
          <div class="table-wrap">
            <table id="irrbbTable"></table>
          </div>
        </div>
      </div>

      <!-- PAGE 4: DQ CONTROLS & SWIPE TRIAGE -->
      <div id="p4" class="page">
        <!-- 7) SWIPE ACTIONS + 8) CHECKMARK DRAW + 10) DELETE COLLAPSE -->
        <div class="card" data-ann="3  QUARANTINED EXCEPTION TRIAGE">
          <div class="triage-header">
            <div>
              <h3>Interactive Exception &amp; GL Break Triage Queue</h3>
              <p class="card-hint" style="margin-bottom:0;">Drag a row right to <strong>Resolve &amp; Sign-Off</strong> (draws checkmark, then collapses), or drag left to <strong>Quarantine &amp; Dismiss</strong>. Desktop quick buttons also available.</p>
            </div>
            <div class="toolbar-group">
              <div class="triage-counter">
                <span>Open Exceptions:</span>
                <span id="triageOdoCount"></span>
              </div>
              <button class="btn btn-secondary btn-sm" id="restoreTriageBtn" type="button">Restore All Items</button>
            </div>
          </div>

          <div class="triage-list" id="triageList"></div>
        </div>

        <div class="grid-2 equal">
          <div class="card" data-ann="1  10 AUTOMATED DQ CONTROLS">
            <h3>Automated Data Validation Log (10 Controls)</h3>
            <p class="card-hint">Pre-calculation quality gate. Click any control's Verify action to animate an SVG sign-off checkmark.</p>
            <div class="table-wrap">
              <table id="dqTable"></table>
            </div>
          </div>

          <div class="card" data-ann="2  GL-TO-SUBLEDGER RECONCILIATION">
            <h3>GL-to-Subledger Reconciliation (±RM 0.01m)</h3>
            <p class="card-hint">Flags the RM -12.50m Wholesale Unsecured Funding GL break and quarantined sub-ledger variances.</p>
            <div class="table-wrap">
              <table id="reconTable"></table>
            </div>
          </div>
        </div>
      </div>
    </div>
  </section>

  <!-- ARCHITECTURE, TRANSPARENCY & ALCO SIGN-OFF -->
  <section class="section section-alt" id="governance">
    <div class="container">
      <div class="section-head">
        <div>
          <h2 class="section-title">End-to-End Pipeline &amp; ALCO Governance</h2>
          <p class="section-sub">Reproducible Python, SQLite/PostgreSQL, Power BI, and Excel reporting architecture with zero confidential data exposure.</p>
        </div>
      </div>

      <div class="arch-grid">
        <div class="arch-card">
          <div class="arch-step">01</div>
          <h3>Verified Market &amp; Pillar 3 Inputs</h3>
          <p>Live Overnight Policy Rate (2.75%) pulled from Bank Negara Malaysia OpenAPI alongside 15 verified quarterly/annual disclosures from Maybank, CIMB, Public Bank, RHB, and BNM FSR.</p>
        </div>
        <div class="arch-card">
          <div class="arch-step">02</div>
          <h3>Pre-Calculation Governance Gate</h3>
          <p>Ten automated data quality and GL reconciliation controls isolate 5 corrupted accounts into an audit quarantine table before any regulatory ratio is computed.</p>
        </div>
        <div class="arch-card">
          <div class="arch-step">03</div>
          <h3>Multi-Channel ALCO Deliverables</h3>
          <p>Single validated mart layer feeds this Cloudflare web workbench, a 6-tab formatted Excel Management Pack, a 4-page Power BI Desktop report, and 12 automated pytest verification checks.</p>
        </div>
      </div>

      <!-- ALCO SIGN-OFF PANEL WITH AVATAR FAN-OUT + CHECKMARK DRAW -->
      <div class="signoff-card">
        <div class="signoff-left">
          <h3>ALCO Monthly Risk Pack Sign-Off</h3>
          <p id="signoffStatusText">Review the active stress scenario, verify data quality controls, and record formal Management Committee acknowledgement for this reporting cycle.</p>
        </div>
        <div class="signoff-right">
          <div class="avatar-fan" id="footerAvatarFan" tabindex="0" aria-label="ALCO Committee Members"></div>
          <button class="btn btn-primary" id="alcoSignoffBtn" type="button">
            <span class="check-seal" id="signoffSeal" aria-hidden="true">
              <svg viewBox="0 0 32 32">
                <circle class="check-ring" cx="16" cy="16" r="13"></circle>
                <path class="check-path" d="M10 16.5 L14.5 21 L22.5 12"></path>
              </svg>
            </span>
            <span id="signoffBtnLabel">Approve &amp; Sign-Off Pack</span>
          </button>
        </div>
      </div>
    </div>
  </section>

  <footer>
    <div class="container footer-inner">
      <div>Banking Non-Traded Risk Analytics · Generated from validated Basel III &amp; BCBS d368 risk marts</div>
      <div class="footer-links">
        <a href="https://github.com/fareezs/banking-ntr-risk-dashboard" target="_blank" rel="noopener noreferrer">GitHub Repository</a>
        <a href="__EXCEL_HREF__">Excel Management Pack</a>
        <a href="#top">Back to Top</a>
      </div>
    </div>
  </footer>

  <!-- 6) TOAST STACK CONTAINER -->
  <div class="toast-stack" id="toastStack" aria-live="polite" aria-atomic="false"></div>

  <script>
    const DATA = __DATA_JSON__;

    /* =====================================================================
       STATE & UTILITIES
       ===================================================================== */
    const state = {
      scenario: [...new Set(DATA.liquidity.filter(r => r.metric_group === 'LCR').map(r => r.scenario_name))][0],
      irrbbId: 'S1',
      activeTab: 'p1',
      carouselIdx: 0,
      kpiOrder: ['lcr', 'nsfr', 'eve', 'nii', 'dq'],
      dismissedIds: new Set(),
      verifiedControls: new Set(DATA.dq.filter(d => d.status === 'PASS').map(d => d.check_id)),
      alcoSignedOff: false,
    };

    try {
      const savedOrder = JSON.parse(localStorage.getItem('ntr-kpi-order') || 'null');
      if (Array.isArray(savedOrder) && savedOrder.length === 5) state.kpiOrder = savedOrder;
    } catch (_) {}

    const fmt = (v, d = 2) => (v === null || v === undefined || Number.isNaN(Number(v)))
      ? '—'
      : Number(v).toLocaleString('en-MY', { minimumFractionDigits: d, maximumFractionDigits: d });

    const pill = (st) => `<span class="pill ${String(st).toLowerCase()}">${st}</span>`;

    /* =====================================================================
       6) TOAST STACK ENGINE
       ===================================================================== */
    const toastStackEl = document.getElementById('toastStack');
    let toasts = [];
    let toastIdSeq = 0;
    let toastHovered = false;

    toastStackEl.addEventListener('mouseenter', () => {
      toastHovered = true;
      toasts.forEach(t => clearTimeout(t.timer));
    }, { passive: true });

    toastStackEl.addEventListener('mouseleave', () => {
      toastHovered = false;
      toasts.forEach(t => {
        clearTimeout(t.timer);
        t.timer = setTimeout(t.dismiss, 2600);
      });
    }, { passive: true });

    function pushToast({ title, message, tone = 'info', undoLabel, onUndo, duration = 5200 }) {
      const id = ++toastIdSeq;
      const el = document.createElement('div');
      el.className = `toast-item ${tone} entering`;
      el.dataset.toastId = id;
      el.innerHTML = `
        <span class="toast-dot" aria-hidden="true"></span>
        <div class="toast-body">
          <div class="toast-title">${title}</div>
          <div class="toast-msg">${message}</div>
        </div>
        <div class="toast-actions">
          ${undoLabel ? `<button class="toast-undo" type="button">${undoLabel}</button>` : ''}
          <button class="toast-close" type="button" aria-label="Dismiss notification">&times;</button>
        </div>
      `;

      const dismiss = () => {
        clearTimeout(entry.timer);
        if (!el.isConnected) return;
        el.classList.add('leaving');
        setTimeout(() => {
          el.remove();
          toasts = toasts.filter(t => t.id !== id);
          layoutToasts();
        }, 240);
      };
      const entry = { id, el, timer: null, dismiss };

      el.querySelector('.toast-close').addEventListener('click', dismiss);
      if (undoLabel && onUndo) {
        el.querySelector('.toast-undo').addEventListener('click', () => {
          onUndo();
          dismiss();
        });
      }

      toastStackEl.appendChild(el);
      toasts.unshift(entry);

      while (toasts.length > 4) {
        const oldest = toasts.pop();
        clearTimeout(oldest.timer);
        oldest.el.remove();
      }

      requestAnimationFrame(() => {
        el.classList.remove('entering');
        layoutToasts();
      });

      if (!toastHovered) {
        entry.timer = setTimeout(dismiss, duration);
      }
    }

    function layoutToasts() {
      toastStackEl.classList.toggle('has-toasts', toasts.length > 0);
      toasts.forEach((t, idx) => {
        t.el.style.setProperty('--idx', idx);
      });
    }

    /* =====================================================================
       1) DARK MODE WIPE
       ===================================================================== */
    const themeToggleBtn = document.getElementById('themeToggle');
    const themeLabelEl = document.getElementById('themeLabel');
    const themeIconEl = document.getElementById('themeIcon');

    function syncThemeUI(theme) {
      document.documentElement.setAttribute('data-theme', theme);
      const isDark = theme === 'dark';
      themeLabelEl.textContent = isDark ? 'Light Mode' : 'Dark Mode';
      themeIconEl.innerHTML = isDark
        ? '<circle cx="12" cy="12" r="4"/><path d="M12 2v2m0 16v2M4.93 4.93l1.41 1.41m11.32 11.32 1.41 1.41M2 12h2m16 0h2M6.34 17.66l-1.41 1.41M19.07 4.93l-1.41 1.41"/>'
        : '<path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/>';
      try { localStorage.setItem('ntr-theme', theme); } catch (_) {}
    }

    try {
      const savedTheme = localStorage.getItem('ntr-theme');
      if (savedTheme === 'dark' || savedTheme === 'light') syncThemeUI(savedTheme);
    } catch (_) {}

    themeToggleBtn.addEventListener('click', (e) => {
      const nextTheme = document.documentElement.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
      const rect = themeToggleBtn.getBoundingClientRect();
      const x = rect.left + rect.width / 2;
      const y = rect.top + rect.height / 2;
      const endRadius = Math.hypot(Math.max(x, window.innerWidth - x), Math.max(y, window.innerHeight - y));

      const reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
      if (document.startViewTransition && !reduced) {
        const vt = document.startViewTransition(() => syncThemeUI(nextTheme));
        vt.ready.then(() => {
          document.documentElement.animate(
            { clipPath: [`circle(0px at ${x}px ${y}px)`, `circle(${endRadius}px at ${x}px ${y}px)`] },
            { duration: 600, easing: 'cubic-bezier(0.22, 1, 0.36, 1)', pseudoElement: '::view-transition-new(root)' }
          );
        });
      } else if (!reduced) {
        const veil = document.createElement('div');
        veil.className = 'theme-wipe-veil';
        veil.style.background = nextTheme === 'dark' ? '#07101C' : '#F6F8FB';
        veil.style.setProperty('--wipe-x', `${x}px`);
        veil.style.setProperty('--wipe-y', `${y}px`);
        veil.style.setProperty('--wipe-r', `${endRadius}px`);
        document.body.appendChild(veil);
        requestAnimationFrame(() => veil.classList.add('expanding'));
        setTimeout(() => syncThemeUI(nextTheme), 300);
        setTimeout(() => { veil.style.opacity = '0'; }, 540);
        setTimeout(() => veil.remove(), 780);
      } else {
        syncThemeUI(nextTheme);
      }

      pushToast({
        title: nextTheme === 'dark' ? 'Dark Mode Activated' : 'Light Mode Activated',
        message: 'Radial theme wipe applied across all charts and risk tables.',
        tone: 'info',
        duration: 3200,
      });
    });

    /* =====================================================================
       2) NUMBER ODOMETER ENGINE
       ===================================================================== */
    function renderOdometer(el, formattedStr) {
      if (!el) return;
      const chars = Array.from(String(formattedStr));
      const prevSig = el.dataset.odoSig;
      const nextSig = chars.map(c => /\d/.test(c) ? 'D' : c).join('');

      if (prevSig === nextSig) {
        const tracks = el.querySelectorAll('.odo-track');
        let dIdx = 0;
        chars.forEach((ch) => {
          if (/\d/.test(ch)) {
            const tr = tracks[dIdx];
            if (tr) {
              tr.style.setProperty('--delay', `${dIdx * 28}ms`);
              tr.style.setProperty('--digit', ch);
            }
            dIdx++;
          }
        });
        return;
      }

      el.dataset.odoSig = nextSig;
      const digitsMarkup = '<span>0</span><span>1</span><span>2</span><span>3</span><span>4</span><span>5</span><span>6</span><span>7</span><span>8</span><span>9</span>';
      let dCount = 0;
      const inner = chars.map((ch) => {
        if (/\d/.test(ch)) {
          const delay = dCount * 28;
          dCount++;
          return `<span class="odo-slot"><span class="odo-track" data-target="${ch}" style="--digit:0;--delay:${delay}ms;">${digitsMarkup}</span></span>`;
        }
        return `<span class="odo-sep">${ch === ' ' ? '&nbsp;' : ch}</span>`;
      }).join('');
      el.innerHTML = `<span class="odo" aria-label="${formattedStr}">${inner}</span>`;

      requestAnimationFrame(() => {
        requestAnimationFrame(() => {
          el.querySelectorAll('.odo-track').forEach((tr) => {
            tr.style.setProperty('--digit', tr.dataset.target);
          });
        });
      });
    }

    /* =====================================================================
       3) TEXT DECODE ENGINE
       ===================================================================== */
    const DECODE_GLYPHS = 'ABCDEFGHJKLMNPQRSTUVWXYZ0123456789%+-';
    const decodeTimers = new WeakMap();

    function decodeText(el, targetText, duration = 560) {
      if (!el) return;
      if (decodeTimers.has(el)) cancelAnimationFrame(decodeTimers.get(el));
      if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
        el.textContent = targetText;
        return;
      }
      const start = performance.now();
      const chars = Array.from(targetText);
      const len = chars.length;

      function frame(now) {
        const progress = Math.min(1, (now - start) / duration);
        const eased = 1 - Math.pow(1 - progress, 3);
        const locked = Math.floor(eased * len);
        let out = '';
        for (let i = 0; i < len; i++) {
          const c = chars[i];
          if (i < locked || c === ' ' || c === '·' || c === '—' || c === ',') {
            out += c;
          } else {
            out += DECODE_GLYPHS[(i * 7 + Math.floor(now / 36)) % DECODE_GLYPHS.length];
          }
        }
        el.textContent = out;
        if (progress < 1) {
          decodeTimers.set(el, requestAnimationFrame(frame));
        } else {
          el.textContent = targetText;
        }
      }
      decodeTimers.set(el, requestAnimationFrame(frame));
    }

    /* =====================================================================
       5) AVATAR FAN-OUT RENDERER
       ===================================================================== */
    const ALCO_MEMBERS = [
      { initials: 'AZ', name: 'Azlan Zainal', role: 'Chief Risk Officer · ALCO Chair', grad: 'linear-gradient(135deg,#0B1F33,#1E40AF)' },
      { initials: 'SL', name: 'Siti Liyana', role: 'Chief Financial Officer', grad: 'linear-gradient(135deg,#0F766E,#14B8A6)' },
      { initials: 'MK', name: 'Marcus Koh', role: 'Head of Group Treasury', grad: 'linear-gradient(135deg,#92400E,#D97706)' },
      { initials: 'NR', name: 'Nurul Rahman', role: 'Head of ALM & IRRBB', grad: 'linear-gradient(135deg,#3730A3,#6366F1)' },
      { initials: 'FH', name: 'Fareez Haikal', role: 'NTR Analytics & Reporting Lead', grad: 'linear-gradient(135deg,#065F46,#10B981)' },
    ];

    function renderAvatarFan(containerId) {
      const container = document.getElementById(containerId);
      if (!container) return;
      container.innerHTML = ALCO_MEMBERS.map((m) => `
        <div class="avatar-item" tabindex="0">
          <div class="avatar-disc" style="background:${m.grad};">
            ${m.initials}
            <span class="avatar-status" title="Active ALCO reviewer"></span>
          </div>
          <div class="avatar-tooltip">
            <strong>${m.name}</strong>
            <span>${m.role}</span>
          </div>
        </div>
      `).join('');

      container.addEventListener('click', () => {
        container.classList.toggle('fanned');
      });
    }
    renderAvatarFan('heroAvatarFan');
    renderAvatarFan('footerAvatarFan');

    /* =====================================================================
       HEADER & HERO TELEMETRY
       ===================================================================== */
    document.getElementById('topOprText').textContent = `BNM OPR ${DATA.meta.opr_pct.toFixed(2)}%`;
    document.getElementById('lineageDate').innerHTML = `<strong>Curve Source:</strong> ${DATA.meta.curve_source} (${DATA.meta.curve_date})`;

    const lcrScenarios = [...new Set(DATA.liquidity.filter(r => r.metric_group === 'LCR').map(r => r.scenario_name))];
    const scenSelect = document.getElementById('scenSelect');
    lcrScenarios.forEach((s) => {
      const opt = document.createElement('option');
      opt.value = s;
      opt.textContent = s;
      scenSelect.appendChild(opt);
    });

    const heroScenPillsEl = document.getElementById('heroScenPills');
    heroScenPillsEl.innerHTML = lcrScenarios.map((s) => {
      const short = s.split(' (')[0];
      return `<button class="scen-pill ${s === state.scenario ? 'active' : ''}" type="button" data-scen="${s}">${short}</button>`;
    }).join('');

    heroScenPillsEl.addEventListener('click', (e) => {
      const btn = e.target.closest('.scen-pill');
      if (!btn) return;
      setScenario(btn.dataset.scen, true);
    });

    document.getElementById('runStressDemoBtn').addEventListener('click', () => {
      const severe = lcrScenarios[lcrScenarios.length - 1];
      setScenario(severe, true);
      document.getElementById('workbench').scrollIntoView({ behavior: 'smooth', block: 'start' });
    });

    function renderHeroMetrics() {
      const lcrRow = DATA.liquidity.find(r => r.scenario_name === state.scenario && r.component_name === 'Headline LCR');
      const nsfrRow = DATA.liquidity.find(r => r.component_name === 'Headline NSFR');
      const worstEve = DATA.scenarios.reduce((a, b) => a.delta_eve_pct_tier1 < b.delta_eve_pct_tier1 ? a : b);
      const niiUp = DATA.scenarios.find(r => r.scenario_id === 'S1');

      renderOdometer(document.getElementById('heroOdoLcr'), `${fmt(lcrRow.ratio_pct)}%`);
      renderOdometer(document.getElementById('heroOdoNsfr'), `${fmt(nsfrRow.ratio_pct)}%`);
      renderOdometer(document.getElementById('heroOdoEve'), `${worstEve.delta_eve_pct_tier1 >= 0 ? '+' : ''}${fmt(worstEve.delta_eve_pct_tier1)}%`);
      renderOdometer(document.getElementById('heroOdoNii'), `+RM ${fmt(niiUp.delta_nii_12m_rm_m, 0)}m`);

      const buf = lcrRow.ratio_pct - 100;
      document.getElementById('heroLcrBuffer').textContent = `${buf >= 0 ? '+' : ''}${fmt(buf)}% vs 100% floor`;
      document.getElementById('heroLcrStatus').innerHTML = pill(lcrRow.alert_status);

      const regimePill = document.getElementById('heroRegimePill');
      if (lcrRow.alert_status === 'Red') {
        regimePill.className = 'pill red';
        regimePill.textContent = 'LCR Breach Detected';
      } else if (lcrRow.alert_status === 'Amber') {
        regimePill.className = 'pill amber';
        regimePill.textContent = 'Trigger Watch';
      } else {
        regimePill.className = 'pill green';
        regimePill.textContent = 'All Ratios Compliant';
      }

      heroScenPillsEl.querySelectorAll('.scen-pill').forEach((b) => {
        b.classList.toggle('active', b.dataset.scen === state.scenario);
      });

      const decodeMsg = lcrRow.alert_status === 'Red'
        ? `STRESS ALERT: ${state.scenario.split(' (')[0]} drops LCR to ${fmt(lcrRow.ratio_pct)}% — Contingency Funding Plan triggered`
        : `OPR ${DATA.meta.opr_pct.toFixed(2)}% · ${state.scenario.split(' (')[0]} LCR ${fmt(lcrRow.ratio_pct)}% · NSFR ${fmt(nsfrRow.ratio_pct)}% · Cut-off ${DATA.meta.report_date}`;
      decodeText(document.getElementById('heroDecodeText'), decodeMsg, 540);
    }

    /* =====================================================================
       9) CAROUSEL DEPTH — 3D PERSPECTIVE RISK SHOWCASE
       ===================================================================== */
    const CAROUSEL_SLIDES = [
      {
        kicker: 'Module 01 · Liquidity Stress',
        badge: 'Basel III LCR',
        badgeTone: 'green',
        title: '30-Day Stress Testing & HQLA Haircuts',
        desc: 'Simulates Base Case, Moderate Deposit Run, and Severe Wholesale Freeze with automated 15%/50% Level 2 haircuts, 40%/15% HQLA caps, and the 75% cash inflow cap.',
        stats: [
          { val: '142.92%', lbl: 'Base Case LCR' },
          { val: '92.24%', lbl: 'Severe Stress Breach' },
          { val: '116.17%', lbl: 'Structural NSFR' },
        ],
        targetTab: 'p2',
      },
      {
        kicker: 'Module 02 · Verified Market Benchmarks',
        badge: '15 Public Filings',
        badgeTone: 'green',
        title: 'Malaysian D-SIB Pillar 3 Liquidity Comparison',
        desc: 'Tracks 8 consecutive quarters of verified Maybank Group LCR & NSFR disclosures alongside CIMB, Public Bank, RHB, and Bank Negara Malaysia banking system aggregates.',
        stats: [
          { val: '154.8%', lbl: 'BNM System LCR' },
          { val: '146.0%', lbl: 'CIMB Bank Q4 25' },
          { val: '126.6%', lbl: 'Maybank Q3 26' },
        ],
        targetTab: 'p1',
      },
      {
        kicker: 'Module 03 · BCBS d368 Shocks',
        badge: '6 Yield Shocks',
        badgeTone: 'green',
        title: 'Economic Value of Equity vs. Earnings Trade-Off',
        desc: 'Evaluates all 6 standardized BCBS d368 interest rate shocks against the -15% Tier 1 Capital outlier threshold while modelling behavioral pass-through betas on CASA.',
        stats: [
          { val: '-6.84%', lbl: 'Worst ΔEVE (% T1)' },
          { val: '+RM 1.47bn', lbl: '12M ΔNII (+200bps)' },
          { val: 'RM 52.0bn', lbl: 'Tier 1 Capital Base' },
        ],
        targetTab: 'p3',
      },
      {
        kicker: 'Module 04 · Maturity Profile',
        badge: '8 Repricing Buckets',
        badgeTone: 'amber',
        title: 'Interest Rate Repricing Maturity Gap',
        desc: 'Maps RM 500bn of banking-book positions across 0–1M through >5Y buckets, exposing the +RM 28.1bn short-term asset-sensitive gap driving NII expansion on hikes.',
        stats: [
          { val: '+RM 28.1bn', lbl: '0–12M Cumul. Gap' },
          { val: '+RM 62.7bn', lbl: '3Y+ Long Fixed Gap' },
          { val: '40% Beta', lbl: 'Sticky Retail CASA' },
        ],
        targetTab: 'p3',
      },
      {
        kicker: 'Module 05 · Automated Controls',
        badge: '10 DQ Checks',
        badgeTone: 'red',
        title: 'Exception Quarantine & GL Reconciliation Gate',
        desc: 'Quarantines 5 corrupted sub-ledger accounts before calculation and flags the RM -12.50m Wholesale Unsecured Funding GL break within ±RM 0.01m tolerance.',
        stats: [
          { val: '3,945', lbl: 'Validated Accounts' },
          { val: '5 Rows', lbl: 'Auto-Quarantined' },
          { val: 'RM -12.5m', lbl: 'True GL Variance' },
        ],
        targetTab: 'p4',
      },
    ];

    const carouselStage = document.getElementById('carouselStage');
    const carouselDots = document.getElementById('carouselDots');

    function initCarousel() {
      carouselStage.innerHTML = CAROUSEL_SLIDES.map((s, idx) => `
        <article class="carousel-card" data-slide="${idx}">
          <div class="carousel-top">
            <span class="carousel-kicker">${s.kicker}</span>
            <span class="pill ${s.badgeTone}">${s.badge}</span>
          </div>
          <h3>${s.title}</h3>
          <p>${s.desc}</p>
          <div class="carousel-stat-row">
            ${s.stats.map(st => `<div class="carousel-stat"><strong>${st.val}</strong><span>${st.lbl}</span></div>`).join('')}
          </div>
          <button class="btn btn-secondary btn-sm carousel-jump" type="button" data-tab="${s.targetTab}">
            Inspect in Live Workbench →
          </button>
        </article>
      `).join('');

      carouselDots.innerHTML = CAROUSEL_SLIDES.map((_, idx) =>
        `<button class="carousel-dot" type="button" data-slide="${idx}" aria-label="Go to slide ${idx + 1}"></button>`
      ).join('');

      carouselStage.addEventListener('click', (e) => {
        const jumpBtn = e.target.closest('.carousel-jump');
        if (jumpBtn) {
          activateTab(jumpBtn.dataset.tab, true);
          document.getElementById('workbench').scrollIntoView({ behavior: 'smooth', block: 'start' });
          return;
        }
        const card = e.target.closest('.carousel-card');
        if (card) {
          const idx = Number(card.dataset.slide);
          if (idx !== state.carouselIdx) {
            state.carouselIdx = idx;
            updateCarousel();
          }
        }
      });

      carouselDots.addEventListener('click', (e) => {
        const dot = e.target.closest('.carousel-dot');
        if (!dot) return;
        state.carouselIdx = Number(dot.dataset.slide);
        updateCarousel();
      });

      document.getElementById('carouselPrev').addEventListener('click', () => {
        state.carouselIdx = (state.carouselIdx - 1 + CAROUSEL_SLIDES.length) % CAROUSEL_SLIDES.length;
        updateCarousel();
      });
      document.getElementById('carouselNext').addEventListener('click', () => {
        state.carouselIdx = (state.carouselIdx + 1) % CAROUSEL_SLIDES.length;
        updateCarousel();
      });

      // Pointer drag for carousel
      let startX = 0, dragging = false;
      carouselStage.addEventListener('pointerdown', (e) => {
        if (e.target.closest('button')) return;
        startX = e.clientX;
        dragging = true;
      });
      carouselStage.addEventListener('pointerup', (e) => {
        if (!dragging) return;
        dragging = false;
        const dx = e.clientX - startX;
        if (dx < -45) {
          state.carouselIdx = (state.carouselIdx + 1) % CAROUSEL_SLIDES.length;
          updateCarousel();
        } else if (dx > 45) {
          state.carouselIdx = (state.carouselIdx - 1 + CAROUSEL_SLIDES.length) % CAROUSEL_SLIDES.length;
          updateCarousel();
        }
      });

      updateCarousel();
    }

    function updateCarousel() {
      const n = CAROUSEL_SLIDES.length;
      const cards = carouselStage.querySelectorAll('.carousel-card');
      cards.forEach((card, i) => {
        let diff = i - state.carouselIdx;
        if (diff > Math.floor(n / 2)) diff -= n;
        if (diff < -Math.floor(n / 2)) diff += n;

        const abs = Math.abs(diff);
        const tx = diff * 54;
        const tz = -abs * 130;
        const ry = diff * -13;
        const sc = Math.max(0.72, 1 - abs * 0.13);
        const op = abs === 0 ? 1 : (abs === 1 ? 0.72 : 0.28);

        card.style.transform = `translateX(${tx}%) translateZ(${tz}px) rotateY(${ry}deg) scale(${sc})`;
        card.style.opacity = op;
        card.style.zIndex = 30 - abs * 10;
        card.style.filter = abs === 0 ? 'none' : `blur(${abs * 0.6}px)`;
        card.classList.toggle('is-center', abs === 0);
      });

      carouselDots.querySelectorAll('.carousel-dot').forEach((d, i) => {
        d.classList.toggle('active', i === state.carouselIdx);
      });
    }

    /* =====================================================================
       TAB NAVIGATION & QUERY PARAM SUPPORT (?page=p2&annotate=1)
       ===================================================================== */
    const TAB_DESCRIPTIONS = {
      p1: 'ALCO Executive Snapshot — Verified Maybank 8-quarter trend, Malaysian peer LCR benchmarks, and draggable KPI board.',
      p2: 'Liquidity Deep Dive — 30-day Basel III LCR stress scenarios, HQLA haircut schedule, and 1-year NSFR funding drivers.',
      p3: 'IRRBB Sensitivity & Repricing Gap — 8-bucket maturity mismatch and 6 standardized BCBS d368 yield curve shock tests.',
      p4: 'Data Governance & GL Controls — Swipe triage queue for quarantined accounts, 10 DQ checks, and ±RM 0.01m GL reconciliation.',
    };

    function activateTab(tabId, animateDecode = false) {
      if (!document.getElementById(tabId)) return;
      state.activeTab = tabId;
      document.querySelectorAll('.tab-btn').forEach((b) => {
        const active = b.dataset.tab === tabId;
        b.classList.toggle('active', active);
        b.setAttribute('aria-selected', String(active));
      });
      document.querySelectorAll('.page').forEach((p) => p.classList.toggle('active', p.id === tabId));
      if (animateDecode) {
        decodeText(document.getElementById('workbenchDecodeSub'), TAB_DESCRIPTIONS[tabId], 440);
      }
      if (tabId === 'p4') {
        requestAnimationFrame(() => {
          document.querySelectorAll('#dqTable .check-seal.should-draw').forEach((s, i) => {
            setTimeout(() => s.classList.add('drawn'), i * 55);
          });
        });
      }
    }

    document.querySelectorAll('.tab-btn').forEach((btn) => {
      btn.addEventListener('click', () => activateTab(btn.dataset.tab, true));
    });

    /* =====================================================================
       4) DRAG LIFT KPI BOARD + 2) NUMBER ODOMETERS
       ===================================================================== */
    function getKpiDefinitions() {
      const lcrRow = DATA.liquidity.find(r => r.scenario_name === state.scenario && r.component_name === 'Headline LCR');
      const nsfrRow = DATA.liquidity.find(r => r.component_name === 'Headline NSFR');
      const worstEve = DATA.scenarios.reduce((a, b) => a.delta_eve_pct_tier1 < b.delta_eve_pct_tier1 ? a : b);
      const niiUp = DATA.scenarios.find(r => r.scenario_id === 'S1');
      const dqPass = state.verifiedControls.size;
      const dqPct = (100 * dqPass / DATA.dq.length).toFixed(1);

      return {
        lcr: {
          label: `Headline LCR (${state.scenario.split(' (')[0]})`,
          val: `${fmt(lcrRow.ratio_pct)}%`,
          foot: `Buffer: ${(lcrRow.ratio_pct - 100) >= 0 ? '+' : ''}${fmt(lcrRow.ratio_pct - 100)}%`,
          status: lcrRow.alert_status,
        },
        nsfr: {
          label: 'Headline NSFR (Base)',
          val: `${fmt(nsfrRow.ratio_pct)}%`,
          foot: `ASF RM ${fmt(nsfrRow.gross_rm_m / 1000, 1)}bn / RSF ${fmt(nsfrRow.weighted_rm_m / 1000, 1)}bn`,
          status: nsfrRow.alert_status,
        },
        eve: {
          label: 'Worst ΔEVE (% Tier 1)',
          val: `${worstEve.delta_eve_pct_tier1 >= 0 ? '+' : ''}${fmt(worstEve.delta_eve_pct_tier1)}%`,
          foot: `${worstEve.scenario_id} vs -15% Limit`,
          status: worstEve.alert_status,
        },
        nii: {
          label: '12M ΔNII (+200 bps)',
          val: `+RM ${fmt(niiUp.delta_nii_12m_rm_m, 0)}m`,
          foot: 'Asset-sensitive 0–12M gap',
          status: 'Green',
        },
        dq: {
          label: 'DQ Control Pass Rate',
          val: `${dqPct}%`,
          foot: `${dqPass}/${DATA.dq.length} Verified · ${DATA.exceptions.length} Quarantined`,
          status: dqPass === DATA.dq.length ? 'Green' : 'Amber',
        },
      };
    }

    const kpiGridEl = document.getElementById('kpiGrid');

    function renderKpiBoard(forceRebuild = false) {
      const defs = getKpiDefinitions();
      const existing = kpiGridEl.querySelectorAll('.kpi-card');

      if (!forceRebuild && existing.length === state.kpiOrder.length) {
        state.kpiOrder.forEach((id) => {
          const card = kpiGridEl.querySelector(`.kpi-card[data-kpi-id="${id}"]`);
          if (!card) return;
          const d = defs[id];
          card.querySelector('.kpi-label').textContent = d.label;
          renderOdometer(card.querySelector('.kpi-val'), d.val);
          card.querySelector('.kpi-foot-text').textContent = d.foot;
          card.querySelector('.kpi-foot-pill').innerHTML = pill(d.status);
        });
        return;
      }

      kpiGridEl.innerHTML = state.kpiOrder.map((id) => {
        const d = defs[id];
        return `
          <div class="kpi-card" data-kpi-id="${id}">
            <div class="kpi-head">
              <span class="kpi-label">${d.label}</span>
              <span class="drag-grip" title="Drag to reorder" aria-hidden="true">⋮⋮</span>
            </div>
            <div class="kpi-val"></div>
            <div class="kpi-foot">
              <span class="kpi-foot-text">${d.foot}</span>
              <span class="kpi-foot-pill">${pill(d.status)}</span>
            </div>
          </div>
        `;
      }).join('');

      state.kpiOrder.forEach((id) => {
        const card = kpiGridEl.querySelector(`.kpi-card[data-kpi-id="${id}"]`);
        renderOdometer(card.querySelector('.kpi-val'), defs[id].val);
        attachDragLift(card);
      });
    }

    function attachDragLift(card) {
      card.addEventListener('pointerdown', (e) => {
        if (e.button !== 0 && e.pointerType === 'mouse') return;
        const startX = e.clientX;
        const startY = e.clientY;
        let active = false;
        let ghost = null;
        let offsetX = 0, offsetY = 0, lastX = startX;
        let moved = false;

        const onMove = (ev) => {
          const dx = ev.clientX - startX;
          const dy = ev.clientY - startY;
          if (!active && Math.hypot(dx, dy) > 6) {
            active = true;
            const rect = card.getBoundingClientRect();
            offsetX = startX - rect.left;
            offsetY = startY - rect.top;

            ghost = card.cloneNode(true);
            ghost.classList.add('is-dragging');
            ghost.style.width = `${rect.width}px`;
            ghost.style.height = `${rect.height}px`;
            ghost.style.left = `${rect.left}px`;
            ghost.style.top = `${rect.top}px`;
            ghost.style.transform = 'scale(1.038)';
            document.body.appendChild(ghost);
            card.classList.add('is-placeholder');
          }
          if (!active || !ghost) return;

          const vx = ev.clientX - lastX;
          lastX = ev.clientX;
          const tilt = Math.max(-2.6, Math.min(2.6, vx * 0.22));
          const x = ev.clientX - offsetX;
          const y = ev.clientY - offsetY;
          ghost.style.left = `${x}px`;
          ghost.style.top = `${y}px`;
          ghost.style.transform = `scale(1.038) rotate(${tilt.toFixed(2)}deg)`;

          // Find target sibling card for FLIP reorder
          const siblings = [...kpiGridEl.querySelectorAll('.kpi-card:not(.is-placeholder)')];
          for (const sib of siblings) {
            const r = sib.getBoundingClientRect();
            if (ev.clientX > r.left && ev.clientX < r.right && ev.clientY > r.top && ev.clientY < r.bottom) {
              const firstRects = new Map([...kpiGridEl.children].map(c => [c, c.getBoundingClientRect()]));
              const cardIdx = [...kpiGridEl.children].indexOf(card);
              const sibIdx = [...kpiGridEl.children].indexOf(sib);
              if (cardIdx < sibIdx) {
                kpiGridEl.insertBefore(card, sib.nextSibling);
              } else {
                kpiGridEl.insertBefore(card, sib);
              }
              moved = true;

              // FLIP animation on siblings
              [...kpiGridEl.children].forEach((el) => {
                if (el === card) return;
                const prev = firstRects.get(el);
                const next = el.getBoundingClientRect();
                const invX = prev.left - next.left;
                const invY = prev.top - next.top;
                if (invX || invY) {
                  el.style.transition = 'none';
                  el.style.transform = `translate(${invX}px, ${invY}px)`;
                  requestAnimationFrame(() => {
                    el.style.transition = 'transform 280ms cubic-bezier(0.22, 1, 0.36, 1)';
                    el.style.transform = '';
                  });
                }
              });
              break;
            }
          }
        };

        const onUp = () => {
          window.removeEventListener('pointermove', onMove);
          window.removeEventListener('pointerup', onUp);
          window.removeEventListener('pointercancel', onUp);
          if (!active) return;

          const targetRect = card.getBoundingClientRect();
          if (ghost) {
            ghost.style.transition = 'left 220ms cubic-bezier(0.22,1,0.36,1), top 220ms cubic-bezier(0.22,1,0.36,1), transform 220ms cubic-bezier(0.22,1,0.36,1), box-shadow 220ms ease';
            ghost.style.left = `${targetRect.left}px`;
            ghost.style.top = `${targetRect.top}px`;
            ghost.style.transform = 'scale(1) rotate(0deg)';
            setTimeout(() => {
              ghost.remove();
              card.classList.remove('is-placeholder');
            }, 220);
          } else {
            card.classList.remove('is-placeholder');
          }

          if (moved) {
            state.kpiOrder = [...kpiGridEl.children].map(el => el.dataset.kpiId);
            try { localStorage.setItem('ntr-kpi-order', JSON.stringify(state.kpiOrder)); } catch (_) {}
            pushToast({
              title: 'Executive KPI Layout Saved',
              message: 'Your custom ALCO card order has been updated.',
              tone: 'green',
              duration: 3000,
            });
          }
        };

        window.addEventListener('pointermove', onMove);
        window.addEventListener('pointerup', onUp);
        window.addEventListener('pointercancel', onUp);
      });
    }

    document.getElementById('resetKpiOrderBtn').addEventListener('click', () => {
      state.kpiOrder = ['lcr', 'nsfr', 'eve', 'nii', 'dq'];
      try { localStorage.removeItem('ntr-kpi-order'); } catch (_) {}
      renderKpiBoard(true);
      pushToast({
        title: 'KPI Board Reset',
        message: 'Restored default Basel III executive card order.',
        tone: 'info',
        duration: 2800,
      });
    });

    /* =====================================================================
       SCENARIO SWITCHING (SYNCS HERO, KPI ODOMETERS, TABLES & TOASTS)
       ===================================================================== */
    function setScenario(nextScenario, notify = false) {
      state.scenario = nextScenario;
      scenSelect.value = nextScenario;
      renderHeroMetrics();
      renderKpiBoard(false);
      renderLcrDetailTable();

      if (notify) {
        const lcrRow = DATA.liquidity.find(r => r.scenario_name === nextScenario && r.component_name === 'Headline LCR');
        const isBreach = lcrRow.alert_status === 'Red';
        pushToast({
          title: isBreach ? `Liquidity Breach: ${fmt(lcrRow.ratio_pct)}% LCR` : `Scenario Applied: ${nextScenario.split(' (')[0]}`,
          message: isBreach
            ? 'Severe Wholesale Freeze breaches the 100% BNM regulatory floor. Activate ALCO contingency funding.'
            : `30-day LCR rolled to ${fmt(lcrRow.ratio_pct)}% (HQLA RM ${fmt(lcrRow.gross_rm_m / 1000, 1)}bn).`,
          tone: isBreach ? 'red' : 'green',
        });
      }
    }

    scenSelect.addEventListener('change', (e) => setScenario(e.target.value, true));

    function renderLcrDetailTable() {
      const rows = DATA.liquidity.filter(r => r.metric_group === 'LCR' && r.scenario_name === state.scenario);
      document.getElementById('lcrScheduleTitle').textContent = `LCR Component Breakdown — ${state.scenario.split(' (')[0]}`;
      document.getElementById('lcrDetailTable').innerHTML = `
        <thead>
          <tr>
            <th>Component</th>
            <th class="num">Gross / Numerator (RM m)</th>
            <th class="num">Weighted / Denominator (RM m)</th>
            <th class="num">Ratio (%)</th>
            <th class="center">Status</th>
          </tr>
        </thead>
        <tbody>
          ${rows.map((r) => `
            <tr class="${r.component_name === 'Headline LCR' ? 'row-highlight' : ''}">
              <td>${r.component_name}</td>
              <td class="num">${fmt(r.gross_rm_m)}</td>
              <td class="num">${fmt(r.weighted_rm_m)}</td>
              <td class="num">${r.ratio_pct !== null ? fmt(r.ratio_pct) + '%' : '—'}</td>
              <td class="center">${r.alert_status ? pill(r.alert_status) : '—'}</td>
            </tr>
          `).join('')}
        </tbody>`;
    }

    /* =====================================================================
       PAGE 1: MAYBANK 8-QUARTER VERIFIED SVG TREND + PEER BARS
       ===================================================================== */
    function renderMaybankTrend() {
      const mb = DATA.pillar3.filter(r => r.bank_name === 'Maybank Group').sort((a, b) => a.quarter_sort - b.quarter_sort);
      const W = 680, H = 310, pad = { l: 58, r: 28, t: 28, b: 48 };
      const minY = 94, maxY = 152;
      const xAt = i => pad.l + (i / (mb.length - 1)) * (W - pad.l - pad.r);
      const yAt = v => pad.t + (1 - (v - minY) / (maxY - minY)) * (H - pad.t - pad.b);

      let grid = '';
      [100, 115, 130, 145].forEach((v) => {
        const y = yAt(v);
        const col = v === 100 ? 'var(--red)' : (v === 115 ? 'var(--gold)' : 'var(--border)');
        const dash = v === 100 ? '6,5' : (v === 115 ? '3,4' : '');
        grid += `<line x1="${pad.l}" y1="${y}" x2="${W - pad.r}" y2="${y}" stroke="${col}" stroke-width="${v === 100 ? 1.8 : 1.1}" stroke-dasharray="${dash}" />`;
        grid += `<text x="${pad.l - 12}" y="${y + 5}" text-anchor="end" font-size="13" font-weight="600" fill="var(--ink-muted)">${v}%</text>`;
      });

      const lcrPts = mb.map((r, i) => `${xAt(i)},${yAt(r.lcr_pct)}`).join(' ');
      const nsfrPts = mb.map((r, i) => r.nsfr_pct !== null ? `${xAt(i)},${yAt(r.nsfr_pct)}` : null).filter(Boolean).join(' ');

      let dots = '';
      mb.forEach((r, i) => {
        const x = xAt(i), yl = yAt(r.lcr_pct);
        const tip = `${r.report_quarter}: LCR ${r.lcr_pct.toFixed(1)}%${r.nsfr_pct !== null ? ` · NSFR ${r.nsfr_pct.toFixed(1)}%` : ''}`;
        dots += `<circle cx="${x}" cy="${yl}" r="6" fill="var(--steel)" stroke="var(--surface)" stroke-width="2" class="svg-hit" data-tip="${tip}" />`;
        if (i === 0 || i === 3 || i === mb.length - 1) {
          dots += `<text x="${x}" y="${yl - 13}" text-anchor="middle" font-size="13" font-weight="700" fill="var(--ink)">${r.lcr_pct.toFixed(1)}%</text>`;
        }
        if (r.nsfr_pct !== null) {
          const yn = yAt(r.nsfr_pct);
          dots += `<rect x="${x - 5}" y="${yn - 5}" width="10" height="10" rx="2" fill="var(--teal)" stroke="var(--surface)" stroke-width="2" class="svg-hit" data-tip="${tip}" />`;
          if (i === 0 || i === 3 || i === mb.length - 2) {
            dots += `<text x="${x}" y="${yn + 22}" text-anchor="middle" font-size="13" font-weight="700" fill="var(--teal)">${r.nsfr_pct.toFixed(1)}%</text>`;
          }
        }
        dots += `<text x="${x}" y="${H - 14}" text-anchor="middle" font-size="13" font-weight="600" fill="var(--ink-muted)">${r.report_quarter.replace('20', "'")}</text>`;
      });

      const host = document.getElementById('mbTrendChart');
      host.innerHTML = `
        <div class="chart-tooltip" id="mbTip"></div>
        <svg viewBox="0 0 ${W} ${H}">
          ${grid}
          <polyline fill="none" stroke="var(--steel)" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" points="${lcrPts}" />
          <polyline fill="none" stroke="var(--teal)" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" points="${nsfrPts}" />
          ${dots}
        </svg>
        <div class="chart-legend">
          <span><strong style="color:var(--steel);">●</strong> Group LCR (%)</span>
          <span><strong style="color:var(--teal);">■</strong> Group NSFR (%)</span>
          <span><strong style="color:var(--red);">---</strong> 100% BNM Floor</span>
          <span><strong style="color:var(--gold);">···</strong> 115% Internal Trigger</span>
        </div>`;

      bindSvgTooltips(host, document.getElementById('mbTip'));
    }

    function bindSvgTooltips(host, tipEl) {
      host.querySelectorAll('.svg-hit').forEach((node) => {
        node.style.cursor = 'pointer';
        node.addEventListener('pointerenter', () => {
          tipEl.textContent = node.dataset.tip;
          const hostRect = host.getBoundingClientRect();
          const r = node.getBoundingClientRect();
          tipEl.style.left = `${r.left - hostRect.left + r.width / 2}px`;
          tipEl.style.top = `${r.top - hostRect.top}px`;
          tipEl.classList.add('show');
        });
        node.addEventListener('pointerleave', () => tipEl.classList.remove('show'));
      });
    }

    function renderPeerBars() {
      const picks = [
        ['BNM Banking System', 'Q4 2025', '#64748B'],
        ['CIMB Bank Berhad', 'Q4 2025', '#2563EB'],
        ['Maybank Group', 'Q4 2025', '#D99B00'],
        ['RHB Bank Group', 'Q4 2025', '#3B82F6'],
        ['CIMB Islamic Bank', 'Q4 2025', '#3B82F6'],
        ['Public Bank Group', 'Q4 2024', '#3B82F6'],
        ['Maybank Group', 'Q3 2026', '#0F766E'],
      ];
      const maxV = 170;
      const refPct = (100 / maxV) * 100;
      document.getElementById('peerBars').innerHTML = picks.map(([b, q, col]) => {
        const row = DATA.pillar3.find(r => r.bank_name === b && r.report_quarter === q);
        if (!row) return '';
        const pct = (row.lcr_pct / maxV) * 100;
        return `
          <div class="bar-row">
            <div class="bar-name"><strong>${b}</strong><span>${q}</span></div>
            <div class="bar-track">
              <div class="bar-ref" style="left:${refPct}%"></div>
              <div class="bar-fill" style="width:${pct}%;background:${col};"></div>
            </div>
            <div class="bar-val">${row.lcr_pct.toFixed(1)}%</div>
          </div>`;
      }).join('');
    }

    /* =====================================================================
       PAGE 2: LIQUIDITY STRESS BARS + NSFR BARS
       ===================================================================== */
    function renderLiquidityPage() {
      const heads = DATA.liquidity.filter(r => r.metric_group === 'LCR' && r.component_name === 'Headline LCR');
      const maxV = 165;
      const refPct = (100 / maxV) * 100;

      const lcrHost = document.getElementById('lcrStressBars');
      lcrHost.innerHTML = heads.map((r) => {
        const col = r.alert_status === 'Green' ? 'var(--green)' : (r.alert_status === 'Amber' ? 'var(--amber)' : 'var(--red)');
        return `
          <div class="bar-row interactive" data-scen="${r.scenario_name}">
            <div class="bar-name">
              <strong>${r.scenario_name.split(' (')[0]}</strong>
              <span>HQLA RM ${fmt(r.gross_rm_m / 1000, 1)}bn</span>
            </div>
            <div class="bar-track" style="height:20px;">
              <div class="bar-ref" style="left:${refPct}%"></div>
              <div class="bar-fill" style="width:${(r.ratio_pct / maxV) * 100}%;background:${col};"></div>
            </div>
            <div class="bar-val">${fmt(r.ratio_pct)}%</div>
          </div>`;
      }).join('');

      lcrHost.addEventListener('click', (e) => {
        const row = e.target.closest('.bar-row');
        if (row) setScenario(row.dataset.scen, true);
      });

      const nsfrRows = DATA.liquidity
        .filter(r => r.metric_group === 'NSFR' && (r.component_name.startsWith('ASF:') || r.component_name.startsWith('RSF:')) && r.weighted_rm_m > 100)
        .sort((a, b) => b.weighted_rm_m - a.weighted_rm_m);
      const maxN = Math.max(...nsfrRows.map(r => r.weighted_rm_m)) * 1.1;

      document.getElementById('nsfrBars').innerHTML = nsfrRows.map((r) => {
        const isAsf = r.component_name.startsWith('ASF:');
        const cleanName = r.component_name.replace(/^ASF:\s*|^RSF:\s*/, '');
        return `
          <div class="bar-row">
            <div class="bar-name">
              <strong>${cleanName}</strong>
              <span>${isAsf ? 'Available Stable Funding' : 'Required Stable Funding'}</span>
            </div>
            <div class="bar-track">
              <div class="bar-fill" style="width:${(r.weighted_rm_m / maxN) * 100}%;background:${isAsf ? 'var(--teal)' : 'var(--steel)'};"></div>
            </div>
            <div class="bar-val">RM ${fmt(r.weighted_rm_m / 1000, 1)}bn</div>
          </div>`;
      }).join('');
    }

    /* =====================================================================
       PAGE 3: IRRBB REPRICING GAP + 6-SCENARIO INSPECTOR
       ===================================================================== */
    function selectIrrbbScenario(scenId, notify = false) {
      const s = DATA.scenarios.find(r => r.scenario_id === scenId) || DATA.scenarios[0];
      state.irrbbId = s.scenario_id;

      renderOdometer(document.getElementById('irrbbOdoEve'), `${s.delta_eve_pct_tier1 >= 0 ? '+' : ''}${fmt(s.delta_eve_pct_tier1)}%`);
      renderOdometer(document.getElementById('irrbbOdoNii'), `${s.delta_nii_12m_rm_m >= 0 ? '+' : ''}RM ${fmt(s.delta_nii_12m_rm_m, 0)}m`);

      const narrative = `${s.scenario_id} (${s.scenario_name}): Short ${s.short_shock_bps >= 0 ? '+' : ''}${s.short_shock_bps}bps / Long ${s.long_shock_bps >= 0 ? '+' : ''}${s.long_shock_bps}bps — ΔEVE RM ${fmt(s.delta_eve_rm_m, 0)}m (${s.alert_status} vs -15% limit).`;
      decodeText(document.getElementById('irrbbDecodeInsight'), narrative, 480);

      document.querySelectorAll('#irrbbTable tbody tr').forEach((tr) => {
        tr.classList.toggle('row-highlight', tr.dataset.scenId === s.scenario_id);
      });

      if (notify) {
        pushToast({
          title: `IRRBB Shock ${s.scenario_id} Loaded`,
          message: `ΔEVE ${s.delta_eve_pct_tier1 >= 0 ? '+' : ''}${fmt(s.delta_eve_pct_tier1)}% Tier 1 · 12M ΔNII ${s.delta_nii_12m_rm_m >= 0 ? '+' : ''}RM ${fmt(s.delta_nii_12m_rm_m, 0)}m`,
          tone: 'info',
          duration: 3200,
        });
      }
    }

    function renderIRRBB() {
      const g = [...DATA.gap].sort((a, b) => a.bucket_order - b.bucket_order);
      const W = 680, H = 320, pad = { l: 56, r: 28, t: 28, b: 48 };
      const maxB = 165, minG = -25, maxG = 65;
      const slotW = (W - pad.l - pad.r) / g.length;
      const yBar = v => pad.t + (1 - v / maxB) * (H - pad.t - pad.b);
      const yGap = v => pad.t + (1 - (v - minG) / (maxG - minG)) * (H - pad.t - pad.b);

      let grid = '', bars = '', linePts = [], dots = '';
      [0, 50, 100, 150].forEach((v) => {
        const y = yBar(v);
        grid += `<line x1="${pad.l}" y1="${y}" x2="${W - pad.r}" y2="${y}" stroke="var(--border)" />`;
        grid += `<text x="${pad.l - 10}" y="${y + 5}" text-anchor="end" font-size="13" font-weight="600" fill="var(--ink-muted)">${v}</text>`;
      });

      g.forEach((r, i) => {
        const cx = pad.l + (i + 0.5) * slotW;
        const a = r.assets_rm_m / 1000, l = r.liabilities_rm_m / 1000, c = r.cumulative_gap_rm_m / 1000;
        const bw = slotW * 0.34;
        const tip = `${r.time_bucket}: Assets RM ${a.toFixed(1)}bn · Liab RM ${l.toFixed(1)}bn · Cumul Gap ${c >= 0 ? '+' : ''}RM ${c.toFixed(1)}bn`;
        bars += `<rect x="${cx - bw - 1.5}" y="${yBar(a)}" width="${bw}" height="${yBar(0) - yBar(a)}" fill="var(--steel)" rx="4" class="svg-hit" data-tip="${tip}" />`;
        bars += `<rect x="${cx + 1.5}" y="${yBar(l)}" width="${bw}" height="${yBar(0) - yBar(l)}" fill="var(--teal)" opacity="0.65" rx="4" class="svg-hit" data-tip="${tip}" />`;
        bars += `<text x="${cx}" y="${H - 14}" text-anchor="middle" font-size="13" font-weight="600" fill="var(--ink-muted)">${r.time_bucket}</text>`;

        const yg = yGap(c);
        linePts.push(`${cx},${yg}`);
        dots += `<circle cx="${cx}" cy="${yg}" r="5.5" fill="var(--gold)" stroke="var(--surface)" stroke-width="2" class="svg-hit" data-tip="${tip}" />`;
      });

      const gapHost = document.getElementById('gapChart');
      gapHost.innerHTML = `
        <div class="chart-tooltip" id="gapTip"></div>
        <svg viewBox="0 0 ${W} ${H}">
          ${grid} ${bars}
          <polyline fill="none" stroke="var(--gold)" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" points="${linePts.join(' ')}" />
          ${dots}
        </svg>
        <div class="chart-legend">
          <span><strong style="color:var(--steel);">■</strong> Assets (RM bn)</span>
          <span><strong style="color:var(--teal);">■</strong> Liabilities (RM bn)</span>
          <span><strong style="color:var(--gold);">●</strong> Cumulative Gap (RM bn)</span>
        </div>`;
      bindSvgTooltips(gapHost, document.getElementById('gapTip'));

      const minE = -18, maxE = 12, span = maxE - minE;
      const zeroPct = ((0 - minE) / span) * 100;
      const limPct = ((-15 - minE) / span) * 100;
      const eveHost = document.getElementById('eveBars');
      eveHost.innerHTML = DATA.scenarios.map((s) => {
        const v = s.delta_eve_pct_tier1;
        const left = v < 0 ? ((v - minE) / span) * 100 : zeroPct;
        const width = (Math.abs(v) / span) * 100;
        const col = v <= -15 ? 'var(--red)' : (v < 0 ? 'var(--steel)' : 'var(--green)');
        return `
          <div class="bar-row interactive" data-scen-id="${s.scenario_id}">
            <div class="bar-name"><strong>${s.scenario_id}</strong><span>${s.scenario_name.split(' (')[0]}</span></div>
            <div class="bar-track" style="height:20px;">
              <div class="bar-ref" style="left:${limPct}%;" title="-15% BCBS Outlier Limit"></div>
              <div style="position:absolute;top:0;bottom:0;left:${zeroPct}%;width:1.5px;background:var(--ink-muted);"></div>
              <div style="position:absolute;top:2px;bottom:2px;left:${left}%;width:${width}%;background:${col};border-radius:6px;"></div>
            </div>
            <div class="bar-val">${v >= 0 ? '+' : ''}${fmt(v)}%</div>
          </div>`;
      }).join('');

      eveHost.addEventListener('click', (e) => {
        const row = e.target.closest('.bar-row');
        if (row) selectIrrbbScenario(row.dataset.scenId, true);
      });

      const tbl = document.getElementById('irrbbTable');
      tbl.innerHTML = `
        <thead>
          <tr>
            <th>ID</th>
            <th>BCBS d368 Scenario</th>
            <th class="num">Short / Long (bps)</th>
            <th class="num">ΔEVE (RM m)</th>
            <th class="num">ΔEVE (% Tier 1)</th>
            <th class="num">12M ΔNII (RM m)</th>
            <th class="center">Status</th>
          </tr>
        </thead>
        <tbody>
          ${DATA.scenarios.map((s) => `
            <tr data-scen-id="${s.scenario_id}" style="cursor:pointer;">
              <td><strong>${s.scenario_id}</strong></td>
              <td>${s.scenario_name}</td>
              <td class="num">${s.short_shock_bps >= 0 ? '+' : ''}${s.short_shock_bps} / ${s.long_shock_bps >= 0 ? '+' : ''}${s.long_shock_bps}</td>
              <td class="num">${s.delta_eve_rm_m >= 0 ? '+' : ''}${fmt(s.delta_eve_rm_m)}</td>
              <td class="num"><strong>${s.delta_eve_pct_tier1 >= 0 ? '+' : ''}${fmt(s.delta_eve_pct_tier1)}%</strong></td>
              <td class="num" style="color:${s.delta_nii_12m_rm_m >= 0 ? 'var(--green)' : 'var(--red)'};font-weight:700;">${s.delta_nii_12m_rm_m >= 0 ? '+' : ''}${fmt(s.delta_nii_12m_rm_m)}</td>
              <td class="center">${pill(s.alert_status)}</td>
            </tr>
          `).join('')}
        </tbody>`;

      tbl.querySelector('tbody').addEventListener('click', (e) => {
        const tr = e.target.closest('tr');
        if (tr) selectIrrbbScenario(tr.dataset.scenId, true);
      });

      selectIrrbbScenario(state.irrbbId, false);
    }

    /* =====================================================================
       PAGE 4: 7) SWIPE ACTIONS + 8) CHECKMARK DRAW + 10) DELETE COLLAPSE
       ===================================================================== */
    function buildTriageItems() {
      const exItems = DATA.exceptions.map((r) => ({
        uid: r.account_id,
        badge: 'Quarantined Account',
        tone: 'red',
        title: `${r.product_type} · RM ${fmt(r.book_value_rm_m)}m`,
        desc: `${r.dq_error_reason} (Repricing: ${r.repricing_date || 'NULL'} · Maturity: ${r.maturity_date || '—'})`,
      }));
      const glBreak = DATA.recon.find(r => r.product_type === 'Wholesale Unsecured Funding');
      if (glBreak && Math.abs(glBreak.variance_rm_m) > 0.01) {
        exItems.push({
          uid: 'GL-BRK-WS',
          badge: 'True GL Variance',
          tone: 'amber',
          title: `${glBreak.product_type} · Variance RM ${fmt(glBreak.variance_rm_m)}m`,
          desc: `GL Control RM ${fmt(glBreak.gl_balance_rm_m)}m vs Sub-Ledger RM ${fmt(glBreak.subledger_rm_m)}m exceeds ±RM 0.01m tolerance.`,
        });
      }
      return exItems;
    }

    const ALL_TRIAGE = buildTriageItems();
    const triageListEl = document.getElementById('triageList');

    function updateTriageCounter() {
      const openCount = ALL_TRIAGE.filter(it => !state.dismissedIds.has(it.uid)).length;
      renderOdometer(document.getElementById('triageOdoCount'), String(openCount));
    }

    function renderTriageQueue() {
      const visible = ALL_TRIAGE.filter(it => !state.dismissedIds.has(it.uid));
      updateTriageCounter();

      if (visible.length === 0) {
        triageListEl.innerHTML = `<div class="triage-empty">All exception and GL reconciliation items have been triaged for this ALCO cycle. Click <strong>Restore All Items</strong> to replay swipe and collapse transitions.</div>`;
        return;
      }

      triageListEl.innerHTML = visible.map((it) => `
        <div class="collapse-wrap" data-uid="${it.uid}">
          <div class="collapse-inner">
            <div class="swipe-item">
              <div class="swipe-trays" aria-hidden="true">
                <div class="swipe-tray left">✓ Resolve &amp; Sign-Off</div>
                <div class="swipe-tray right">Quarantine &amp; Dismiss ✕</div>
              </div>
              <div class="swipe-card">
                <div>
                  <div class="swipe-meta">
                    <span class="swipe-id">${it.uid}</span>
                    ${pill(it.tone === 'red' ? 'Fail' : 'Warn')}
                    <span style="font-size:13.5px;color:var(--ink-muted);font-weight:600;">${it.badge}</span>
                  </div>
                  <div class="swipe-title">${it.title}</div>
                  <div class="swipe-desc">${it.desc}</div>
                </div>
                <div class="swipe-actions-inline">
                  <span class="check-seal row-seal" aria-hidden="true">
                    <svg viewBox="0 0 32 32">
                      <circle class="check-ring" cx="16" cy="16" r="13"></circle>
                      <path class="check-path" d="M10 16.5 L14.5 21 L22.5 12"></path>
                    </svg>
                  </span>
                  <button class="btn btn-secondary btn-sm btn-resolve" type="button">Resolve</button>
                  <button class="btn btn-secondary btn-sm btn-dismiss" type="button">Dismiss</button>
                </div>
              </div>
            </div>
          </div>
        </div>
      `).join('');

      triageListEl.querySelectorAll('.collapse-wrap').forEach(attachSwipeAndCollapse);
    }

    function executeCollapseAction(wrap, uid, actionType) {
      const card = wrap.querySelector('.swipe-card');
      const seal = wrap.querySelector('.row-seal');
      const isResolve = actionType === 'resolve';

      if (isResolve && seal) {
        card.style.transform = 'translateX(0)';
        seal.classList.add('drawn');
      } else {
        card.style.transform = 'translateX(-110px)';
        card.style.opacity = '0.3';
      }

      const delayBeforeCollapse = isResolve ? 430 : 120;
      setTimeout(() => {
        wrap.classList.add('is-collapsing');
        state.dismissedIds.add(uid);
        updateTriageCounter();

        setTimeout(() => {
          wrap.remove();
          if (triageListEl.children.length === 0) renderTriageQueue();
        }, 380);

        pushToast({
          title: isResolve ? `Resolved & Signed Off: ${uid}` : `Quarantined & Dismissed: ${uid}`,
          message: isResolve
            ? 'Remediation verified with audit trail entry.'
            : 'Exception isolated from regulatory ratio engine.',
          tone: isResolve ? 'green' : 'amber',
          undoLabel: 'Undo',
          onUndo: () => {
            state.dismissedIds.delete(uid);
            renderTriageQueue();
            pushToast({
              title: `Restored ${uid}`,
              message: 'Exception returned to active triage queue.',
              tone: 'info',
              duration: 2800,
            });
          },
        });
      }, delayBeforeCollapse);
    }

    function attachSwipeAndCollapse(wrap) {
      const uid = wrap.dataset.uid;
      const card = wrap.querySelector('.swipe-card');

      wrap.querySelector('.btn-resolve').addEventListener('click', (e) => {
        e.stopPropagation();
        executeCollapseAction(wrap, uid, 'resolve');
      });
      wrap.querySelector('.btn-dismiss').addEventListener('click', (e) => {
        e.stopPropagation();
        executeCollapseAction(wrap, uid, 'dismiss');
      });

      let startX = 0, startY = 0, dx = 0, tracking = false, lockedHorizontal = false;
      card.addEventListener('pointerdown', (e) => {
        if (e.target.closest('button')) return;
        startX = e.clientX;
        startY = e.clientY;
        dx = 0;
        tracking = true;
        lockedHorizontal = false;
        card.setPointerCapture(e.pointerId);
      });

      card.addEventListener('pointermove', (e) => {
        if (!tracking) return;
        const rawX = e.clientX - startX;
        const rawY = e.clientY - startY;
        if (!lockedHorizontal) {
          if (Math.abs(rawY) > Math.abs(rawX) && Math.abs(rawY) > 10) {
            tracking = false;
            return;
          }
          if (Math.abs(rawX) > 8) {
            lockedHorizontal = true;
            card.classList.add('is-swiping');
          }
        }
        if (lockedHorizontal) {
          dx = Math.max(-165, Math.min(165, rawX));
          card.style.transform = `translateX(${dx}px)`;
        }
      });

      const endSwipe = () => {
        if (!tracking) return;
        tracking = false;
        card.classList.remove('is-swiping');
        if (dx >= 86) {
          executeCollapseAction(wrap, uid, 'resolve');
        } else if (dx <= -86) {
          executeCollapseAction(wrap, uid, 'dismiss');
        } else {
          card.style.transform = 'translateX(0)';
        }
      };
      card.addEventListener('pointerup', endSwipe);
      card.addEventListener('pointercancel', endSwipe);
    }

    document.getElementById('restoreTriageBtn').addEventListener('click', () => {
      state.dismissedIds.clear();
      renderTriageQueue();
      pushToast({
        title: 'Triage Queue Restored',
        message: 'All quarantined exceptions and GL breaks are ready for review.',
        tone: 'info',
        duration: 3000,
      });
    });

    /* =====================================================================
       PAGE 4 TABLES: DQ LOG (WITH CHECKMARK DRAW) & GL RECONCILIATION
       ===================================================================== */
    function renderControlTables() {
      const dqTbl = document.getElementById('dqTable');
      dqTbl.innerHTML = `
        <thead>
          <tr>
            <th>ID</th>
            <th>Control Check</th>
            <th class="num">Failed</th>
            <th class="center">Verification</th>
          </tr>
        </thead>
        <tbody>
          ${DATA.dq.map((r) => {
            const isVerified = state.verifiedControls.has(r.check_id);
            return `
              <tr>
                <td><strong>${r.check_id}</strong></td>
                <td>
                  <div style="font-weight:700;color:var(--ink);">${r.check_name}</div>
                  <div style="font-size:13.5px;color:var(--ink-muted);margin-top:2px;">${r.details}</div>
                </td>
                <td class="num">${r.records_failed}</td>
                <td class="center">
                  <button class="verify-btn ${isVerified ? 'verified' : ''}" type="button" data-check-id="${r.check_id}">
                    <span class="check-seal ${isVerified ? 'should-draw drawn' : ''}" aria-hidden="true" style="width:20px;height:20px;">
                      <svg viewBox="0 0 32 32" style="width:20px;height:20px;">
                        <circle class="check-ring" cx="16" cy="16" r="13"></circle>
                        <path class="check-path" d="M10 16.5 L14.5 21 L22.5 12"></path>
                      </svg>
                    </span>
                    <span>${isVerified ? 'Verified' : r.status}</span>
                  </button>
                </td>
              </tr>`;
          }).join('')}
        </tbody>`;

      dqTbl.querySelectorAll('.verify-btn').forEach((btn) => {
        btn.addEventListener('click', () => {
          const cid = btn.dataset.checkId;
          const seal = btn.querySelector('.check-seal');
          if (state.verifiedControls.has(cid)) {
            state.verifiedControls.delete(cid);
            btn.classList.remove('verified');
            seal.classList.remove('drawn');
            const orig = DATA.dq.find(d => d.check_id === cid);
            btn.querySelector('span:last-child').textContent = orig ? orig.status : 'Pending';
          } else {
            state.verifiedControls.add(cid);
            btn.classList.add('verified');
            btn.querySelector('span:last-child').textContent = 'Verified';
            requestAnimationFrame(() => seal.classList.add('drawn'));
            pushToast({
              title: `Control ${cid} Signed Off`,
              message: 'Checkmark verification recorded in pre-ALCO governance log.',
              tone: 'green',
              duration: 3000,
            });
          }
          renderKpiBoard(false);
        });
      });

      document.getElementById('reconTable').innerHTML = `
        <thead>
          <tr>
            <th>Product Line</th>
            <th class="num">GL (RM m)</th>
            <th class="num">Sub-Ledger (RM m)</th>
            <th class="num">Variance (RM m)</th>
          </tr>
        </thead>
        <tbody>
          ${DATA.recon.map((r) => {
            const isBreak = Math.abs(r.variance_rm_m) > 0.01;
            return `
              <tr class="${isBreak ? 'row-break' : ''}">
                <td>
                  <div style="font-weight:700;color:var(--ink);">${r.product_type}</div>
                  <div style="font-size:13px;color:var(--ink-muted);">${r.side}</div>
                </td>
                <td class="num">${fmt(r.gl_balance_rm_m)}</td>
                <td class="num">${fmt(r.subledger_rm_m)}</td>
                <td class="num" style="font-weight:700;color:${isBreak ? 'var(--red)' : 'var(--green)'};">${r.variance_rm_m >= 0 ? '+' : ''}${fmt(r.variance_rm_m)}</td>
              </tr>`;
          }).join('')}
        </tbody>`;
    }

    /* =====================================================================
       ALCO PACK SIGN-OFF BUTTON (8) CHECKMARK DRAW + 6) TOAST STACK)
       ===================================================================== */
    const alcoSignoffBtn = document.getElementById('alcoSignoffBtn');
    const signoffSeal = document.getElementById('signoffSeal');
    const signoffBtnLabel = document.getElementById('signoffBtnLabel');
    const signoffStatusText = document.getElementById('signoffStatusText');

    alcoSignoffBtn.addEventListener('click', () => {
      state.alcoSignedOff = !state.alcoSignedOff;
      if (state.alcoSignedOff) {
        signoffSeal.classList.add('drawn');
        signoffBtnLabel.textContent = 'ALCO Pack Approved';
        decodeText(
          signoffStatusText,
          `Signed off on ${DATA.meta.report_date} cycle · Active scenario: ${state.scenario.split(' (')[0]} · All 5 committee owners notified.`,
          500
        );
        document.getElementById('footerAvatarFan').classList.add('fanned');
        pushToast({
          title: 'ALCO Monthly Pack Signed Off',
          message: 'Executive sign-off recorded across Liquidity, IRRBB, and DQ control schedules.',
          tone: 'green',
        });
      } else {
        signoffSeal.classList.remove('drawn');
        signoffBtnLabel.textContent = 'Approve & Sign-Off Pack';
        signoffStatusText.textContent = 'Review the active stress scenario, verify data quality controls, and record formal Management Committee acknowledgement for this reporting cycle.';
        document.getElementById('footerAvatarFan').classList.remove('fanned');
      }
    });

    /* =====================================================================
       INITIALIZATION & URL PARAMS (?page=p1..p4 & ?annotate=1)
       ===================================================================== */
    initCarousel();
    renderHeroMetrics();
    renderKpiBoard(true);
    renderLcrDetailTable();
    renderMaybankTrend();
    renderPeerBars();
    renderLiquidityPage();
    renderIRRBB();
    renderTriageQueue();
    renderControlTables();

    const params = new URLSearchParams(window.location.search);
    if (params.get('annotate') === '1') {
      document.body.classList.add('annotated');
    }
    if (params.get('page')) {
      activateTab(params.get('page'), false);
    }

    // Keyboard navigation for 3D depth carousel
    window.addEventListener('keydown', (e) => {
      if (e.target.tagName === 'INPUT' || e.target.tagName === 'SELECT') return;
      if (e.key === 'ArrowRight') {
        state.carouselIdx = (state.carouselIdx + 1) % CAROUSEL_SLIDES.length;
        updateCarousel();
      } else if (e.key === 'ArrowLeft') {
        state.carouselIdx = (state.carouselIdx - 1 + CAROUSEL_SLIDES.length) % CAROUSEL_SLIDES.length;
        updateCarousel();
      }
    });
  </script>
</body>
</html>
"""
    return template.replace("__DATA_JSON__", data_json).replace("__EXCEL_HREF__", excel_href)
