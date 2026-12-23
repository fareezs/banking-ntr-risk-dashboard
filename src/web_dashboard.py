"""
web_dashboard.py
Generates the minimalist two-page Cloudflare-Pages-ready ALCO Risk Dashboard:
  1. Front Page (`index.html` / `outputs/Non_Traded_Risk_Interactive_Dashboard.html`):
     Ultra-clean, minimalist executive view — key ratios, scenario switch, and
     crisp interactive charts & tables with zero visual clutter or walls of text.
  2. Details & Methodology Page (`details.html` / `outputs/Non_Traded_Risk_Details.html`):
     Full narrative context, ALCO trade-off analysis, verified Pillar 3 data lineage
     & citations, 5-module breakdown, interactive exception & GL break triage queue,
     pipeline architecture, and ALCO sign-off governance.
"""

from __future__ import annotations

import json
import pandas as pd


def _clean_records(frame: pd.DataFrame) -> list[dict]:
    return json.loads(frame.to_json(orient="records"))


def _build_payload_json(
    curve: pd.DataFrame,
    p3: pd.DataFrame,
    liq: pd.DataFrame,
    gap: pd.DataFrame,
    scen: pd.DataFrame,
    dq: pd.DataFrame,
    recon: pd.DataFrame,
    ex: pd.DataFrame,
) -> str:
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
    return json.dumps(payload).replace("</", "<\\/")


# Shared minimalist design system CSS used by both index.html and details.html
_SHARED_CSS = r"""
    :root {
      --bg: #FAFAFA;
      --surface: #FFFFFF;
      --surface-subtle: #F4F5F7;
      --border: #E5E7EB;
      --border-strong: #D1D5DB;

      --ink: #111827;
      --ink-secondary: #4B5563;
      --ink-muted: #6B7280;

      --accent: #111827;
      --series-blue: #2563EB;
      --series-teal: #0D9488;
      --series-amber: #D97706;
      --series-slate: #64748B;

      --green: #15803D;
      --green-bg: #ECFDF5;
      --amber: #B45309;
      --amber-bg: #FFFBEB;
      --red: #B91C1C;
      --red-bg: #FEF2F2;

      --font-sans: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', system-ui, sans-serif;
      --font-mono: 'JetBrains Mono', ui-monospace, SFMono-Regular, Consolas, monospace;

      --radius-sm: 8px;
      --radius-md: 12px;
      --ease: cubic-bezier(0.22, 1, 0.36, 1);
    }

    html[data-theme="dark"] {
      --bg: #0A0D12;
      --surface: #11161F;
      --surface-subtle: #171E2A;
      --border: rgba(255, 255, 255, 0.09);
      --border-strong: rgba(255, 255, 255, 0.17);

      --ink: #F3F4F6;
      --ink-secondary: #B4BCC8;
      --ink-muted: #7B8596;

      --accent: #F3F4F6;
      --series-blue: #60A5FA;
      --series-teal: #2DD4BF;
      --series-amber: #F59E0B;
      --series-slate: #94A3B8;

      --green: #34D399;
      --green-bg: rgba(16, 185, 129, 0.14);
      --amber: #FBBF24;
      --amber-bg: rgba(245, 158, 11, 0.15);
      --red: #F87171;
      --red-bg: rgba(239, 68, 68, 0.16);
    }

    ::view-transition-old(root),
    ::view-transition-new(root) { animation: none; mix-blend-mode: normal; }
    ::view-transition-old(root) { z-index: 1; }
    ::view-transition-new(root) { z-index: 9999; }

    *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
    html { scroll-behavior: smooth; font-size: 16px; }
    body {
      font-family: var(--font-sans);
      background: var(--bg);
      color: var(--ink);
      line-height: 1.55;
      font-size: 14.5px;
      -webkit-font-smoothing: antialiased;
      min-height: 100vh;
      display: flex;
      flex-direction: column;
    }
    a { color: inherit; text-decoration: none; }
    button { font-family: inherit; }

    .container {
      width: 100%;
      max-width: 1180px;
      margin: 0 auto;
      padding: 0 24px;
    }

    /* TOPBAR */
    .topbar {
      position: sticky;
      top: 0;
      z-index: 300;
      background: color-mix(in srgb, var(--bg) 88%, transparent);
      backdrop-filter: blur(12px);
      -webkit-backdrop-filter: blur(12px);
      border-bottom: 1px solid var(--border);
    }
    .topbar-inner {
      display: flex;
      align-items: center;
      justify-content: space-between;
      height: 58px;
      gap: 16px;
    }
    .brand {
      display: inline-flex;
      align-items: center;
      gap: 10px;
      font-weight: 700;
      font-size: 15px;
      letter-spacing: -0.02em;
      color: var(--ink);
      white-space: nowrap;
    }
    .brand-dot {
      width: 10px;
      height: 10px;
      border-radius: 3px;
      background: var(--ink);
      flex-shrink: 0;
    }
    .nav-pages {
      display: flex;
      align-items: center;
      gap: 4px;
    }
    .nav-page-link {
      padding: 6px 12px;
      border-radius: var(--radius-sm);
      font-size: 13.5px;
      font-weight: 500;
      color: var(--ink-muted);
      transition: color 150ms ease, background 150ms ease;
      white-space: nowrap;
    }
    .nav-page-link:hover { color: var(--ink); background: var(--surface-subtle); }
    .nav-page-link.active {
      color: var(--ink);
      font-weight: 600;
      background: var(--surface-subtle);
    }

    .topbar-right {
      display: flex;
      align-items: center;
      gap: 10px;
    }
    .opr-tag {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      padding: 5px 10px;
      border-radius: 999px;
      border: 1px solid var(--border);
      background: var(--surface);
      font-family: var(--font-mono);
      font-size: 12.5px;
      font-weight: 500;
      color: var(--ink-secondary);
      white-space: nowrap;
    }
    .opr-tag::before {
      content: "";
      width: 6px;
      height: 6px;
      border-radius: 50%;
      background: var(--green);
    }
    .icon-btn {
      width: 34px;
      height: 34px;
      border-radius: var(--radius-sm);
      border: 1px solid var(--border);
      background: var(--surface);
      color: var(--ink-secondary);
      display: grid;
      place-items: center;
      cursor: pointer;
      transition: border-color 150ms ease, color 150ms ease;
    }
    .icon-btn:hover { border-color: var(--border-strong); color: var(--ink); }
    .icon-btn svg { width: 16px; height: 16px; }

    /* STATUS DOT & PILL */
    .status-dot {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      font-size: 12.5px;
      font-weight: 600;
      white-space: nowrap;
    }
    .status-dot::before {
      content: "";
      width: 7px;
      height: 7px;
      border-radius: 50%;
      flex-shrink: 0;
    }
    .status-dot.green, .status-dot.pass { color: var(--green); }
    .status-dot.green::before, .status-dot.pass::before { background: var(--green); }
    .status-dot.amber, .status-dot.warn { color: var(--amber); }
    .status-dot.amber::before, .status-dot.warn::before { background: var(--amber); }
    .status-dot.red, .status-dot.fail { color: var(--red); }
    .status-dot.red::before, .status-dot.fail::before { background: var(--red); }

    .badge {
      display: inline-flex;
      align-items: center;
      padding: 2px 8px;
      border-radius: 999px;
      font-size: 12px;
      font-weight: 600;
      white-space: nowrap;
    }
    .badge.green, .badge.pass { background: var(--green-bg); color: var(--green); }
    .badge.amber, .badge.warn { background: var(--amber-bg); color: var(--amber); }
    .badge.red, .badge.fail { background: var(--red-bg); color: var(--red); }

    /* BUTTONS */
    .btn {
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 8px;
      padding: 8px 14px;
      border-radius: var(--radius-sm);
      font-size: 13.5px;
      font-weight: 600;
      cursor: pointer;
      border: 1px solid var(--border-strong);
      background: var(--surface);
      color: var(--ink);
      transition: border-color 150ms ease, background 150ms ease, transform 150ms var(--ease);
      white-space: nowrap;
    }
    .btn:hover { border-color: var(--ink); }
    .btn-primary {
      background: var(--ink);
      color: var(--bg);
      border-color: var(--ink);
    }
    .btn-primary:hover { opacity: 0.9; }
    .btn-xs { padding: 5px 10px; font-size: 12.5px; }

    /* NUMBER ODOMETER */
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
      transition: transform 520ms var(--ease);
      transition-delay: var(--delay, 0ms);
    }
    .odo-track span, .odo-sep {
      display: inline-flex;
      align-items: center;
      justify-content: center;
      height: 1.15em;
      line-height: 1.15em;
    }

    /* TABLES */
    .table-wrap {
      width: 100%;
      overflow-x: auto;
    }
    table {
      width: 100%;
      border-collapse: collapse;
      font-size: 13.5px;
    }
    th {
      text-align: left;
      padding: 10px 12px;
      font-size: 12px;
      font-weight: 600;
      text-transform: uppercase;
      letter-spacing: 0.04em;
      color: var(--ink-muted);
      border-bottom: 1px solid var(--border);
      white-space: nowrap;
    }
    td {
      padding: 10px 12px;
      border-bottom: 1px solid var(--border);
      color: var(--ink-secondary);
      vertical-align: middle;
    }
    tr:last-child td { border-bottom: none; }
    tbody tr:hover td { background: var(--surface-subtle); }
    tr.row-highlight td { background: var(--surface-subtle); color: var(--ink); font-weight: 600; }
    tr.row-break td { background: color-mix(in srgb, var(--red-bg) 55%, transparent); }
    .num {
      text-align: right;
      font-family: var(--font-mono);
      font-size: 13px;
      font-variant-numeric: tabular-nums;
      white-space: nowrap;
    }
    .center { text-align: center; }

    /* FOOTER */
    footer {
      margin-top: auto;
      border-top: 1px solid var(--border);
      padding: 20px 0;
      font-size: 13px;
      color: var(--ink-muted);
    }
    .footer-inner {
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 12px;
    }
    .footer-links {
      display: flex;
      align-items: center;
      gap: 18px;
    }
    .footer-links a:hover { color: var(--ink); }

    @media (prefers-reduced-motion: reduce) {
      *, *::before, *::after {
        transition-duration: 0.01ms !important;
        animation-duration: 0.01ms !important;
      }
    }
"""

_THEME_JS = r"""
    const themeToggleBtn = document.getElementById('themeToggle');
    const themeIconEl = document.getElementById('themeIcon');

    function syncThemeUI(theme) {
      document.documentElement.setAttribute('data-theme', theme);
      const isDark = theme === 'dark';
      themeIconEl.innerHTML = isDark
        ? '<circle cx="12" cy="12" r="4"/><path d="M12 2v2m0 16v2M4.93 4.93l1.41 1.41m11.32 11.32 1.41 1.41M2 12h2m16 0h2M6.34 17.66l-1.41 1.41M19.07 4.93l-1.41 1.41"/>'
        : '<path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/>';
      try { localStorage.setItem('ntr-theme', theme); } catch (_) {}
    }

    try {
      const savedTheme = localStorage.getItem('ntr-theme');
      if (savedTheme === 'dark' || savedTheme === 'light') syncThemeUI(savedTheme);
    } catch (_) {}

    themeToggleBtn.addEventListener('click', () => {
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
            { duration: 480, easing: 'cubic-bezier(0.22, 1, 0.36, 1)', pseudoElement: '::view-transition-new(root)' }
          );
        });
      } else {
        syncThemeUI(nextTheme);
      }
    });
"""

_ODOMETER_JS = r"""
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
              tr.style.setProperty('--delay', `${dIdx * 22}ms`);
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
          const delay = dCount * 22;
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
"""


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
    details_href: str = "details.html",
    dashboard_href: str = "index.html",
    guide_href: str = "guide.html",
) -> str:
    """Build the minimalist executive front page (`index.html`)."""
    data_json = _build_payload_json(curve, p3, liq, gap, scen, dq, recon, ex)

    template = r"""<!DOCTYPE html>
<html lang="en" data-theme="light">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>NTR Risk — Basel III Liquidity &amp; IRRBB Dashboard</title>
  <meta name="description" content="Minimalist Non-Traded Risk dashboard covering Basel III LCR &amp; NSFR stress testing, BCBS d368 IRRBB, Malaysian Pillar 3 benchmarks, and GL controls." />
  <link rel="icon" type="image/svg+xml" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' rx='14' fill='%23111827'/%3E%3Cpath d='M16 44V28l10 7 12-15 10 8v16H16z' fill='%23F3F4F6'/%3E%3C/svg%3E" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@500;600&display=swap" rel="stylesheet" />
  <style>
__SHARED_CSS__

    /* FRONT PAGE LAYOUT */
    main { padding: 32px 0 48px; flex: 1; }

    .header-row {
      display: flex;
      align-items: flex-end;
      justify-content: space-between;
      gap: 20px;
      flex-wrap: wrap;
      margin-bottom: 24px;
    }
    .header-row h1 {
      font-size: 26px;
      font-weight: 700;
      letter-spacing: -0.03em;
      line-height: 1.2;
      color: var(--ink);
    }
    .header-meta {
      font-size: 13.5px;
      color: var(--ink-muted);
      margin-top: 4px;
    }

    /* SEGMENTED SCENARIO CONTROL */
    .seg-group {
      display: inline-flex;
      padding: 3px;
      border-radius: 10px;
      background: var(--surface-subtle);
      border: 1px solid var(--border);
      gap: 2px;
    }
    .seg-btn {
      border: none;
      background: transparent;
      padding: 6px 13px;
      border-radius: 7px;
      font-size: 13px;
      font-weight: 500;
      color: var(--ink-muted);
      cursor: pointer;
      transition: background 150ms ease, color 150ms ease;
      white-space: nowrap;
    }
    .seg-btn:hover { color: var(--ink); }
    .seg-btn.active {
      background: var(--surface);
      color: var(--ink);
      font-weight: 600;
      box-shadow: 0 1px 2px rgba(0, 0, 0, 0.06);
    }

    /* 4-KPI MINIMAL HAIRLINE STRIP */
    .kpi-strip {
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius-md);
      overflow: hidden;
      margin-bottom: 28px;
    }
    .kpi-cell {
      padding: 20px 22px;
      border-right: 1px solid var(--border);
    }
    .kpi-cell:last-child { border-right: none; }
    .kpi-label {
      font-size: 12px;
      font-weight: 600;
      text-transform: uppercase;
      letter-spacing: 0.05em;
      color: var(--ink-muted);
      margin-bottom: 8px;
    }
    .kpi-value {
      font-size: 26px;
      font-weight: 700;
      letter-spacing: -0.025em;
      color: var(--ink);
      line-height: 1.15;
      margin-bottom: 8px;
      white-space: nowrap;
    }
    .kpi-sub {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      font-size: 12.5px;
      color: var(--ink-muted);
    }

    /* MINIMAL UNDERLINE TABS */
    .tabs-bar {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 16px;
      border-bottom: 1px solid var(--border);
      margin-bottom: 24px;
      flex-wrap: wrap;
    }
    .tabs-list {
      display: flex;
      gap: 4px;
      overflow-x: auto;
    }
    .tab-btn {
      border: none;
      background: transparent;
      padding: 10px 4px;
      margin-right: 20px;
      font-size: 14px;
      font-weight: 500;
      color: var(--ink-muted);
      cursor: pointer;
      position: relative;
      transition: color 150ms ease;
      white-space: nowrap;
    }
    .tab-btn:hover { color: var(--ink); }
    .tab-btn.active {
      color: var(--ink);
      font-weight: 600;
    }
    .tab-btn.active::after {
      content: "";
      position: absolute;
      left: 0;
      right: 0;
      bottom: -1px;
      height: 2px;
      background: var(--ink);
      border-radius: 2px 2px 0 0;
    }
    .details-shortcut {
      font-size: 13px;
      font-weight: 500;
      color: var(--ink-muted);
      padding-bottom: 8px;
      transition: color 150ms ease;
      white-space: nowrap;
    }
    .details-shortcut:hover { color: var(--ink); }

    .page { display: none; }
    .page.active { display: block; animation: fadeIn 200ms var(--ease); }
    @keyframes fadeIn {
      from { opacity: 0; transform: translateY(4px); }
      to { opacity: 1; transform: translateY(0); }
    }

    /* PANELS & CHARTS */
    .grid-2 {
      display: grid;
      grid-template-columns: 1.2fr 0.8fr;
      gap: 20px;
      margin-bottom: 20px;
    }
    .grid-2.equal { grid-template-columns: 1fr 1fr; }

    .panel {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius-md);
      padding: 22px 24px;
    }
    .panel-head {
      display: flex;
      align-items: baseline;
      justify-content: space-between;
      gap: 12px;
      margin-bottom: 18px;
      flex-wrap: wrap;
    }
    .panel-title {
      font-size: 15px;
      font-weight: 600;
      color: var(--ink);
      letter-spacing: -0.01em;
    }
    .panel-tag {
      font-size: 12.5px;
      color: var(--ink-muted);
    }

    /* BAR LIST */
    .bar-list { display: flex; flex-direction: column; gap: 13px; }
    .bar-row {
      display: grid;
      grid-template-columns: minmax(145px, 180px) 1fr 76px;
      align-items: center;
      gap: 12px;
      font-size: 13.5px;
    }
    .bar-row.interactive {
      padding: 6px 8px;
      margin: -6px -8px;
      border-radius: 8px;
      cursor: pointer;
      transition: background 140ms ease;
    }
    .bar-row.interactive:hover { background: var(--surface-subtle); }
    .bar-row.selected { background: var(--surface-subtle); }
    .bar-name {
      color: var(--ink);
      font-weight: 500;
      line-height: 1.3;
    }
    .bar-name small {
      display: block;
      font-size: 12px;
      color: var(--ink-muted);
      font-weight: 400;
    }
    .bar-track {
      background: var(--surface-subtle);
      border-radius: 999px;
      height: 8px;
      position: relative;
      overflow: hidden;
    }
    .bar-fill {
      height: 100%;
      border-radius: 999px;
      transition: width 420ms var(--ease);
    }
    .bar-ref {
      position: absolute;
      top: 0;
      bottom: 0;
      width: 1.5px;
      background: var(--red);
      opacity: 0.85;
      z-index: 2;
    }
    .bar-val {
      text-align: right;
      font-family: var(--font-mono);
      font-size: 13px;
      font-weight: 600;
      color: var(--ink);
      white-space: nowrap;
    }

    /* SVG CHARTS */
    .svg-wrap { position: relative; width: 100%; }
    .svg-wrap svg { width: 100%; height: auto; display: block; }
    .chart-legend {
      display: flex;
      flex-wrap: wrap;
      gap: 16px;
      font-size: 12.5px;
      color: var(--ink-muted);
      margin-top: 12px;
    }
    .legend-item {
      display: inline-flex;
      align-items: center;
      gap: 6px;
    }
    .legend-swatch {
      width: 10px;
      height: 3px;
      border-radius: 2px;
      display: inline-block;
    }
    .chart-tooltip {
      position: absolute;
      pointer-events: none;
      opacity: 0;
      transform: translate(-50%, -100%) translateY(-10px);
      background: var(--ink);
      color: var(--bg);
      border-radius: 8px;
      padding: 6px 10px;
      font-size: 12.5px;
      font-weight: 500;
      z-index: 40;
      transition: opacity 120ms ease;
      white-space: nowrap;
    }
    .chart-tooltip.show { opacity: 1; }

    @media (max-width: 960px) {
      .kpi-strip { grid-template-columns: repeat(2, 1fr); }
      .kpi-cell:nth-child(2) { border-right: none; }
      .kpi-cell:nth-child(1), .kpi-cell:nth-child(2) { border-bottom: 1px solid var(--border); }
      .grid-2, .grid-2.equal { grid-template-columns: 1fr; }
    }
    @media (max-width: 600px) {
      .kpi-strip { grid-template-columns: 1fr; }
      .kpi-cell { border-right: none; border-bottom: 1px solid var(--border); }
      .kpi-cell:last-child { border-bottom: none; }
      .bar-row { grid-template-columns: 1fr; gap: 6px; }
      .bar-val { text-align: left; }
      .opr-tag { display: none; }
    }
  </style>
</head>
<body>

  <header class="topbar">
    <div class="container topbar-inner">
      <a class="brand" href="__DASHBOARD_HREF__">
        <span class="brand-dot" aria-hidden="true"></span>
        <span>NTR Risk</span>
      </a>

      <nav class="nav-pages" aria-label="Primary pages">
        <a class="nav-page-link active" href="__DASHBOARD_HREF__" aria-current="page">Dashboard</a>
        <a class="nav-page-link" href="__GUIDE_HREF__">What is NTR?</a>
        <a class="nav-page-link" href="__DETAILS_HREF__">Details &amp; Notes</a>
      </nav>

      <div class="topbar-right">
        <span class="opr-tag" id="topOprTag">OPR 2.75%</span>
        <button class="icon-btn" id="themeToggle" type="button" aria-label="Toggle theme" title="Toggle light / dark theme">
          <svg id="themeIcon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/>
          </svg>
        </button>
      </div>
    </div>
  </header>

  <main>
    <div class="container">
      <!-- COMPACT EXECUTIVE HEADER -->
      <div class="header-row">
        <div>
          <h1>Non-Traded Risk</h1>
          <div class="header-meta" id="headerMeta">Basel III Liquidity &amp; IRRBB · Q3 2026</div>
        </div>
        <div class="seg-group" id="scenSwitcher" role="group" aria-label="Liquidity stress scenario"></div>
      </div>

      <!-- 4-METRIC MINIMAL KPI STRIP -->
      <section class="kpi-strip" aria-label="Headline risk ratios">
        <div class="kpi-cell">
          <div class="kpi-label">30D LCR</div>
          <div class="kpi-value" id="kpiLcr"></div>
          <div class="kpi-sub">
            <span id="kpiLcrBuf">+42.9% buffer</span>
            <span id="kpiLcrStatus"></span>
          </div>
        </div>
        <div class="kpi-cell">
          <div class="kpi-label">1Y NSFR</div>
          <div class="kpi-value" id="kpiNsfr"></div>
          <div class="kpi-sub">
            <span id="kpiNsfrSub">ASF / RSF</span>
            <span class="status-dot green">Green</span>
          </div>
        </div>
        <div class="kpi-cell">
          <div class="kpi-label">Worst ΔEVE</div>
          <div class="kpi-value" id="kpiEve"></div>
          <div class="kpi-sub">
            <span>Limit -15.0% T1</span>
            <span class="status-dot green">Green</span>
          </div>
        </div>
        <div class="kpi-cell">
          <div class="kpi-label">12M ΔNII</div>
          <div class="kpi-value" id="kpiNii"></div>
          <div class="kpi-sub">
            <span>+200 bps parallel</span>
            <span class="status-dot green">Upside</span>
          </div>
        </div>
      </section>

      <!-- MINIMAL UNDERLINE TABS -->
      <div class="tabs-bar">
        <div class="tabs-list" role="tablist" aria-label="Dashboard views">
          <button class="tab-btn active" role="tab" aria-selected="true" data-tab="p1">Overview</button>
          <button class="tab-btn" role="tab" aria-selected="false" data-tab="p2">Liquidity</button>
          <button class="tab-btn" role="tab" aria-selected="false" data-tab="p3">IRRBB</button>
          <button class="tab-btn" role="tab" aria-selected="false" data-tab="p4">Controls</button>
        </div>
        <a class="details-shortcut" href="__DETAILS_HREF__">Methodology, Lineage &amp; Triage →</a>
      </div>

      <!-- TAB 1: OVERVIEW -->
      <div id="p1" class="page active">
        <div class="grid-2">
          <section class="panel">
            <div class="panel-head">
              <h2 class="panel-title">Maybank Group LCR &amp; NSFR</h2>
              <span class="panel-tag">Q4 2024 – Q3 2026</span>
            </div>
            <div class="svg-wrap" id="mbTrendChart"></div>
          </section>

          <section class="panel">
            <div class="panel-head">
              <h2 class="panel-title">Malaysian Peer LCR</h2>
              <span class="panel-tag">100% BNM floor</span>
            </div>
            <div class="bar-list" id="peerBars"></div>
          </section>
        </div>
      </div>

      <!-- TAB 2: LIQUIDITY -->
      <div id="p2" class="page">
        <div class="grid-2 equal">
          <section class="panel">
            <div class="panel-head">
              <h2 class="panel-title">30D LCR Stress Scenarios</h2>
              <span class="panel-tag">Click to apply</span>
            </div>
            <div class="bar-list" id="lcrStressBars"></div>
          </section>

          <section class="panel">
            <div class="panel-head">
              <h2 class="panel-title">NSFR Funding Mix</h2>
              <span class="panel-tag">RM Billion</span>
            </div>
            <div class="bar-list" id="nsfrBars"></div>
          </section>
        </div>

        <section class="panel">
          <div class="panel-head">
            <h2 class="panel-title" id="lcrScheduleTitle">LCR Schedule</h2>
            <span class="panel-tag">RM Million</span>
          </div>
          <div class="table-wrap">
            <table id="lcrDetailTable"></table>
          </div>
        </section>
      </div>

      <!-- TAB 3: IRRBB -->
      <div id="p3" class="page">
        <div class="grid-2">
          <section class="panel">
            <div class="panel-head">
              <h2 class="panel-title">8-Bucket Repricing Gap</h2>
              <span class="panel-tag">RM Billion</span>
            </div>
            <div class="svg-wrap" id="gapChart"></div>
          </section>

          <section class="panel">
            <div class="panel-head">
              <h2 class="panel-title">BCBS d368 ΔEVE (% Tier 1)</h2>
              <span class="panel-tag">-15% outlier limit</span>
            </div>
            <div class="bar-list" id="eveBars"></div>
          </section>
        </div>

        <section class="panel">
          <div class="panel-head">
            <h2 class="panel-title">6-Scenario Matrix</h2>
            <span class="panel-tag">Tier 1 RM 52bn</span>
          </div>
          <div class="table-wrap">
            <table id="irrbbTable"></table>
          </div>
        </section>
      </div>

      <!-- TAB 4: CONTROLS -->
      <div id="p4" class="page">
        <div class="grid-2 equal">
          <section class="panel">
            <div class="panel-head">
              <h2 class="panel-title">Data Quality Gate</h2>
              <a class="panel-tag" href="__DETAILS_HREF__#triage" style="text-decoration:underline;">Open triage →</a>
            </div>
            <div class="table-wrap">
              <table id="dqTable"></table>
            </div>
          </section>

          <section class="panel">
            <div class="panel-head">
              <h2 class="panel-title">GL Reconciliation</h2>
              <span class="panel-tag">±RM 0.01m tol.</span>
            </div>
            <div class="table-wrap">
              <table id="reconTable"></table>
            </div>
          </section>
        </div>
      </div>
    </div>
  </main>

  <footer>
    <div class="container footer-inner">
      <span id="footerMeta">Q3 2026 · Basel III LCR, NSFR &amp; BCBS d368</span>
      <div class="footer-links">
        <a href="__GUIDE_HREF__">What is NTR?</a>
        <a href="__DETAILS_HREF__">Details &amp; Methodology</a>
        <a href="__EXCEL_HREF__">Excel Pack</a>
        <a href="https://github.com/fareezs/banking-ntr-risk-dashboard" target="_blank" rel="noopener noreferrer">GitHub</a>
      </div>
    </div>
  </footer>

  <script>
    const DATA = __DATA_JSON__;

__THEME_JS__
__ODOMETER_JS__

    const fmt = (v, d = 2) => (v === null || v === undefined || Number.isNaN(Number(v)))
      ? '—'
      : Number(v).toLocaleString('en-MY', { minimumFractionDigits: d, maximumFractionDigits: d });

    const statusDot = (tone, label = tone) => `<span class="status-dot ${String(tone).toLowerCase()}">${label}</span>`;
    const badge = (st) => `<span class="badge ${String(st).toLowerCase()}">${st}</span>`;

    const lcrScenarios = [...new Set(DATA.liquidity.filter(r => r.metric_group === 'LCR').map(r => r.scenario_name))];
    const state = {
      scenario: lcrScenarios[0],
      irrbbId: 'S1',
    };

    document.getElementById('topOprTag').textContent = `OPR ${DATA.meta.opr_pct.toFixed(2)}%`;
    document.getElementById('headerMeta').textContent = `Basel III Liquidity & IRRBB · Cut-off ${DATA.meta.report_date}`;

    /* SCENARIO SEGMENTED CONTROL */
    const shortScenLabel = (s) => {
      if (s.startsWith('Base')) return 'Base';
      if (s.startsWith('Moderate')) return 'Moderate';
      if (s.startsWith('Severe')) return 'Severe';
      return s.split(' (')[0];
    };

    const scenSwitcher = document.getElementById('scenSwitcher');
    scenSwitcher.innerHTML = lcrScenarios.map((s) =>
      `<button class="seg-btn ${s === state.scenario ? 'active' : ''}" type="button" data-scen="${s}">${shortScenLabel(s)}</button>`
    ).join('');

    scenSwitcher.addEventListener('click', (e) => {
      const btn = e.target.closest('.seg-btn');
      if (btn) setScenario(btn.dataset.scen);
    });

    function setScenario(next) {
      state.scenario = next;
      scenSwitcher.querySelectorAll('.seg-btn').forEach(b => b.classList.toggle('active', b.dataset.scen === next));
      renderKpis();
      renderLcrTable();
      document.querySelectorAll('#lcrStressBars .bar-row').forEach(r => r.classList.toggle('selected', r.dataset.scen === next));
    }

    /* 4-KPI STRIP */
    function renderKpis() {
      const lcr = DATA.liquidity.find(r => r.scenario_name === state.scenario && r.component_name === 'Headline LCR');
      const nsfr = DATA.liquidity.find(r => r.component_name === 'Headline NSFR');
      const worstEve = DATA.scenarios.reduce((a, b) => a.delta_eve_pct_tier1 < b.delta_eve_pct_tier1 ? a : b);
      const niiUp = DATA.scenarios.find(r => r.scenario_id === 'S1');

      renderOdometer(document.getElementById('kpiLcr'), `${fmt(lcr.ratio_pct)}%`);
      renderOdometer(document.getElementById('kpiNsfr'), `${fmt(nsfr.ratio_pct)}%`);
      renderOdometer(document.getElementById('kpiEve'), `${worstEve.delta_eve_pct_tier1 >= 0 ? '+' : ''}${fmt(worstEve.delta_eve_pct_tier1)}%`);
      renderOdometer(document.getElementById('kpiNii'), `+RM ${fmt(niiUp.delta_nii_12m_rm_m, 0)}m`);

      const buf = lcr.ratio_pct - 100;
      document.getElementById('kpiLcrBuf').textContent = `${buf >= 0 ? '+' : ''}${fmt(buf, 1)}% vs floor`;
      document.getElementById('kpiLcrStatus').innerHTML = statusDot(lcr.alert_status, lcr.alert_status === 'Red' ? 'Breach' : lcr.alert_status);
      document.getElementById('kpiNsfrSub').textContent = `RM ${fmt(nsfr.gross_rm_m / 1000, 0)}bn / ${fmt(nsfr.weighted_rm_m / 1000, 0)}bn`;
    }

    /* TABS */
    function activateTab(tabId) {
      if (!document.getElementById(tabId)) return;
      document.querySelectorAll('.tab-btn').forEach((b) => {
        const active = b.dataset.tab === tabId;
        b.classList.toggle('active', active);
        b.setAttribute('aria-selected', String(active));
      });
      document.querySelectorAll('.page').forEach(p => p.classList.toggle('active', p.id === tabId));
    }

    document.querySelectorAll('.tab-btn').forEach(btn => {
      btn.addEventListener('click', () => activateTab(btn.dataset.tab));
    });

    /* TOOLTIPS */
    function bindSvgTooltips(host, tipEl) {
      host.querySelectorAll('.svg-hit').forEach((node) => {
        node.style.cursor = 'pointer';
        node.addEventListener('pointerenter', () => {
          tipEl.textContent = node.dataset.tip;
          const hr = host.getBoundingClientRect();
          const r = node.getBoundingClientRect();
          tipEl.style.left = `${r.left - hr.left + r.width / 2}px`;
          tipEl.style.top = `${r.top - hr.top}px`;
          tipEl.classList.add('show');
        });
        node.addEventListener('pointerleave', () => tipEl.classList.remove('show'));
      });
    }

    /* TAB 1: OVERVIEW CHARTS */
    function renderMaybankTrend() {
      const mb = DATA.pillar3.filter(r => r.bank_name === 'Maybank Group').sort((a, b) => a.quarter_sort - b.quarter_sort);
      const W = 640, H = 270, pad = { l: 48, r: 22, t: 22, b: 36 };
      const minY = 95, maxY = 150;
      const xAt = i => pad.l + (i / (mb.length - 1)) * (W - pad.l - pad.r);
      const yAt = v => pad.t + (1 - (v - minY) / (maxY - minY)) * (H - pad.t - pad.b);

      let grid = '';
      [100, 115, 130, 145].forEach((v) => {
        const y = yAt(v);
        const isFloor = v === 100;
        grid += `<line x1="${pad.l}" y1="${y}" x2="${W - pad.r}" y2="${y}" stroke="${isFloor ? 'var(--red)' : 'var(--border)'}" stroke-width="${isFloor ? 1.2 : 1}" stroke-dasharray="${isFloor ? '5,4' : ''}" opacity="${isFloor ? 0.7 : 1}" />`;
        grid += `<text x="${pad.l - 10}" y="${y + 4}" text-anchor="end" font-size="11.5" fill="var(--ink-muted)">${v}%</text>`;
      });

      const lcrPts = mb.map((r, i) => `${xAt(i)},${yAt(r.lcr_pct)}`).join(' ');
      const nsfrPts = mb.map((r, i) => r.nsfr_pct !== null ? `${xAt(i)},${yAt(r.nsfr_pct)}` : null).filter(Boolean).join(' ');

      let dots = '';
      mb.forEach((r, i) => {
        const x = xAt(i), yl = yAt(r.lcr_pct);
        const tip = `${r.report_quarter} · LCR ${r.lcr_pct.toFixed(1)}%${r.nsfr_pct !== null ? ` · NSFR ${r.nsfr_pct.toFixed(1)}%` : ''}`;
        dots += `<circle cx="${x}" cy="${yl}" r="4.5" fill="var(--series-blue)" stroke="var(--surface)" stroke-width="2" class="svg-hit" data-tip="${tip}" />`;
        if (i === 0 || i === 3 || i === mb.length - 1) {
          dots += `<text x="${x}" y="${yl - 10}" text-anchor="middle" font-size="11.5" font-weight="600" fill="var(--ink)">${r.lcr_pct.toFixed(1)}%</text>`;
        }
        if (r.nsfr_pct !== null) {
          const yn = yAt(r.nsfr_pct);
          dots += `<circle cx="${x}" cy="${yn}" r="4" fill="var(--series-teal)" stroke="var(--surface)" stroke-width="2" class="svg-hit" data-tip="${tip}" />`;
        }
        dots += `<text x="${x}" y="${H - 10}" text-anchor="middle" font-size="11.5" fill="var(--ink-muted)">${r.report_quarter.replace('20', "'")}</text>`;
      });

      const host = document.getElementById('mbTrendChart');
      host.innerHTML = `
        <div class="chart-tooltip" id="mbTip"></div>
        <svg viewBox="0 0 ${W} ${H}">
          ${grid}
          <polyline fill="none" stroke="var(--series-blue)" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" points="${lcrPts}" />
          <polyline fill="none" stroke="var(--series-teal)" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" points="${nsfrPts}" />
          ${dots}
        </svg>
        <div class="chart-legend">
          <span class="legend-item"><span class="legend-swatch" style="background:var(--series-blue);"></span>LCR</span>
          <span class="legend-item"><span class="legend-swatch" style="background:var(--series-teal);"></span>NSFR</span>
          <span class="legend-item"><span class="legend-swatch" style="background:var(--red);"></span>100% Floor</span>
        </div>`;
      bindSvgTooltips(host, document.getElementById('mbTip'));
    }

    function renderPeerBars() {
      const picks = [
        ['BNM Banking System', 'Q4 2025', 'var(--series-slate)'],
        ['CIMB Bank Berhad', 'Q4 2025', 'var(--series-blue)'],
        ['Maybank Group', 'Q4 2025', 'var(--ink)'],
        ['RHB Bank Group', 'Q4 2025', 'var(--series-blue)'],
        ['CIMB Islamic Bank', 'Q4 2025', 'var(--series-blue)'],
        ['Public Bank Group', 'Q4 2024', 'var(--series-blue)'],
        ['Maybank Group', 'Q3 2026', 'var(--series-teal)'],
      ];
      const maxV = 170;
      const refPct = (100 / maxV) * 100;
      document.getElementById('peerBars').innerHTML = picks.map(([b, q, col]) => {
        const row = DATA.pillar3.find(r => r.bank_name === b && r.report_quarter === q);
        if (!row) return '';
        return `
          <div class="bar-row">
            <div class="bar-name">${b}<small>${q}</small></div>
            <div class="bar-track">
              <div class="bar-ref" style="left:${refPct}%"></div>
              <div class="bar-fill" style="width:${(row.lcr_pct / maxV) * 100}%;background:${col};"></div>
            </div>
            <div class="bar-val">${row.lcr_pct.toFixed(1)}%</div>
          </div>`;
      }).join('');
    }

    /* TAB 2: LIQUIDITY */
    function renderLiquidity() {
      const heads = DATA.liquidity.filter(r => r.metric_group === 'LCR' && r.component_name === 'Headline LCR');
      const maxV = 165, refPct = (100 / maxV) * 100;

      const lcrHost = document.getElementById('lcrStressBars');
      lcrHost.innerHTML = heads.map((r) => {
        const col = r.alert_status === 'Green' ? 'var(--green)' : (r.alert_status === 'Amber' ? 'var(--amber)' : 'var(--red)');
        return `
          <div class="bar-row interactive ${r.scenario_name === state.scenario ? 'selected' : ''}" data-scen="${r.scenario_name}">
            <div class="bar-name">${shortScenLabel(r.scenario_name)}<small>HQLA RM ${fmt(r.gross_rm_m / 1000, 1)}bn</small></div>
            <div class="bar-track" style="height:10px;">
              <div class="bar-ref" style="left:${refPct}%"></div>
              <div class="bar-fill" style="width:${(r.ratio_pct / maxV) * 100}%;background:${col};"></div>
            </div>
            <div class="bar-val">${fmt(r.ratio_pct)}%</div>
          </div>`;
      }).join('');

      lcrHost.addEventListener('click', (e) => {
        const row = e.target.closest('.bar-row');
        if (row) setScenario(row.dataset.scen);
      });

      const nsfrRows = DATA.liquidity
        .filter(r => r.metric_group === 'NSFR' && (r.component_name.startsWith('ASF:') || r.component_name.startsWith('RSF:')) && r.weighted_rm_m > 100)
        .sort((a, b) => b.weighted_rm_m - a.weighted_rm_m);
      const maxN = Math.max(...nsfrRows.map(r => r.weighted_rm_m)) * 1.1;

      document.getElementById('nsfrBars').innerHTML = nsfrRows.map((r) => {
        const isAsf = r.component_name.startsWith('ASF:');
        const name = r.component_name.replace(/^ASF:\s*|^RSF:\s*/, '');
        return `
          <div class="bar-row">
            <div class="bar-name">${name}<small>${isAsf ? 'ASF' : 'RSF'}</small></div>
            <div class="bar-track">
              <div class="bar-fill" style="width:${(r.weighted_rm_m / maxN) * 100}%;background:${isAsf ? 'var(--series-teal)' : 'var(--series-blue)'};"></div>
            </div>
            <div class="bar-val">${fmt(r.weighted_rm_m / 1000, 1)}bn</div>
          </div>`;
      }).join('');
    }

    function renderLcrTable() {
      const rows = DATA.liquidity.filter(r => r.metric_group === 'LCR' && r.scenario_name === state.scenario);
      document.getElementById('lcrScheduleTitle').textContent = `LCR Schedule — ${shortScenLabel(state.scenario)}`;
      document.getElementById('lcrDetailTable').innerHTML = `
        <thead>
          <tr>
            <th>Component</th>
            <th class="num">Gross</th>
            <th class="num">Weighted</th>
            <th class="num">Ratio</th>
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
              <td class="center">${r.alert_status ? badge(r.alert_status) : '—'}</td>
            </tr>`).join('')}
        </tbody>`;
    }

    /* TAB 3: IRRBB */
    function renderIRRBB() {
      const g = [...DATA.gap].sort((a, b) => a.bucket_order - b.bucket_order);
      const W = 640, H = 270, pad = { l: 46, r: 22, t: 22, b: 36 };
      const maxB = 165, minG = -25, maxG = 65;
      const slotW = (W - pad.l - pad.r) / g.length;
      const yBar = v => pad.t + (1 - v / maxB) * (H - pad.t - pad.b);
      const yGap = v => pad.t + (1 - (v - minG) / (maxG - minG)) * (H - pad.t - pad.b);

      let grid = '', bars = '', linePts = [], dots = '';
      [0, 50, 100, 150].forEach((v) => {
        const y = yBar(v);
        grid += `<line x1="${pad.l}" y1="${y}" x2="${W - pad.r}" y2="${y}" stroke="var(--border)" />`;
        grid += `<text x="${pad.l - 10}" y="${y + 4}" text-anchor="end" font-size="11.5" fill="var(--ink-muted)">${v}</text>`;
      });

      g.forEach((r, i) => {
        const cx = pad.l + (i + 0.5) * slotW;
        const a = r.assets_rm_m / 1000, l = r.liabilities_rm_m / 1000, c = r.cumulative_gap_rm_m / 1000;
        const bw = slotW * 0.32;
        const tip = `${r.time_bucket} · Assets ${a.toFixed(1)}bn · Liab ${l.toFixed(1)}bn · Gap ${c >= 0 ? '+' : ''}${c.toFixed(1)}bn`;
        bars += `<rect x="${cx - bw - 1.5}" y="${yBar(a)}" width="${bw}" height="${yBar(0) - yBar(a)}" fill="var(--series-blue)" rx="3" class="svg-hit" data-tip="${tip}" />`;
        bars += `<rect x="${cx + 1.5}" y="${yBar(l)}" width="${bw}" height="${yBar(0) - yBar(l)}" fill="var(--series-teal)" opacity="0.65" rx="3" class="svg-hit" data-tip="${tip}" />`;
        bars += `<text x="${cx}" y="${H - 10}" text-anchor="middle" font-size="11.5" fill="var(--ink-muted)">${r.time_bucket}</text>`;

        const yg = yGap(c);
        linePts.push(`${cx},${yg}`);
        dots += `<circle cx="${cx}" cy="${yg}" r="4" fill="var(--series-amber)" stroke="var(--surface)" stroke-width="2" class="svg-hit" data-tip="${tip}" />`;
      });

      const gapHost = document.getElementById('gapChart');
      gapHost.innerHTML = `
        <div class="chart-tooltip" id="gapTip"></div>
        <svg viewBox="0 0 ${W} ${H}">
          ${grid}${bars}
          <polyline fill="none" stroke="var(--series-amber)" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" points="${linePts.join(' ')}" />
          ${dots}
        </svg>
        <div class="chart-legend">
          <span class="legend-item"><span class="legend-swatch" style="background:var(--series-blue);"></span>Assets</span>
          <span class="legend-item"><span class="legend-swatch" style="background:var(--series-teal);"></span>Liabilities</span>
          <span class="legend-item"><span class="legend-swatch" style="background:var(--series-amber);"></span>Cumulative Gap</span>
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
        const col = v <= -15 ? 'var(--red)' : (v < 0 ? 'var(--series-blue)' : 'var(--green)');
        return `
          <div class="bar-row interactive ${s.scenario_id === state.irrbbId ? 'selected' : ''}" data-scen-id="${s.scenario_id}">
            <div class="bar-name">${s.scenario_id}<small>${s.scenario_name.split(' (')[0]}</small></div>
            <div class="bar-track" style="height:10px;">
              <div class="bar-ref" style="left:${limPct}%;"></div>
              <div style="position:absolute;top:0;bottom:0;left:${zeroPct}%;width:1px;background:var(--ink-muted);"></div>
              <div style="position:absolute;top:1px;bottom:1px;left:${left}%;width:${width}%;background:${col};border-radius:4px;"></div>
            </div>
            <div class="bar-val">${v >= 0 ? '+' : ''}${fmt(v)}%</div>
          </div>`;
      }).join('');

      const highlightIrrbb = (id) => {
        state.irrbbId = id;
        eveHost.querySelectorAll('.bar-row').forEach(r => r.classList.toggle('selected', r.dataset.scenId === id));
        document.querySelectorAll('#irrbbTable tbody tr').forEach(tr => tr.classList.toggle('row-highlight', tr.dataset.scenId === id));
      };

      eveHost.addEventListener('click', (e) => {
        const row = e.target.closest('.bar-row');
        if (row) highlightIrrbb(row.dataset.scenId);
      });

      const tbl = document.getElementById('irrbbTable');
      tbl.innerHTML = `
        <thead>
          <tr>
            <th>ID</th>
            <th>Scenario</th>
            <th class="num">Shock (bps)</th>
            <th class="num">ΔEVE (RM m)</th>
            <th class="num">ΔEVE (% T1)</th>
            <th class="num">12M ΔNII</th>
            <th class="center">Status</th>
          </tr>
        </thead>
        <tbody>
          ${DATA.scenarios.map((s) => `
            <tr data-scen-id="${s.scenario_id}" class="${s.scenario_id === state.irrbbId ? 'row-highlight' : ''}" style="cursor:pointer;">
              <td><strong>${s.scenario_id}</strong></td>
              <td>${s.scenario_name}</td>
              <td class="num">${s.short_shock_bps >= 0 ? '+' : ''}${s.short_shock_bps} / ${s.long_shock_bps >= 0 ? '+' : ''}${s.long_shock_bps}</td>
              <td class="num">${s.delta_eve_rm_m >= 0 ? '+' : ''}${fmt(s.delta_eve_rm_m)}</td>
              <td class="num">${s.delta_eve_pct_tier1 >= 0 ? '+' : ''}${fmt(s.delta_eve_pct_tier1)}%</td>
              <td class="num" style="color:${s.delta_nii_12m_rm_m >= 0 ? 'var(--green)' : 'var(--red)'};">${s.delta_nii_12m_rm_m >= 0 ? '+' : ''}${fmt(s.delta_nii_12m_rm_m)}</td>
              <td class="center">${badge(s.alert_status)}</td>
            </tr>`).join('')}
        </tbody>`;
      tbl.querySelector('tbody').addEventListener('click', (e) => {
        const tr = e.target.closest('tr');
        if (tr) highlightIrrbb(tr.dataset.scenId);
      });
    }

    /* TAB 4: COMPACT CONTROLS */
    function renderControls() {
      document.getElementById('dqTable').innerHTML = `
        <thead>
          <tr>
            <th>ID</th>
            <th>Control</th>
            <th class="num">Failed</th>
            <th class="center">Status</th>
          </tr>
        </thead>
        <tbody>
          ${DATA.dq.map((r) => `
            <tr>
              <td class="num" style="text-align:left;color:var(--ink);font-weight:600;">${r.check_id}</td>
              <td>${r.check_name}</td>
              <td class="num">${r.records_failed}</td>
              <td class="center">${badge(r.status)}</td>
            </tr>`).join('')}
        </tbody>`;

      document.getElementById('reconTable').innerHTML = `
        <thead>
          <tr>
            <th>Product</th>
            <th class="num">GL</th>
            <th class="num">Sub-Ledger</th>
            <th class="num">Variance</th>
          </tr>
        </thead>
        <tbody>
          ${DATA.recon.map((r) => {
            const isBreak = Math.abs(r.variance_rm_m) > 0.01;
            return `
              <tr class="${isBreak ? 'row-break' : ''}">
                <td>${r.product_type}</td>
                <td class="num">${fmt(r.gl_balance_rm_m)}</td>
                <td class="num">${fmt(r.subledger_rm_m)}</td>
                <td class="num" style="color:${isBreak ? 'var(--red)' : 'var(--green)'};font-weight:600;">${r.variance_rm_m >= 0 ? '+' : ''}${fmt(r.variance_rm_m)}</td>
              </tr>`;
          }).join('')}
        </tbody>`;
    }

    renderKpis();
    renderMaybankTrend();
    renderPeerBars();
    renderLiquidity();
    renderLcrTable();
    renderIRRBB();
    renderControls();

    const params = new URLSearchParams(window.location.search);
    if (params.get('page')) activateTab(params.get('page'));
  </script>
</body>
</html>
"""
    return (
        template
        .replace("__SHARED_CSS__", _SHARED_CSS)
        .replace("__THEME_JS__", _THEME_JS)
        .replace("__ODOMETER_JS__", _ODOMETER_JS)
        .replace("__DATA_JSON__", data_json)
        .replace("__EXCEL_HREF__", excel_href)
        .replace("__DETAILS_HREF__", details_href)
        .replace("__DASHBOARD_HREF__", dashboard_href)
        .replace("__GUIDE_HREF__", guide_href)
    )


def render_details_html(
    curve: pd.DataFrame,
    p3: pd.DataFrame,
    liq: pd.DataFrame,
    gap: pd.DataFrame,
    scen: pd.DataFrame,
    dq: pd.DataFrame,
    recon: pd.DataFrame,
    ex: pd.DataFrame,
    excel_href: str = "outputs/Non_Traded_Risk_Management_Pack.xlsx",
    dashboard_href: str = "index.html",
    details_href: str = "details.html",
    guide_href: str = "guide.html",
) -> str:
    """Build the dedicated Details, Methodology, Lineage & Triage page (`details.html`)."""
    data_json = _build_payload_json(curve, p3, liq, gap, scen, dq, recon, ex)

    template = r"""<!DOCTYPE html>
<html lang="en" data-theme="light">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Details &amp; Methodology — NTR Risk</title>
  <meta name="description" content="Detailed methodology, ALCO risk narrative, verified Pillar 3 data lineage, interactive exception triage, pipeline architecture, and ALCO sign-off governance." />
  <link rel="icon" type="image/svg+xml" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' rx='14' fill='%23111827'/%3E%3Cpath d='M16 44V28l10 7 12-15 10 8v16H16z' fill='%23F3F4F6'/%3E%3C/svg%3E" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@500;600&display=swap" rel="stylesheet" />
  <style>
__SHARED_CSS__

    main { padding: 36px 0 64px; flex: 1; }

    .doc-header {
      padding-bottom: 24px;
      border-bottom: 1px solid var(--border);
      margin-bottom: 36px;
    }
    .back-link {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      font-size: 13px;
      font-weight: 500;
      color: var(--ink-muted);
      margin-bottom: 14px;
      transition: color 150ms ease;
    }
    .back-link:hover { color: var(--ink); }
    .doc-header h1 {
      font-size: 28px;
      font-weight: 700;
      letter-spacing: -0.03em;
      line-height: 1.2;
      margin-bottom: 10px;
    }
    .doc-lead {
      font-size: 15px;
      color: var(--ink-secondary);
      max-width: 70ch;
      line-height: 1.65;
      margin-bottom: 18px;
    }
    .jump-links {
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
    }
    .jump-link {
      padding: 5px 11px;
      border-radius: 999px;
      border: 1px solid var(--border);
      background: var(--surface);
      font-size: 12.5px;
      font-weight: 500;
      color: var(--ink-secondary);
      transition: border-color 150ms ease, color 150ms ease;
    }
    .jump-link:hover { border-color: var(--ink); color: var(--ink); }

    .doc-section {
      margin-bottom: 48px;
      scroll-margin-top: 76px;
    }
    .section-kicker {
      font-size: 11.5px;
      font-weight: 600;
      text-transform: uppercase;
      letter-spacing: 0.08em;
      color: var(--ink-muted);
      margin-bottom: 6px;
    }
    .section-title {
      font-size: 20px;
      font-weight: 700;
      letter-spacing: -0.02em;
      color: var(--ink);
      margin-bottom: 8px;
    }
    .section-desc {
      font-size: 14.5px;
      color: var(--ink-secondary);
      max-width: 74ch;
      line-height: 1.65;
      margin-bottom: 20px;
    }

    .card {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius-md);
      padding: 22px 24px;
    }
    .grid-2 {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 18px;
    }
    .grid-3 {
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 18px;
    }

    /* BRIEF CALLOUT & SHOCK INSPECTOR */
    .callout {
      background: var(--surface);
      border: 1px solid var(--border);
      border-left: 3px solid var(--ink);
      border-radius: var(--radius-md);
      padding: 18px 22px;
      margin-bottom: 20px;
    }
    .callout strong { color: var(--ink); }
    .callout p { font-size: 14.5px; color: var(--ink-secondary); line-height: 1.65; }

    .shock-box {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius-md);
      padding: 20px 22px;
    }
    .shock-pills {
      display: flex;
      flex-wrap: wrap;
      gap: 6px;
      margin-bottom: 16px;
    }
    .shock-pill {
      padding: 5px 11px;
      border-radius: 7px;
      border: 1px solid var(--border);
      background: var(--surface-subtle);
      color: var(--ink-secondary);
      font-size: 12.5px;
      font-weight: 600;
      cursor: pointer;
      transition: all 140ms ease;
    }
    .shock-pill:hover { border-color: var(--border-strong); color: var(--ink); }
    .shock-pill.active {
      background: var(--ink);
      color: var(--bg);
      border-color: var(--ink);
    }
    .shock-grid {
      display: grid;
      grid-template-columns: 1.4fr auto auto;
      gap: 20px;
      align-items: center;
    }
    .shock-narrative {
      font-size: 14px;
      color: var(--ink);
      line-height: 1.55;
      font-family: var(--font-mono);
    }
    .shock-metric {
      padding: 10px 14px;
      border-radius: var(--radius-sm);
      background: var(--surface-subtle);
      min-width: 155px;
    }
    .shock-metric span {
      display: block;
      font-size: 11.5px;
      text-transform: uppercase;
      letter-spacing: 0.04em;
      color: var(--ink-muted);
      margin-bottom: 3px;
    }
    .shock-metric strong {
      font-size: 19px;
      font-weight: 700;
      color: var(--ink);
    }

    /* MODULE CARDS */
    .module-card {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius-md);
      padding: 20px 22px;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      gap: 14px;
      transition: border-color 150ms ease;
    }
    .module-card:hover { border-color: var(--border-strong); }
    .module-top {
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 10px;
      margin-bottom: 8px;
    }
    .module-num {
      font-family: var(--font-mono);
      font-size: 12px;
      color: var(--ink-muted);
    }
    .module-card h3 {
      font-size: 16px;
      font-weight: 600;
      color: var(--ink);
      margin-bottom: 6px;
    }
    .module-card p {
      font-size: 13.5px;
      color: var(--ink-secondary);
      line-height: 1.6;
    }
    .module-stats {
      display: flex;
      gap: 16px;
      padding-top: 12px;
      border-top: 1px solid var(--border);
      flex-wrap: wrap;
    }
    .module-stat strong {
      display: block;
      font-family: var(--font-mono);
      font-size: 14px;
      font-weight: 600;
      color: var(--ink);
    }
    .module-stat span {
      font-size: 12px;
      color: var(--ink-muted);
    }
    .module-link {
      font-size: 13px;
      font-weight: 600;
      color: var(--ink);
      display: inline-flex;
      align-items: center;
      gap: 4px;
    }
    .module-link:hover { text-decoration: underline; }

    /* TRIAGE QUEUE (SWIPE + COLLAPSE + CHECKMARK) */
    .triage-bar {
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 12px;
      margin-bottom: 16px;
    }
    .triage-count {
      font-size: 13.5px;
      font-weight: 600;
      color: var(--ink);
      display: inline-flex;
      align-items: center;
      gap: 8px;
    }
    .collapse-wrap {
      display: grid;
      grid-template-rows: 1fr;
      margin-bottom: 10px;
      transition: grid-template-rows 320ms var(--ease), margin-bottom 320ms var(--ease), opacity 220ms ease;
    }
    .collapse-wrap.is-collapsing {
      grid-template-rows: 0fr;
      margin-bottom: 0;
      opacity: 0;
      pointer-events: none;
    }
    .collapse-inner { overflow: hidden; border-radius: var(--radius-md); }

    .triage-row {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius-md);
      padding: 15px 18px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 16px;
      flex-wrap: wrap;
    }
    .triage-meta {
      display: flex;
      align-items: center;
      gap: 8px;
      margin-bottom: 4px;
      flex-wrap: wrap;
    }
    .triage-id {
      font-family: var(--font-mono);
      font-size: 12.5px;
      font-weight: 600;
      color: var(--ink);
    }
    .triage-title {
      font-size: 14px;
      font-weight: 600;
      color: var(--ink);
    }
    .triage-desc {
      font-size: 13px;
      color: var(--ink-muted);
      margin-top: 2px;
    }
    .triage-actions {
      display: flex;
      align-items: center;
      gap: 8px;
    }
    .triage-empty {
      text-align: center;
      padding: 28px 20px;
      border: 1px dashed var(--border-strong);
      border-radius: var(--radius-md);
      color: var(--ink-muted);
      font-size: 14px;
    }

    /* CHECKMARK SEAL */
    .check-seal {
      width: 20px;
      height: 20px;
      display: inline-grid;
      place-items: center;
      flex-shrink: 0;
    }
    .check-seal svg { width: 20px; height: 20px; }
    .check-ring {
      fill: none;
      stroke: var(--green);
      stroke-width: 2.2;
      stroke-dasharray: 82;
      stroke-dashoffset: 82;
      transition: stroke-dashoffset 400ms var(--ease);
    }
    .check-path {
      fill: none;
      stroke: var(--green);
      stroke-width: 2.6;
      stroke-linecap: round;
      stroke-linejoin: round;
      stroke-dasharray: 28;
      stroke-dashoffset: 28;
      transition: stroke-dashoffset 300ms var(--ease) 140ms;
    }
    .check-seal.drawn .check-ring,
    .check-seal.drawn .check-path { stroke-dashoffset: 0; }
    .btn-primary .check-ring,
    .btn-primary .check-path { stroke: var(--bg); }

    .verify-btn {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      padding: 4px 10px;
      border-radius: 999px;
      border: 1px solid var(--border-strong);
      background: var(--surface);
      color: var(--ink-secondary);
      font-size: 12px;
      font-weight: 600;
      cursor: pointer;
    }
    .verify-btn.verified {
      background: var(--green-bg);
      color: var(--green);
      border-color: transparent;
    }

    /* ARCHITECTURE & ALCO SIGN-OFF */
    .arch-step {
      font-family: var(--font-mono);
      font-size: 12px;
      font-weight: 600;
      color: var(--ink-muted);
      margin-bottom: 8px;
    }
    .card h3 {
      font-size: 15.5px;
      font-weight: 600;
      color: var(--ink);
      margin-bottom: 6px;
    }
    .card p {
      font-size: 13.5px;
      color: var(--ink-secondary);
      line-height: 1.65;
    }

    .committee-grid {
      display: grid;
      grid-template-columns: repeat(5, 1fr);
      gap: 12px;
      margin-bottom: 20px;
    }
    .member-card {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius-md);
      padding: 14px;
    }
    .member-avatar {
      width: 34px;
      height: 34px;
      border-radius: 50%;
      background: var(--surface-subtle);
      border: 1px solid var(--border);
      display: grid;
      place-items: center;
      font-size: 12px;
      font-weight: 700;
      color: var(--ink);
      margin-bottom: 10px;
    }
    .member-card strong { display: block; font-size: 13.5px; color: var(--ink); }
    .member-card span { display: block; font-size: 12px; color: var(--ink-muted); margin-top: 2px; }

    .signoff-box {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius-md);
      padding: 20px 24px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 16px;
    }

    /* SUBTLE TOAST */
    .toast-host {
      position: fixed;
      right: 20px;
      bottom: 20px;
      display: flex;
      flex-direction: column;
      gap: 8px;
      z-index: 900;
      max-width: 360px;
    }
    .toast {
      background: var(--ink);
      color: var(--bg);
      padding: 11px 14px;
      border-radius: 10px;
      font-size: 13px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      box-shadow: 0 8px 24px rgba(0, 0, 0, 0.18);
    }
    .toast button {
      border: none;
      background: transparent;
      color: inherit;
      font-weight: 700;
      text-decoration: underline;
      cursor: pointer;
      font-size: 12.5px;
    }

    @media (max-width: 960px) {
      .grid-2, .grid-3 { grid-template-columns: 1fr; }
      .shock-grid { grid-template-columns: 1fr; }
      .committee-grid { grid-template-columns: repeat(2, 1fr); }
    }
    @media (max-width: 600px) {
      .committee-grid { grid-template-columns: 1fr; }
      .opr-tag { display: none; }
    }
  </style>
</head>
<body>

  <header class="topbar">
    <div class="container topbar-inner">
      <a class="brand" href="__DASHBOARD_HREF__">
        <span class="brand-dot" aria-hidden="true"></span>
        <span>NTR Risk</span>
      </a>

      <nav class="nav-pages" aria-label="Primary pages">
        <a class="nav-page-link" href="__DASHBOARD_HREF__">Dashboard</a>
        <a class="nav-page-link" href="__GUIDE_HREF__">What is NTR?</a>
        <a class="nav-page-link active" href="__DETAILS_HREF__" aria-current="page">Details &amp; Notes</a>
      </nav>

      <div class="topbar-right">
        <span class="opr-tag" id="topOprTag">OPR 2.75%</span>
        <button class="icon-btn" id="themeToggle" type="button" aria-label="Toggle theme" title="Toggle light / dark theme">
          <svg id="themeIcon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/>
          </svg>
        </button>
      </div>
    </div>
  </header>

  <main>
    <div class="container">
      <div class="doc-header">
        <a class="back-link" href="__DASHBOARD_HREF__">← Back to Minimal Dashboard</a>
        <h1>Methodology, Data Lineage &amp; Governance</h1>
        <p class="doc-lead">
          Complete technical brief, verified Bank Negara Malaysia and Pillar 3 disclosure citations,
          Basel III &amp; BCBS d368 modelling notes, exception quarantine triage, and ALCO monthly sign-off controls.
        </p>
        <div class="jump-links">
          <a class="jump-link" href="#brief">Executive Brief</a>
          <a class="jump-link" href="#lineage">Data Lineage</a>
          <a class="jump-link" href="#modules">Risk Modules</a>
          <a class="jump-link" href="#triage">Exception Triage</a>
          <a class="jump-link" href="#architecture">Architecture</a>
          <a class="jump-link" href="#governance">ALCO Sign-Off</a>
        </div>
      </div>

      <!-- 1. EXECUTIVE BRIEF & ALCO TRADE-OFF -->
      <section class="doc-section" id="brief">
        <div class="section-kicker">01 · Executive Brief</div>
        <h2 class="section-title">ALCO Earnings vs. Economic Value Trade-Off</h2>
        <p class="section-desc">
          The banking book carries a positive short-term repricing gap (+RM 28.1bn within 0–12M) driven by floating-rate
          residential mortgages and corporate term loans repricing faster than sticky Retail CASA (40% pass-through beta).
          Under a +200 bps parallel hike, 12-month Net Interest Income expands by +RM 1,471m while long-duration fixed MGS
          and SME positions (+RM 62.7bn in 3–5Y and &gt;5Y) reduce Economic Value of Equity by -6.84% of Tier 1 Capital —
          comfortably inside the BCBS d368 -15% supervisory outlier threshold.
        </p>

        <div class="shock-box">
          <div class="shock-pills" id="shockPills" role="group" aria-label="Select BCBS d368 scenario"></div>
          <div class="shock-grid">
            <div class="shock-narrative" id="shockNarrative"></div>
            <div class="shock-metric">
              <span>ΔEVE (% Tier 1)</span>
              <strong id="shockEve"></strong>
            </div>
            <div class="shock-metric">
              <span>12M ΔNII</span>
              <strong id="shockNii"></strong>
            </div>
          </div>
        </div>
      </section>

      <!-- 2. DATA LINEAGE & TRANSPARENCY -->
      <section class="doc-section" id="lineage">
        <div class="section-kicker">02 · Transparency &amp; Sources</div>
        <h2 class="section-title">Data Lineage Separation</h2>
        <p class="section-desc">
          Public market benchmarks and illustrative account-level positions are strictly separated. Zero proprietary or confidential bank data is used.
        </p>

        <div class="grid-2" style="margin-bottom:20px;">
          <div class="card">
            <h3>Verified Public Market &amp; Pillar 3 Disclosures</h3>
            <p id="lineageMarketCopy">
              Live Overnight Policy Rate pulled from Bank Negara Malaysia OpenAPI alongside 15 verified quarterly/annual
              liquidity disclosures across Maybank Group (Q4 2024 – Q3 2026), CIMB Bank, CIMB Islamic, Public Bank, RHB Bank,
              and BNM Banking System aggregates.
            </p>
          </div>
          <div class="card">
            <h3>Calibrated Illustrative Sub-Ledger</h3>
            <p>
              3,950 synthetic banking-book accounts (3,945 validated + 5 quarantined; RM 500bn assets; RM 52bn Tier 1 Capital;
              deterministic seed=42) calibrated to Malaysian Tier-1 banking proportions with 6 intentionally injected data-quality
              and GL anomalies to prove automated pre-calculation controls.
            </p>
          </div>
        </div>

        <div class="card">
          <h3 style="margin-bottom:14px;">Verified Pillar 3 Filing Citations</h3>
          <div class="table-wrap">
            <table id="p3CitationsTable"></table>
          </div>
        </div>
      </section>

      <!-- 3. FIVE CORE RISK & GOVERNANCE MODULES -->
      <section class="doc-section" id="modules">
        <div class="section-kicker">03 · Platform Scope</div>
        <h2 class="section-title">Five Risk &amp; Governance Modules</h2>
        <p class="section-desc">
          Each analytical module maps directly to a focused view on the minimalist dashboard front page.
        </p>

        <div class="grid-3" id="modulesGrid"></div>
      </section>

      <!-- 4. EXCEPTION QUARANTINE & DQ AUDIT LOG -->
      <section class="doc-section" id="triage">
        <div class="section-kicker">04 · Data Governance</div>
        <h2 class="section-title">Exception Quarantine &amp; GL Break Triage</h2>
        <p class="section-desc">
          Corrupted records are isolated before regulatory ratios run. Note that the Unmapped Facility (+RM 145.64m) and
          Corporate Term Loans (-RM 145.64m) offset; SME Financing (-RM 129.23m) reflects the quarantined negative balance;
          and Wholesale Unsecured Funding (-RM 12.50m) represents a true GL control variance.
        </p>

        <div class="card" style="margin-bottom:20px;">
          <div class="triage-bar">
            <div class="triage-count">
              <span>Open Triage Items:</span>
              <span id="triageCounter"></span>
            </div>
            <button class="btn btn-xs" id="restoreTriageBtn" type="button">Restore All Items</button>
          </div>
          <div id="triageList"></div>
        </div>

        <div class="card">
          <h3 style="margin-bottom:14px;">10 Automated Pre-Calculation DQ Controls</h3>
          <div class="table-wrap">
            <table id="dqFullTable"></table>
          </div>
        </div>
      </section>

      <!-- 5. ARCHITECTURE & PIPELINE -->
      <section class="doc-section" id="architecture">
        <div class="section-kicker">05 · Engineering</div>
        <h2 class="section-title">End-to-End Pipeline Architecture</h2>
        <p class="section-desc">
          Reproducible Python, SQLite/PostgreSQL, Power BI, and Excel pipeline verified by 19 automated pytest checks in GitHub Actions CI.
        </p>

        <div class="grid-3">
          <div class="card">
            <div class="arch-step">STAGE 01</div>
            <h3>Market &amp; Pillar 3 Ingestion</h3>
            <p>Fetches live BNM OPR and MGS yield curve tenors (3M–20Y) while preserving verified Pillar 3 disclosures against accidental overwrite.</p>
          </div>
          <div class="card">
            <div class="arch-step">STAGE 02</div>
            <h3>DQ Gate &amp; Risk Engine</h3>
            <p>Executes 10 automated checks, quarantines invalid rows, enforces Basel III HQLA 15%/50% haircuts, 40%/15%/75% caps, and computes 6 BCBS d368 shocks.</p>
          </div>
          <div class="card">
            <div class="arch-step">STAGE 03</div>
            <h3>Multi-Channel ALCO Outputs</h3>
            <p>Generates this two-page Cloudflare web app, a 6-tab Excel Management Pack, 300 DPI executive charts, and a 4-page Power BI Desktop report.</p>
          </div>
        </div>
      </section>

      <!-- 6. ALCO GOVERNANCE & SIGN-OFF -->
      <section class="doc-section" id="governance" style="margin-bottom:0;">
        <div class="section-kicker">06 · Governance</div>
        <h2 class="section-title">ALCO Committee &amp; Monthly Pack Sign-Off</h2>
        <p class="section-desc">
          Committee review owners and formal acknowledgement for the current reporting cycle.
        </p>

        <div class="committee-grid" id="committeeGrid"></div>

        <div class="signoff-box">
          <div>
            <h3 style="margin-bottom:4px;">ALCO Monthly Risk Pack Acknowledgement</h3>
            <p id="signoffStatusText" style="font-size:13.5px;color:var(--ink-secondary);">
              Confirm review of Basel III liquidity stress tests, BCBS d368 IRRBB outlier results, and pre-calculation DQ controls.
            </p>
          </div>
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
      </section>
    </div>
  </main>

  <footer>
    <div class="container footer-inner">
      <span>Q3 2026 · Non-Traded Risk Methodology &amp; Governance</span>
      <div class="footer-links">
        <a href="__DASHBOARD_HREF__">Minimal Dashboard</a>
        <a href="__GUIDE_HREF__">What is NTR?</a>
        <a href="__EXCEL_HREF__">Excel Pack</a>
        <a href="https://github.com/fareezs/banking-ntr-risk-dashboard" target="_blank" rel="noopener noreferrer">GitHub</a>
      </div>
    </div>
  </footer>

  <div class="toast-host" id="toastHost" aria-live="polite"></div>

  <script>
    const DATA = __DATA_JSON__;

__THEME_JS__
__ODOMETER_JS__

    const fmt = (v, d = 2) => (v === null || v === undefined || Number.isNaN(Number(v)))
      ? '—'
      : Number(v).toLocaleString('en-MY', { minimumFractionDigits: d, maximumFractionDigits: d });
    const badge = (st) => `<span class="badge ${String(st).toLowerCase()}">${st}</span>`;

    document.getElementById('topOprTag').textContent = `OPR ${DATA.meta.opr_pct.toFixed(2)}%`;
    document.getElementById('lineageMarketCopy').textContent =
      `Live Overnight Policy Rate (${DATA.meta.opr_pct.toFixed(2)}%) sourced from ${DATA.meta.curve_source} (${DATA.meta.curve_date}), paired with ${DATA.pillar3.length} verified quarterly/annual Pillar 3 disclosures across Maybank Group, CIMB, Public Bank, RHB, and BNM Banking System.`;

    /* TOAST HELPER */
    const toastHost = document.getElementById('toastHost');
    function showToast(message, undoFn) {
      const el = document.createElement('div');
      el.className = 'toast';
      el.innerHTML = `<span>${message}</span>${undoFn ? '<button type="button">Undo</button>' : ''}`;
      if (undoFn) {
        el.querySelector('button').addEventListener('click', () => {
          undoFn();
          el.remove();
        });
      }
      toastHost.appendChild(el);
      setTimeout(() => el.remove(), 4500);
    }

    /* 1. SHOCK INSPECTOR */
    const shockPills = document.getElementById('shockPills');
    shockPills.innerHTML = DATA.scenarios.map((s) =>
      `<button class="shock-pill ${s.scenario_id === 'S1' ? 'active' : ''}" type="button" data-id="${s.scenario_id}">${s.scenario_id} · ${s.scenario_name.split(' (')[0]}</button>`
    ).join('');

    function selectShock(id) {
      const s = DATA.scenarios.find(r => r.scenario_id === id) || DATA.scenarios[0];
      shockPills.querySelectorAll('.shock-pill').forEach(b => b.classList.toggle('active', b.dataset.id === s.scenario_id));
      document.getElementById('shockNarrative').textContent =
        `${s.scenario_id} (${s.scenario_name}) · Short ${s.short_shock_bps >= 0 ? '+' : ''}${s.short_shock_bps} bps / Long ${s.long_shock_bps >= 0 ? '+' : ''}${s.long_shock_bps} bps · ΔEVE RM ${fmt(s.delta_eve_rm_m, 0)}m (${s.alert_status} vs -15% BCBS outlier limit).`;
      renderOdometer(document.getElementById('shockEve'), `${s.delta_eve_pct_tier1 >= 0 ? '+' : ''}${fmt(s.delta_eve_pct_tier1)}%`);
      renderOdometer(document.getElementById('shockNii'), `${s.delta_nii_12m_rm_m >= 0 ? '+' : ''}RM ${fmt(s.delta_nii_12m_rm_m, 0)}m`);
    }
    shockPills.addEventListener('click', (e) => {
      const b = e.target.closest('.shock-pill');
      if (b) selectShock(b.dataset.id);
    });
    selectShock('S1');

    /* 2. PILLAR 3 CITATIONS TABLE */
    document.getElementById('p3CitationsTable').innerHTML = `
      <thead>
        <tr>
          <th>Institution</th>
          <th>Period</th>
          <th class="num">LCR</th>
          <th class="num">NSFR</th>
          <th>Source Filing</th>
        </tr>
      </thead>
      <tbody>
        ${DATA.pillar3.map((r) => `
          <tr>
            <td style="color:var(--ink);font-weight:500;">${r.bank_name}</td>
            <td>${r.report_quarter}</td>
            <td class="num">${fmt(r.lcr_pct, 1)}%</td>
            <td class="num">${r.nsfr_pct !== null ? fmt(r.nsfr_pct, 1) + '%' : '—'}</td>
            <td style="font-size:12.5px;">${r.source_filing}</td>
          </tr>`).join('')}
      </tbody>`;

    /* 3. FIVE MODULES */
    const MODULES = [
      {
        num: '01',
        tag: 'Basel III LCR',
        title: '30-Day Liquidity Stress Engine',
        desc: 'Models Base Case, Moderate Deposit Run (+15% outflow), and Severe Wholesale Freeze (+30% outflow, -5% HQLA) with 15%/50% Level 2 haircuts, 40%/15% HQLA caps, and the 75% cash inflow cap.',
        stats: [['142.92%', 'Base LCR'], ['92.24%', 'Severe Breach']],
        href: '__DASHBOARD_HREF__?page=p2',
      },
      {
        num: '02',
        tag: 'Pillar 3',
        title: 'Malaysian D-SIB Peer Benchmarks',
        desc: 'Tracks 8 consecutive quarters of verified Maybank Group LCR & NSFR disclosures alongside CIMB, Public Bank, RHB, and BNM banking system aggregates.',
        stats: [['154.8%', 'BNM System'], ['126.6%', 'Maybank Q3 26']],
        href: '__DASHBOARD_HREF__?page=p1',
      },
      {
        num: '03',
        tag: 'BCBS d368',
        title: 'IRRBB ΔEVE & 12M ΔNII Shocks',
        desc: 'Evaluates all 6 standardized interest rate shock scenarios against the -15% Tier 1 Capital outlier threshold with behavioral CASA pass-through betas and zero-rate flooring.',
        stats: [['-6.84%', 'Worst ΔEVE'], ['+RM 1.47bn', '12M ΔNII']],
        href: '__DASHBOARD_HREF__?page=p3',
      },
      {
        num: '04',
        tag: '8 Buckets',
        title: 'Repricing Maturity Gap',
        desc: 'Maps RM 500bn of banking-book assets and liabilities across 0–1M through >5Y buckets to expose short-term asset sensitivity and long-term duration mismatch.',
        stats: [['+RM 28.1bn', '0–12M Gap'], ['+RM 62.7bn', '3Y+ Fixed']],
        href: '__DASHBOARD_HREF__?page=p3',
      },
      {
        num: '05',
        tag: '10 Controls',
        title: 'DQ Quarantine & GL Reconciliation',
        desc: 'Isolates 5 corrupted sub-ledger accounts before calculation and flags the RM -12.50m Wholesale Unsecured Funding GL break within ±RM 0.01m tolerance.',
        stats: [['3,945', 'Clean Rows'], ['5 Rows', 'Quarantined']],
        href: '__DASHBOARD_HREF__?page=p4',
      },
    ];

    document.getElementById('modulesGrid').innerHTML = MODULES.map((m) => `
      <article class="module-card">
        <div>
          <div class="module-top">
            <span class="module-num">MODULE ${m.num}</span>
            <span class="badge green">${m.tag}</span>
          </div>
          <h3>${m.title}</h3>
          <p>${m.desc}</p>
        </div>
        <div>
          <div class="module-stats">
            ${m.stats.map(([v, l]) => `<div class="module-stat"><strong>${v}</strong><span>${l}</span></div>`).join('')}
          </div>
          <div style="margin-top:12px;">
            <a class="module-link" href="${m.href}">Open in Dashboard →</a>
          </div>
        </div>
      </article>`).join('');

    /* 4. TRIAGE QUEUE & FULL DQ LOG */
    const dismissed = new Set();
    const verifiedControls = new Set(DATA.dq.filter(d => d.status === 'PASS').map(d => d.check_id));

    const ALL_TRIAGE = DATA.exceptions.map((r) => ({
      uid: r.account_id,
      tone: 'red',
      label: 'Quarantined',
      title: `${r.product_type} · RM ${fmt(r.book_value_rm_m)}m`,
      desc: `${r.dq_error_reason} (Repricing: ${r.repricing_date || 'NULL'} · Maturity: ${r.maturity_date || '—'})`,
    }));
    const glBreak = DATA.recon.find(r => r.product_type === 'Wholesale Unsecured Funding');
    if (glBreak && Math.abs(glBreak.variance_rm_m) > 0.01) {
      ALL_TRIAGE.push({
        uid: 'GL-BRK-WS',
        tone: 'amber',
        label: 'GL Break',
        title: `${glBreak.product_type} · Variance RM ${fmt(glBreak.variance_rm_m)}m`,
        desc: `GL RM ${fmt(glBreak.gl_balance_rm_m)}m vs Sub-Ledger RM ${fmt(glBreak.subledger_rm_m)}m exceeds ±RM 0.01m tolerance.`,
      });
    }

    const triageListEl = document.getElementById('triageList');
    function renderTriage() {
      const visible = ALL_TRIAGE.filter(it => !dismissed.has(it.uid));
      renderOdometer(document.getElementById('triageCounter'), String(visible.length));
      if (!visible.length) {
        triageListEl.innerHTML = '<div class="triage-empty">All exceptions and GL breaks triaged for this ALCO cycle.</div>';
        return;
      }
      triageListEl.innerHTML = visible.map((it) => `
        <div class="collapse-wrap" data-uid="${it.uid}">
          <div class="collapse-inner">
            <div class="triage-row">
              <div>
                <div class="triage-meta">
                  <span class="triage-id">${it.uid}</span>
                  ${badge(it.tone === 'red' ? 'Fail' : 'Warn')}
                  <span style="font-size:12px;color:var(--ink-muted);">${it.label}</span>
                </div>
                <div class="triage-title">${it.title}</div>
                <div class="triage-desc">${it.desc}</div>
              </div>
              <div class="triage-actions">
                <button class="btn btn-xs btn-resolve" type="button">Resolve</button>
                <button class="btn btn-xs btn-dismiss" type="button">Dismiss</button>
              </div>
            </div>
          </div>
        </div>`).join('');

      triageListEl.querySelectorAll('.collapse-wrap').forEach((wrap) => {
        const uid = wrap.dataset.uid;
        const removeItem = (actionLabel) => {
          wrap.classList.add('is-collapsing');
          dismissed.add(uid);
          renderOdometer(document.getElementById('triageCounter'), String(ALL_TRIAGE.length - dismissed.size));
          setTimeout(() => {
            wrap.remove();
            if (!triageListEl.children.length) renderTriage();
          }, 340);
          showToast(`${actionLabel}: ${uid}`, () => {
            dismissed.delete(uid);
            renderTriage();
          });
        };
        wrap.querySelector('.btn-resolve').addEventListener('click', () => removeItem('Resolved'));
        wrap.querySelector('.btn-dismiss').addEventListener('click', () => removeItem('Dismissed'));
      });
    }
    document.getElementById('restoreTriageBtn').addEventListener('click', () => {
      dismissed.clear();
      renderTriage();
    });
    renderTriage();

    function renderFullDqTable() {
      const tbl = document.getElementById('dqFullTable');
      tbl.innerHTML = `
        <thead>
          <tr>
            <th>ID</th>
            <th>Control &amp; Audit Notes</th>
            <th class="num">Failed</th>
            <th class="center">Sign-Off</th>
          </tr>
        </thead>
        <tbody>
          ${DATA.dq.map((r) => {
            const ok = verifiedControls.has(r.check_id);
            return `
              <tr>
                <td class="num" style="text-align:left;color:var(--ink);font-weight:600;">${r.check_id}</td>
                <td>
                  <div style="font-weight:600;color:var(--ink);">${r.check_name}</div>
                  <div style="font-size:12.5px;color:var(--ink-muted);margin-top:2px;">${r.details}</div>
                </td>
                <td class="num">${r.records_failed}</td>
                <td class="center">
                  <button class="verify-btn ${ok ? 'verified' : ''}" type="button" data-id="${r.check_id}">
                    <span class="check-seal ${ok ? 'drawn' : ''}" aria-hidden="true">
                      <svg viewBox="0 0 32 32">
                        <circle class="check-ring" cx="16" cy="16" r="13"></circle>
                        <path class="check-path" d="M10 16.5 L14.5 21 L22.5 12"></path>
                      </svg>
                    </span>
                    <span>${ok ? 'Verified' : r.status}</span>
                  </button>
                </td>
              </tr>`;
          }).join('')}
        </tbody>`;
      tbl.querySelectorAll('.verify-btn').forEach((btn) => {
        btn.addEventListener('click', () => {
          const id = btn.dataset.id;
          if (verifiedControls.has(id)) verifiedControls.delete(id);
          else verifiedControls.add(id);
          renderFullDqTable();
        });
      });
    }
    renderFullDqTable();

    /* 6. COMMITTEE & SIGN-OFF */
    const ALCO_MEMBERS = [
      { initials: 'AZ', name: 'Azlan Zainal', role: 'CRO · ALCO Chair' },
      { initials: 'SL', name: 'Siti Liyana', role: 'Chief Financial Officer' },
      { initials: 'MK', name: 'Marcus Koh', role: 'Head of Group Treasury' },
      { initials: 'NR', name: 'Nurul Rahman', role: 'Head of ALM & IRRBB' },
      { initials: 'FH', name: 'Fareez Haikal', role: 'NTR Analytics Lead' },
    ];
    document.getElementById('committeeGrid').innerHTML = ALCO_MEMBERS.map((m) => `
      <div class="member-card">
        <div class="member-avatar">${m.initials}</div>
        <strong>${m.name}</strong>
        <span>${m.role}</span>
      </div>`).join('');

    let signedOff = false;
    document.getElementById('alcoSignoffBtn').addEventListener('click', () => {
      signedOff = !signedOff;
      const seal = document.getElementById('signoffSeal');
      const label = document.getElementById('signoffBtnLabel');
      const status = document.getElementById('signoffStatusText');
      if (signedOff) {
        seal.classList.add('drawn');
        label.textContent = 'ALCO Pack Approved';
        status.textContent = `Signed off for ${DATA.meta.report_date} reporting cycle · All 5 committee owners notified.`;
        showToast('ALCO monthly risk pack signed off.');
      } else {
        seal.classList.remove('drawn');
        label.textContent = 'Approve & Sign-Off Pack';
        status.textContent = 'Confirm review of Basel III liquidity stress tests, BCBS d368 IRRBB outlier results, and pre-calculation DQ controls.';
      }
    });
  </script>
</body>
</html>
"""
    return (
        template
        .replace("__SHARED_CSS__", _SHARED_CSS)
        .replace("__THEME_JS__", _THEME_JS)
        .replace("__ODOMETER_JS__", _ODOMETER_JS)
        .replace("__DATA_JSON__", data_json)
        .replace("__EXCEL_HREF__", excel_href)
        .replace("__DASHBOARD_HREF__", dashboard_href)
        .replace("__DETAILS_HREF__", details_href)
        .replace("__GUIDE_HREF__", guide_href)
    )


def render_guide_html(
    curve: pd.DataFrame,
    p3: pd.DataFrame,
    liq: pd.DataFrame,
    gap: pd.DataFrame,
    scen: pd.DataFrame,
    dq: pd.DataFrame,
    recon: pd.DataFrame,
    ex: pd.DataFrame,
    excel_href: str = "outputs/Non_Traded_Risk_Management_Pack.xlsx",
    dashboard_href: str = "index.html",
    details_href: str = "details.html",
    guide_href: str = "guide.html",
) -> str:
    """Build the plain-English (ELI15) 'What is Non-Traded Risk?' explainer + Rust sandbox page."""
    data_json = _build_payload_json(curve, p3, liq, gap, scen, dq, recon, ex)

    template = r"""<!DOCTYPE html>
<html lang="en" data-theme="light">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>What is Non-Traded Risk? — Plain-English Guide</title>
  <meta name="description" content="A clear, jargon-free explanation of Non-Traded Risk, Basel III liquidity, and interest rate risk that even a 15-year-old can understand — with a Rust-powered stress simulator." />
  <link rel="icon" type="image/svg+xml" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' rx='14' fill='%23111827'/%3E%3Cpath d='M16 44V28l10 7 12-15 10 8v16H16z' fill='%23F3F4F6'/%3E%3C/svg%3E" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@500;600&display=swap" rel="stylesheet" />
  <style>
__SHARED_CSS__

    main { padding: 40px 0 68px; flex: 1; }

    .guide-wrap {
      max-width: 920px;
      margin: 0 auto;
    }

    .guide-hero {
      padding-bottom: 28px;
      border-bottom: 1px solid var(--border);
      margin-bottom: 40px;
    }
    .kicker-row {
      display: flex;
      align-items: center;
      gap: 8px;
      flex-wrap: wrap;
      margin-bottom: 14px;
    }
    .chip {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      padding: 4px 10px;
      border-radius: 999px;
      border: 1px solid var(--border);
      background: var(--surface);
      font-size: 12px;
      font-weight: 500;
      color: var(--ink-secondary);
    }
    .chip-rust {
      border-color: color-mix(in srgb, var(--series-amber) 45%, var(--border));
      color: var(--ink);
      font-family: var(--font-mono);
    }
    .guide-hero h1 {
      font-size: clamp(28px, 4vw, 38px);
      font-weight: 700;
      letter-spacing: -0.03em;
      line-height: 1.15;
      margin-bottom: 12px;
    }
    .guide-lead {
      font-size: 16.5px;
      color: var(--ink-secondary);
      line-height: 1.65;
      max-width: 62ch;
    }

    .guide-section {
      margin-bottom: 48px;
    }
    .sec-label {
      font-family: var(--font-mono);
      font-size: 11.5px;
      font-weight: 600;
      text-transform: uppercase;
      letter-spacing: 0.08em;
      color: var(--ink-muted);
      margin-bottom: 6px;
    }
    .guide-section h2 {
      font-size: 21px;
      font-weight: 700;
      letter-spacing: -0.02em;
      margin-bottom: 10px;
    }
    .guide-section > p {
      font-size: 15px;
      color: var(--ink-secondary);
      line-height: 1.7;
      margin-bottom: 20px;
    }

    .grid-2 {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 16px;
    }
    .grid-3 {
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 16px;
    }

    .card {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius-md);
      padding: 20px 22px;
    }
    .card h3 {
      font-size: 15.5px;
      font-weight: 600;
      color: var(--ink);
      margin-bottom: 8px;
    }
    .card p {
      font-size: 14px;
      color: var(--ink-secondary);
      line-height: 1.65;
    }

    .analogy-box {
      margin-top: 16px;
      background: var(--surface);
      border: 1px solid var(--border);
      border-left: 3px solid var(--ink);
      border-radius: var(--radius-md);
      padding: 20px 22px;
    }
    .analogy-box h3 {
      font-size: 15px;
      font-weight: 600;
      margin-bottom: 6px;
    }
    .analogy-box p {
      font-size: 14.5px;
      color: var(--ink-secondary);
      line-height: 1.7;
    }

    /* 4 METRIC EXPLAINER CARDS */
    .metric-card-top {
      display: flex;
      justify-content: space-between;
      align-items: baseline;
      gap: 10px;
      margin-bottom: 8px;
    }
    .metric-num {
      font-family: var(--font-mono);
      font-size: 20px;
      font-weight: 700;
      color: var(--ink);
    }
    .metric-rule {
      margin-top: 12px;
      padding-top: 10px;
      border-top: 1px solid var(--border);
      font-size: 12.5px;
      color: var(--ink-muted);
      display: flex;
      justify-content: space-between;
      gap: 8px;
    }

    /* INTERACTIVE SANDBOX (RUST ENGINE) */
    .sandbox {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius-md);
      padding: 24px;
    }
    .sandbox-head {
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 12px;
      margin-bottom: 18px;
    }
    .preset-row {
      display: flex;
      flex-wrap: wrap;
      gap: 6px;
    }
    .preset-btn {
      padding: 5px 11px;
      border-radius: 7px;
      border: 1px solid var(--border);
      background: var(--surface-subtle);
      color: var(--ink-secondary);
      font-size: 12.5px;
      font-weight: 600;
      cursor: pointer;
      transition: all 140ms ease;
    }
    .preset-btn:hover { border-color: var(--ink); color: var(--ink); }

    .sliders-grid {
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 18px;
      margin-bottom: 22px;
    }
    .slider-field label {
      display: flex;
      justify-content: space-between;
      font-size: 13px;
      font-weight: 600;
      color: var(--ink);
      margin-bottom: 6px;
    }
    .slider-val {
      font-family: var(--font-mono);
      color: var(--series-blue);
    }
    .slider-field input[type="range"] {
      width: 100%;
      accent-color: var(--ink);
      cursor: pointer;
    }
    .slider-hint {
      font-size: 12px;
      color: var(--ink-muted);
      margin-top: 4px;
    }

    .sim-results {
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 12px;
      padding: 16px;
      border-radius: var(--radius-sm);
      background: var(--surface-subtle);
      border: 1px solid var(--border);
      margin-bottom: 16px;
    }
    .sim-stat-lbl {
      font-size: 11.5px;
      font-weight: 600;
      text-transform: uppercase;
      letter-spacing: 0.05em;
      color: var(--ink-muted);
      margin-bottom: 4px;
    }
    .sim-stat-val {
      font-size: 22px;
      font-weight: 700;
      color: var(--ink);
      margin-bottom: 4px;
    }
    .sim-verdict {
      font-size: 13.5px;
      color: var(--ink-secondary);
      line-height: 1.55;
      padding: 12px 14px;
      border-radius: var(--radius-sm);
      border: 1px solid var(--border);
      background: var(--bg);
    }

    /* RUST CODE SNIPPET */
    .rust-block {
      margin-top: 16px;
      border: 1px solid var(--border);
      border-radius: var(--radius-md);
      overflow: hidden;
      background: var(--surface);
    }
    .rust-block-bar {
      display: flex;
      justify-content: space-between;
      align-items: center;
      padding: 10px 14px;
      background: var(--surface-subtle);
      border-bottom: 1px solid var(--border);
      font-family: var(--font-mono);
      font-size: 12px;
      color: var(--ink-secondary);
      flex-wrap: wrap;
      gap: 8px;
    }
    .rust-block pre {
      padding: 16px;
      overflow-x: auto;
      font-family: var(--font-mono);
      font-size: 12.5px;
      line-height: 1.6;
      color: var(--ink);
    }

    .cta-band {
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 16px;
      padding: 22px 24px;
      border-radius: var(--radius-md);
      border: 1px solid var(--border);
      background: var(--surface);
    }

    @media (max-width: 780px) {
      .grid-2, .grid-3, .sliders-grid, .sim-results { grid-template-columns: 1fr; }
      .opr-tag { display: none; }
    }
  </style>
</head>
<body>

  <header class="topbar">
    <div class="container topbar-inner">
      <a class="brand" href="__DASHBOARD_HREF__">
        <span class="brand-dot" aria-hidden="true"></span>
        <span>NTR Risk</span>
      </a>

      <nav class="nav-pages" aria-label="Primary pages">
        <a class="nav-page-link" href="__DASHBOARD_HREF__">Dashboard</a>
        <a class="nav-page-link active" href="__GUIDE_HREF__" aria-current="page">What is NTR?</a>
        <a class="nav-page-link" href="__DETAILS_HREF__">Details &amp; Notes</a>
      </nav>

      <div class="topbar-right">
        <span class="opr-tag" id="topOprTag">OPR 2.75%</span>
        <button class="icon-btn" id="themeToggle" type="button" aria-label="Toggle theme" title="Toggle light / dark theme">
          <svg id="themeIcon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/>
          </svg>
        </button>
      </div>
    </div>
  </header>

  <main>
    <div class="container">
      <div class="guide-wrap">

        <!-- HERO -->
        <div class="guide-hero">
          <div class="kicker-row">
            <span class="chip">Plain-English Guide</span>
            <span class="chip">2-minute read</span>
            <span class="chip chip-rust">Rust + WASM Engine</span>
          </div>
          <h1>What is Non-Traded Risk?</h1>
          <p class="guide-lead">
            A clear, jargon-free explanation of how banks make sure they never run out of cash or get blindsided by interest rate swings — written so even a 15-year-old can understand it.
          </p>
        </div>

        <!-- 1. THE 30-SECOND IDEA -->
        <section class="guide-section">
          <div class="sec-label">01 · The Big Idea</div>
          <h2>Everyday Banking vs. Stock-Market Trading</h2>
          <p>
            When people hear "bank risk," they usually picture Wall Street traders yelling at screens. That's <strong>Traded Risk</strong>. Most of a real bank's money isn't traded every second — it sits in normal savings accounts and long-term home or business loans. Protecting that everyday part of the bank is called <strong>Non-Traded Risk</strong>.
          </p>

          <div class="grid-2">
            <div class="card">
              <h3>Traded Risk (Not this dashboard)</h3>
              <p>Fast buying and selling of stocks, currencies, and market bets every minute to profit from price swings.</p>
            </div>
            <div class="card">
              <h3>Non-Traded Risk (This dashboard)</h3>
              <p>Regular banking: holding your family's deposits safely while lending money for houses, cars, and companies over many years.</p>
            </div>
          </div>

          <div class="analogy-box">
            <h3>Think of running a school lending club</h3>
            <p>
              Suppose 100 friends leave <strong>RM 100</strong> with you for safekeeping, and you lend <strong>RM 85</strong> to someone buying a laptop over 2 years. Two simple dangers could break your club:
              <strong>(1) Cash crunch</strong> — what if 30 friends suddenly ask for their cash back this month while the laptop loan isn't paid back yet?
              <strong>(2) Interest rate shock</strong> — what if the central bank suddenly raises or cuts interest rates tomorrow?
              That's literally all Non-Traded Risk is!
            </p>
          </div>
        </section>

        <!-- 2. THE FOUR NUMBERS IN PLAIN ENGLISH -->
        <section class="guide-section">
          <div class="sec-label">02 · The 4 Numbers Explained</div>
          <h2>What Our Dashboard Actually Measures</h2>
          <p>
            All the scary banking acronyms on the front page boil down to four simple health checks, using real Malaysian public banking numbers alongside a RM 500bn test bank.
          </p>

          <div class="grid-2">
            <div class="card">
              <div class="metric-card-top">
                <h3>1. LCR — 30-Day Emergency Wallet</h3>
                <span class="metric-num" id="gLcr">142.9%</span>
              </div>
              <p>
                Checks if the bank has enough instant cash and easy-to-sell government bonds to survive 30 days of heavy withdrawals. Right now it holds <strong>RM 1.43</strong> of quick cash for every <strong>RM 1.00</strong> that could walk out the door — though a severe freeze drops it to <strong id="gLcrSev">92.2%</strong>.
              </p>
              <div class="metric-rule">
                <span>Legal minimum: 100%</span>
                <span class="status-dot green">Safe in Base</span>
              </div>
            </div>

            <div class="card">
              <div class="metric-card-top">
                <h3>2. NSFR — 1-Year Stability Rule</h3>
                <span class="metric-num" id="gNsfr">116.2%</span>
              </div>
              <p>
                Stops a bank from funding a 20-year house mortgage using shaky overnight loans. Steady money (everyday savings + bank capital) comfortably covers all long-term lending.
              </p>
              <div class="metric-rule">
                <span>Legal minimum: 100%</span>
                <span class="status-dot green">Healthy</span>
              </div>
            </div>

            <div class="card">
              <div class="metric-card-top">
                <h3>3. ΔNII — Next Year's Profit Check</h3>
                <span class="metric-num" id="gNii">+RM 1,471m</span>
              </div>
              <p>
                Asks: <em>"If interest rates jump by +2%, do we earn more or less this year?"</em> Floating home and business loans adjust upward faster than savings accounts, so this bank actually earns <strong>RM 1.47 billion more</strong> over 12 months.
              </p>
              <div class="metric-rule">
                <span>Short-term view (12 months)</span>
                <span class="status-dot green">Profit upside</span>
              </div>
            </div>

            <div class="card">
              <div class="metric-card-top">
                <h3>4. ΔEVE — Long-Term Value Check</h3>
                <span class="metric-num" id="gEve">-6.84%</span>
              </div>
              <p>
                There's a trade-off! When rates jump, older fixed-rate bonds and long loans become worth less if sold today. This bank's long-term value dips by <strong>6.84%</strong> of its safety capital — well inside the <strong>-15%</strong> danger line.
              </p>
              <div class="metric-rule">
                <span>Danger line: -15.0% capital</span>
                <span class="status-dot green">Inside limit</span>
              </div>
            </div>
          </div>
        </section>

        <!-- 3. INTERACTIVE SANDBOX (POWERED BY RUST ENGINE MATH) -->
        <section class="guide-section" id="sandbox">
          <div class="sec-label">03 · Interactive Sandbox</div>
          <h2>Try Stress-Testing the Bank Yourself</h2>
          <p>
            Slide the controls below to simulate a panic or an interest rate shock. The math mirrors our zero-dependency <strong>Rust</strong> stress engine (<code style="font-family:var(--font-mono);font-size:13px;">rust/ntr-risk-engine</code>), which compiles to both native CLI and WebAssembly.
          </p>

          <div class="sandbox">
            <div class="sandbox-head">
              <strong style="font-size:15px;">Live Bank Stress Controls</strong>
              <div class="preset-row">
                <button class="preset-btn" type="button" data-p="0,0,0">Calm Day</button>
                <button class="preset-btn" type="button" data-p="15,0,200">Deposit Run (+200bps)</button>
                <button class="preset-btn" type="button" data-p="30,5,200">Severe Freeze</button>
                <button class="preset-btn" type="button" data-p="5,0,-200">Big Rate Cut</button>
              </div>
            </div>

            <div class="sliders-grid">
              <div class="slider-field">
                <label for="sOutflow">
                  <span>Deposit Panic</span>
                  <span class="slider-val" id="vOutflow">+0%</span>
                </label>
                <input id="sOutflow" type="range" min="0" max="40" step="1" value="0" />
                <div class="slider-hint">Extra cash leaving over 30 days</div>
              </div>

              <div class="slider-field">
                <label for="sHqla">
                  <span>Bond Value Drop</span>
                  <span class="slider-val" id="vHqla">-0%</span>
                </label>
                <input id="sHqla" type="range" min="0" max="15" step="1" value="0" />
                <div class="slider-hint">Market drop on emergency bonds</div>
              </div>

              <div class="slider-field">
                <label for="sRate">
                  <span>Interest Rate Move</span>
                  <span class="slider-val" id="vRate">+200 bps</span>
                </label>
                <input id="sRate" type="range" min="-250" max="250" step="25" value="200" />
                <div class="slider-hint">100 bps = 1.00% central bank move</div>
              </div>
            </div>

            <div class="sim-results">
              <div>
                <div class="sim-stat-lbl">Simulated 30D LCR</div>
                <div class="sim-stat-val" id="simLcr">142.92%</div>
                <div id="simLcrBadge"></div>
              </div>
              <div>
                <div class="sim-stat-lbl">12M Profit Impact (ΔNII)</div>
                <div class="sim-stat-val" id="simNii">+RM 1,471m</div>
                <div style="font-size:12px;color:var(--ink-muted);">Next 12 months</div>
              </div>
              <div>
                <div class="sim-stat-lbl">Long-Term Value (ΔEVE)</div>
                <div class="sim-stat-val" id="simEve">-6.84%</div>
                <div id="simEveBadge"></div>
              </div>
            </div>

            <div class="sim-verdict" id="simVerdict"></div>
          </div>

          <!-- RUST SOURCE PREVIEW -->
          <div class="rust-block">
            <div class="rust-block-bar">
              <span>rust/ntr-risk-engine/src/lib.rs · Tested in GitHub Actions (native + wasm32)</span>
              <a href="https://github.com/fareezs/banking-ntr-risk-dashboard/tree/main/rust/ntr-risk-engine" target="_blank" rel="noopener noreferrer" style="text-decoration:underline;color:var(--ink);">View Rust Crate →</a>
            </div>
            <pre><code>pub fn simulate_lcr_stress(
    hqla_base: f64, outflows_base: f64, inflows_base: f64,
    outflow_shock_pct: f64, hqla_drop_pct: f64,
) -&gt; LcrStressResult {
    let stressed_hqla = hqla_base * (1.0 - hqla_drop_pct / 100.0).max(0.0);
    let stressed_out  = outflows_base * (1.0 + outflow_shock_pct / 100.0);
    let capped_in     = (inflows_base * (1.0 - (outflow_shock_pct * 5.0 / 6.0).min(45.0) / 100.0))
                          .min(0.75 * stressed_out);
    let lcr_pct       = (stressed_hqla / (stressed_out - capped_in).max(1.0)) * 100.0;
    // &lt; 100% =&gt; Red (Breach) | &lt; 115% =&gt; Amber (Watch) | &gt;= 115% =&gt; Green (Safe)
    ...
}</code></pre>
          </div>
        </section>

        <!-- 4. WHAT THIS PROJECT IS ABOUT -->
        <section class="guide-section">
          <div class="sec-label">04 · What This Project Does</div>
          <h2>How Everything Fits Together (3 Steps)</h2>
          <p>
            This repository is an end-to-end banking risk demo built with zero private or secret bank data.
          </p>

          <div class="grid-3">
            <div class="card">
              <h3>1. Real Public Data</h3>
              <p>Pulls Malaysia's real Overnight Policy Rate (<strong id="gOpr">2.75%</strong>) from Bank Negara Malaysia plus 15 public bank disclosures (Maybank, CIMB, Public Bank, RHB).</p>
            </div>
            <div class="card">
              <h3>2. Auto-Bouncer Checks</h3>
              <p>Uses a realistic fake bank (3,950 accounts) with 5 planted mistakes — like a negative loan — to prove 10 automated checks catch bad data before doing math.</p>
            </div>
            <div class="card">
              <h3>3. Ready-to-Use Outputs</h3>
              <p>Generates this 3-page minimalist website, a 6-tab Excel report, a 4-page Power BI file, and a zero-dependency <strong>Rust</strong> stress CLI &amp; WASM library.</p>
            </div>
          </div>
        </section>

        <!-- NEXT STEPS -->
        <div class="cta-band">
          <div>
            <strong style="font-size:15.5px;display:block;margin-bottom:3px;">Ready to explore the live numbers?</strong>
            <span style="font-size:13.5px;color:var(--ink-muted);">Jump back to the minimalist dashboard or inspect full Basel III filings and controls.</span>
          </div>
          <div style="display:flex;gap:10px;flex-wrap:wrap;">
            <a class="btn btn-primary" href="__DASHBOARD_HREF__">Open Minimal Dashboard</a>
            <a class="btn" href="__DETAILS_HREF__">Technical Methodology →</a>
          </div>
        </div>

      </div>
    </div>
  </main>

  <footer>
    <div class="container footer-inner">
      <span>Plain-English Non-Traded Risk Guide · Python + Rust Engine</span>
      <div class="footer-links">
        <a href="__DASHBOARD_HREF__">Minimal Dashboard</a>
        <a href="__DETAILS_HREF__">Details &amp; Methodology</a>
        <a href="__EXCEL_HREF__">Excel Pack</a>
        <a href="https://github.com/fareezs/banking-ntr-risk-dashboard" target="_blank" rel="noopener noreferrer">GitHub</a>
      </div>
    </div>
  </footer>

  <script>
    const DATA = __DATA_JSON__;

__THEME_JS__
__ODOMETER_JS__

    const fmt = (v, d = 2) => Number(v).toLocaleString('en-MY', { minimumFractionDigits: d, maximumFractionDigits: d });
    const statusDot = (tone, label = tone) => `<span class="status-dot ${String(tone).toLowerCase()}">${label}</span>`;

    // Populate live numbers from embedded verified marts
    const baseLcr = DATA.liquidity.find(r => r.scenario_name.startsWith('Base') && r.component_name === 'Headline LCR');
    const sevLcr = DATA.liquidity.find(r => r.scenario_name.startsWith('Severe') && r.component_name === 'Headline LCR');
    const baseOut = DATA.liquidity.find(r => r.scenario_name.startsWith('Base') && r.component_name === 'Total Cash Outflows (30D)');
    const baseIn = DATA.liquidity.find(r => r.scenario_name.startsWith('Base') && r.component_name.startsWith('Capped Cash Inflows'));
    const nsfr = DATA.liquidity.find(r => r.component_name === 'Headline NSFR');
    const s1 = DATA.scenarios.find(r => r.scenario_id === 'S1');

    document.getElementById('topOprTag').textContent = `OPR ${DATA.meta.opr_pct.toFixed(2)}%`;
    document.getElementById('gOpr').textContent = `${DATA.meta.opr_pct.toFixed(2)}%`;
    document.getElementById('gLcr').textContent = `${fmt(baseLcr.ratio_pct, 1)}%`;
    document.getElementById('gLcrSev').textContent = `${fmt(sevLcr.ratio_pct, 1)}%`;
    document.getElementById('gNsfr').textContent = `${fmt(nsfr.ratio_pct, 1)}%`;
    document.getElementById('gNii').textContent = `+RM ${fmt(s1.delta_nii_12m_rm_m, 0)}m`;
    document.getElementById('gEve').textContent = `${fmt(s1.delta_eve_pct_tier1, 2)}%`;

    // Exact parity with rust/ntr-risk-engine/src/lib.rs (also supports optional compiled .wasm)
    const HQLA_BASE = baseLcr.gross_rm_m;
    const OUT_BASE = baseOut.weighted_rm_m;
    const IN_BASE = baseIn.weighted_rm_m;
    const TIER1 = 52000.0;

    let wasmExports = null;
    if (window.WebAssembly && location.protocol.startsWith('http')) {
      fetch('rust/ntr_risk_engine.wasm')
        .then(r => r.ok ? r.arrayBuffer() : null)
        .then(buf => buf ? WebAssembly.instantiate(buf) : null)
        .then(res => { if (res) { wasmExports = res.instance.exports; updateSim(); } })
        .catch(() => {});
    }

    const sOutflow = document.getElementById('sOutflow');
    const sHqla = document.getElementById('sHqla');
    const sRate = document.getElementById('sRate');

    function computeLcr(outShock, hqlaDrop) {
      if (wasmExports && wasmExports.wasm_lcr_ratio) {
        return wasmExports.wasm_lcr_ratio(HQLA_BASE, OUT_BASE, IN_BASE, outShock, hqlaDrop);
      }
      const hqla = HQLA_BASE * Math.max(0, 1 - hqlaDrop / 100);
      const out = OUT_BASE * Math.max(0.01, 1 + outShock / 100);
      const inMult = Math.max(0.25, 1 - Math.min(45, outShock * (5 / 6)) / 100);
      const cappedIn = Math.min(IN_BASE * inMult, 0.75 * out);
      return (hqla / Math.max(1, out - cappedIn)) * 100;
    }

    function computeIrrbb(bps) {
      if (wasmExports && wasmExports.wasm_delta_nii && wasmExports.wasm_delta_eve_pct_t1) {
        return {
          nii: wasmExports.wasm_delta_nii(bps),
          evePct: wasmExports.wasm_delta_eve_pct_t1(bps, TIER1),
        };
      }
      const scale = bps / 200;
      const nii = 1471.01 * scale;
      const eve = bps >= 0 ? -3557.04 * scale : 4073.17 * (-scale);
      return { nii, evePct: (eve / TIER1) * 100 };
    }

    function updateSim() {
      const outShock = Number(sOutflow.value);
      const hqlaDrop = Number(sHqla.value);
      const rateBps = Number(sRate.value);

      document.getElementById('vOutflow').textContent = `+${outShock}%`;
      document.getElementById('vHqla').textContent = `-${hqlaDrop}%`;
      document.getElementById('vRate').textContent = `${rateBps >= 0 ? '+' : ''}${rateBps} bps`;

      const lcrPct = computeLcr(outShock, hqlaDrop);
      const { nii, evePct } = computeIrrbb(rateBps);

      renderOdometer(document.getElementById('simLcr'), `${fmt(lcrPct, 2)}%`);
      renderOdometer(document.getElementById('simNii'), `${nii >= 0 ? '+' : '-'}RM ${fmt(Math.abs(nii), 0)}m`);
      renderOdometer(document.getElementById('simEve'), `${evePct >= 0 ? '+' : ''}${fmt(evePct, 2)}%`);

      const lcrTone = lcrPct < 100 ? 'Red' : (lcrPct < 115 ? 'Amber' : 'Green');
      const lcrLbl = lcrPct < 100 ? 'Breach (<100%)' : (lcrPct < 115 ? 'Watch' : 'Safe');
      document.getElementById('simLcrBadge').innerHTML = statusDot(lcrTone, lcrLbl);

      const eveTone = evePct <= -15 ? 'Red' : (evePct <= -10 ? 'Amber' : 'Green');
      const eveLbl = evePct <= -15 ? 'Outlier Breach' : (evePct <= -10 ? 'Watch' : 'Inside -15%');
      document.getElementById('simEveBadge').innerHTML = statusDot(eveTone, eveLbl);

      const cashMsg = lcrPct < 100
        ? `Cash danger: LCR dropped to ${fmt(lcrPct, 1)}% (below the 100% legal floor), so the bank would trigger its emergency funding plan.`
        : (lcrPct < 115
          ? `Tight cash buffer: LCR is ${fmt(lcrPct, 1)}% — still legal, but inside the early-warning zone.`
          : `Cash looks strong: LCR is ${fmt(lcrPct, 1)}%, giving plenty of breathing room over the 100% floor.`);

      const rateMsg = rateBps > 0
        ? `A +${rateBps} bps rate hike adds +RM ${fmt(nii, 0)}m to next year's profit, while long-term value moves ${fmt(evePct, 2)}% of capital.`
        : (rateBps < 0
          ? `A ${rateBps} bps rate cut trims next year's profit by RM ${fmt(Math.abs(nii), 0)}m, while boosting long-term bond value by +${fmt(evePct, 2)}%.`
          : `With flat interest rates, both earnings and long-term capital stay unchanged.`);

      document.getElementById('simVerdict').textContent = `${cashMsg} ${rateMsg}`;
    }

    [sOutflow, sHqla, sRate].forEach(el => el.addEventListener('input', updateSim));
    document.querySelectorAll('.preset-btn').forEach(btn => {
      btn.addEventListener('click', () => {
        const [o, h, r] = btn.dataset.p.split(',').map(Number);
        sOutflow.value = o;
        sHqla.value = h;
        sRate.value = r;
        updateSim();
      });
    });

    updateSim();
  </script>
</body>
</html>
"""
    return (
        template
        .replace("__SHARED_CSS__", _SHARED_CSS)
        .replace("__THEME_JS__", _THEME_JS)
        .replace("__ODOMETER_JS__", _ODOMETER_JS)
        .replace("__DATA_JSON__", data_json)
        .replace("__EXCEL_HREF__", excel_href)
        .replace("__DASHBOARD_HREF__", dashboard_href)
        .replace("__DETAILS_HREF__", details_href)
        .replace("__GUIDE_HREF__", guide_href)
    )
