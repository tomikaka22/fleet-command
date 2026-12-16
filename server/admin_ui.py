"""Material You (Material Design 3) Responsive Admin & Balance WebUI for Fleet Command.

Served directly by FleetCommandHTTPServer at GET / and GET /admin with zero
external dependencies (works offline, on LAN, over USB adb reverse, and in Podman Quadlet).
"""

from __future__ import annotations

_LOGO_DATA_URI = "data:image/png;base64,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"

ADMIN_HTML = r"""<!DOCTYPE html>
<html lang="en" data-theme="dark">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover" />
<title>Fleet Command — Material You Console</title>
<link rel="icon" type="image/png" href="__PF_LOGO_URI__" />
<link rel="apple-touch-icon" href="__PF_LOGO_URI__" />
<style>
  /* ===== Material Design 3 (Material You) — Fleet Command Orange Palette ===== */
  :root,
  [data-theme="dark"] {
    --md-primary: #ff9f2e;
    --md-on-primary: #3d2100;
    --md-primary-container: #5e3500;
    --md-on-primary-container: #ffddb5;
    --md-secondary: #e2c19e;
    --md-secondary-container: #4a3723;
    --md-on-secondary-container: #ffdfbe;
    --md-tertiary: #b8cf9c;
    --md-tertiary-container: #394d26;
    --md-on-tertiary-container: #d4ebb7;
    --md-error: #ffb4ab;
    --md-error-container: #93000a;
    --md-on-error-container: #ffdad6;
    --md-surface: #13100d;
    --md-surface-dim: #13100d;
    --md-surface-container-lowest: #0e0b08;
    --md-surface-container-low: #1b1713;
    --md-surface-container: #201c17;
    --md-surface-container-high: #2b251f;
    --md-surface-container-highest: #362f28;
    --md-on-surface: #ede1d6;
    --md-on-surface-variant: #d3c4b5;
    --md-outline: #9b8e80;
    --md-outline-variant: #4f453b;
    --md-inverse-surface: #ede1d6;
    --md-inverse-on-surface: #322c26;
    --md-scrim: rgba(0, 0, 0, 0.62);
  }
  [data-theme="light"] {
    --md-primary: #b85d00;
    --md-on-primary: #ffffff;
    --md-primary-container: #ffddb5;
    --md-on-primary-container: #2e1500;
    --md-secondary: #74593e;
    --md-secondary-container: #ffdfbe;
    --md-on-secondary-container: #2a1704;
    --md-tertiary: #51663b;
    --md-tertiary-container: #d4ebb7;
    --md-on-tertiary-container: #102003;
    --md-error: #ba1a1a;
    --md-error-container: #ffdad6;
    --md-on-error-container: #410002;
    --md-surface: #fff8f3;
    --md-surface-dim: #e2d8ce;
    --md-surface-container-lowest: #ffffff;
    --md-surface-container-low: #fdf1e6;
    --md-surface-container: #f7ebdf;
    --md-surface-container-high: #f1e5d9;
    --md-surface-container-highest: #ebe0d4;
    --md-on-surface: #201b16;
    --md-on-surface-variant: #4f453b;
    --md-outline: #827568;
    --md-outline-variant: #d3c4b5;
    --md-inverse-surface: #352f29;
    --md-inverse-on-surface: #faeee3;
    --md-scrim: rgba(0, 0, 0, 0.4);
  }

  :root {
    --md-font: "Roboto", "Google Sans", system-ui, -apple-system, "Segoe UI", sans-serif;
    --md-mono: ui-monospace, "Roboto Mono", SFMono-Regular, Menlo, Consolas, monospace;
    --md-ease: cubic-bezier(0.2, 0, 0, 1);
  }

  * { box-sizing: border-box; -webkit-tap-highlight-color: transparent; }
  html, body {
    margin: 0; padding: 0;
    background: var(--md-surface);
    color: var(--md-on-surface);
    font-family: var(--md-font);
    min-height: 100vh;
    transition: background-color 0.25s var(--md-ease), color 0.25s var(--md-ease);
  }

  /* ===== App Shell: M3 Navigation Rail (Desktop) + Bottom Bar (Mobile) ===== */
  .shell { display: flex; min-height: 100vh; }

  .nav-rail {
    width: 88px; flex-shrink: 0;
    background: var(--md-surface-container-low);
    border-right: 1px solid var(--md-outline-variant);
    display: flex; flex-direction: column; align-items: center;
    padding: 16px 8px; gap: 10px;
    position: sticky; top: 0; height: 100vh; z-index: 30;
  }
  .rail-brand {
    width: 48px; height: 48px; border-radius: 16px;
    background: var(--md-primary-container); color: var(--md-on-primary-container);
    display: grid; place-items: center; font-weight: 800; font-size: 16px;
    letter-spacing: 0.5px; margin-bottom: 10px;
  }
  .nav-item {
    width: 72px; border: none; background: transparent; color: var(--md-on-surface-variant);
    display: flex; flex-direction: column; align-items: center; gap: 4px;
    padding: 4px 0; cursor: pointer; font-family: inherit;
  }
  .nav-pill {
    width: 56px; height: 32px; border-radius: 16px;
    display: grid; place-items: center;
    transition: background-color 0.2s var(--md-ease), color 0.2s var(--md-ease);
  }
  .nav-item:hover .nav-pill { background: color-mix(in srgb, var(--md-on-surface) 8%, transparent); }
  .nav-item.active .nav-pill { background: var(--md-secondary-container); color: var(--md-on-secondary-container); }
  .nav-item.active { color: var(--md-on-surface); font-weight: 700; }
  .nav-lbl { font-size: 12px; font-weight: 500; letter-spacing: 0.2px; }
  .nav-item.active .nav-lbl { font-weight: 700; }
  .nav-item svg { width: 22px; height: 22px; fill: currentColor; }

  .main-col { flex: 1; min-width: 0; display: flex; flex-direction: column; }

  /* ===== M3 Top App Bar ===== */
  .top-bar {
    position: sticky; top: 0; z-index: 20;
    background: color-mix(in srgb, var(--md-surface-container-low) 92%, transparent);
    backdrop-filter: blur(12px);
    border-bottom: 1px solid var(--md-outline-variant);
    padding: 12px 24px;
    display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 12px;
  }
  .top-title h1 { margin: 0; font-size: 21px; font-weight: 600; letter-spacing: -0.2px; }
  .top-title .sub { font-size: 12px; color: var(--md-on-surface-variant); margin-top: 2px; }
  .top-actions { display: flex; flex-wrap: wrap; align-items: center; gap: 8px; }

  /* ===== M3 Buttons & Chips ===== */
  .md-btn {
    font-family: inherit; font-size: 13px; font-weight: 600; letter-spacing: 0.1px;
    height: 38px; padding: 0 18px; border-radius: 9999px;
    border: none; cursor: pointer;
    display: inline-flex; align-items: center; justify-content: center; gap: 7px;
    transition: background-color 0.18s var(--md-ease), box-shadow 0.18s var(--md-ease), transform 0.1s;
    white-space: nowrap;
  }
  .md-btn:active { transform: scale(0.98); }
  .md-btn svg { width: 18px; height: 18px; fill: currentColor; }
  .md-btn.filled { background: var(--md-primary); color: var(--md-on-primary); }
  .md-btn.filled:hover { filter: brightness(1.06); box-shadow: 0 2px 8px rgba(0,0,0,0.22); }
  .md-btn.tonal { background: var(--md-secondary-container); color: var(--md-on-secondary-container); }
  .md-btn.tonal:hover { filter: brightness(1.07); }
  .md-btn.outlined { background: transparent; color: var(--md-on-surface); border: 1px solid var(--md-outline-variant); }
  .md-btn.outlined:hover { background: color-mix(in srgb, var(--md-on-surface) 8%, transparent); border-color: var(--md-outline); }
  .md-btn.danger { background: transparent; color: var(--md-error); border: 1px solid color-mix(in srgb, var(--md-error) 38%, transparent); }
  .md-btn.danger:hover { background: var(--md-error-container); color: var(--md-on-error-container); border-color: transparent; }
  .md-btn.ghost { background: transparent; color: var(--md-on-surface-variant); border: none; }
  .md-btn.ghost:hover { background: color-mix(in srgb, var(--md-on-surface) 10%, transparent); color: var(--md-on-surface); }
  .md-btn.ghost.err:hover { background: var(--md-error-container); color: var(--md-on-error-container); }
  .md-btn.sm { height: 32px; padding: 0 13px; font-size: 12px; }
  .md-btn.icon { width: 38px; padding: 0; background: var(--md-surface-container-high); color: var(--md-on-surface); }
  .md-btn.icon-sm { width: 32px; height: 32px; padding: 0; border-radius: 50%; }
  .md-btn.icon-sm svg { width: 16px; height: 16px; }

  .chip {
    display: inline-flex; align-items: center; gap: 6px;
    height: 30px; padding: 0 12px; border-radius: 8px;
    font-size: 12px; font-weight: 600;
    background: var(--md-surface-container-high); color: var(--md-on-surface-variant);
    border: 1px solid var(--md-outline-variant);
  }
  .chip.primary { background: var(--md-primary-container); color: var(--md-on-primary-container); border-color: transparent; }
  .chip.tertiary { background: var(--md-tertiary-container); color: var(--md-on-tertiary-container); border-color: transparent; }
  .chip.error { background: var(--md-error-container); color: var(--md-on-error-container); border-color: transparent; }
  .status-dot { width: 8px; height: 8px; border-radius: 50%; background: #4ade80; }
  .status-dot.err { background: var(--md-error); }

  /* ===== Content Container ===== */
  .content { max-width: 1360px; width: 100%; margin: 0 auto; padding: 20px 24px 110px; }
  .panel { display: none; animation: fadeIn 0.2s var(--md-ease); }
  .panel.active { display: block; }
  @keyframes fadeIn { from { opacity: 0; transform: translateY(4px); } to { opacity: 1; transform: translateY(0); } }

  /* ===== KPI Row ===== */
  .kpi-grid {
    display: grid; gap: 14px;
    grid-template-columns: repeat(auto-fit, minmax(185px, 1fr));
    margin-bottom: 20px;
  }
  .kpi-card {
    background: var(--md-surface-container);
    border-radius: 24px; padding: 18px 20px;
    display: flex; flex-direction: column; gap: 4px;
  }
  .kpi-card .k-lbl { font-size: 12px; font-weight: 600; color: var(--md-on-surface-variant); }
  .kpi-card .k-val { font-size: 30px; font-weight: 700; letter-spacing: -0.5px; color: var(--md-on-surface); font-variant-numeric: tabular-nums; }
  .kpi-card .k-sub { font-size: 12px; color: var(--md-on-surface-variant); }

  /* ===== M3 Cards ===== */
  .m3-card {
    background: var(--md-surface-container);
    border-radius: 24px; padding: 20px; margin-bottom: 18px;
  }
  .m3-card-head {
    display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between;
    gap: 12px; margin-bottom: 16px;
  }
  .m3-card-head h2 { margin: 0; font-size: 18px; font-weight: 600; display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
  .m3-card-head .desc { font-size: 13px; color: var(--md-on-surface-variant); margin-top: 3px; }

  /* ===== Room Cards ===== */
  .rooms-grid { display: grid; gap: 14px; grid-template-columns: repeat(auto-fit, minmax(320px, 1fr)); }
  .room-card {
    background: var(--md-surface-container-low);
    border: 1px solid color-mix(in srgb, var(--md-outline-variant) 55%, transparent);
    border-radius: 20px; padding: 16px 18px;
    display: flex; flex-direction: column; gap: 12px;
    transition: border-color 0.2s, background-color 0.2s;
  }
  .room-card.simulating {
    background: var(--md-surface-container-high);
    border-color: var(--md-primary);
  }
  .room-row { display: flex; justify-content: space-between; align-items: flex-start; gap: 8px; }
  .room-name { font-size: 16px; font-weight: 600; letter-spacing: -0.1px; }
  .room-meta { font-size: 12px; color: var(--md-on-surface-variant); margin-top: 3px; }
  .room-controls {
    display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 8px;
    padding-top: 10px; border-top: 1px solid color-mix(in srgb, var(--md-outline-variant) 50%, transparent);
  }
  .stepper {
    display: inline-flex; align-items: center; gap: 4px;
    background: var(--md-surface-container); border: 1px solid color-mix(in srgb, var(--md-outline-variant) 65%, transparent);
    border-radius: 999px; padding: 2px 3px;
  }
  .stepper button {
    width: 26px; height: 26px; border-radius: 50%; border: none;
    background: transparent; color: var(--md-on-surface);
    font-weight: 700; font-size: 15px; cursor: pointer; display: grid; place-items: center;
    transition: background-color 0.14s;
  }
  .stepper button:hover { background: var(--md-secondary-container); color: var(--md-on-secondary-container); }
  .stepper span { font-size: 12px; font-weight: 600; padding: 0 6px; font-variant-numeric: tabular-nums; color: var(--md-on-surface-variant); }

  /* ===== M3 Segmented Button ===== */
  .seg-group {
    display: inline-flex; border-radius: 9999px; overflow: hidden;
    border: 1px solid var(--md-outline); background: var(--md-surface-container-low);
  }
  .seg-btn {
    border: none; background: transparent; color: var(--md-on-surface);
    padding: 10px 18px; font-family: inherit; font-size: 13px; font-weight: 600;
    cursor: pointer; display: inline-flex; align-items: center; gap: 6px;
    transition: background-color 0.18s var(--md-ease);
  }
  .seg-btn + .seg-btn { border-left: 1px solid var(--md-outline); }
  .seg-btn.active { background: var(--md-secondary-container); color: var(--md-on-secondary-container); }

  /* ===== Settings Grid & M3 Controls ===== */
  .toolbar-row {
    display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between;
    gap: 12px; margin-bottom: 16px;
  }
  .search-box {
    display: flex; align-items: center; gap: 8px;
    background: var(--md-surface-container-high); border-radius: 9999px;
    padding: 0 16px; height: 44px; min-width: 240px; flex: 1; max-width: 420px;
  }
  .search-box input {
    border: none; background: transparent; color: var(--md-on-surface);
    font-family: inherit; font-size: 14px; width: 100%; outline: none;
  }
  .settings-grid { display: grid; gap: 16px; grid-template-columns: repeat(auto-fit, minmax(360px, 1fr)); }

  .setting-row {
    padding: 12px 0; border-bottom: 1px solid var(--md-outline-variant);
    display: flex; flex-direction: column; gap: 8px;
  }
  .setting-row:last-child { border-bottom: none; padding-bottom: 2px; }
  .setting-row.hidden { display: none; }
  .setting-head { display: flex; justify-content: space-between; align-items: center; gap: 12px; }
  .setting-title { font-size: 14px; font-weight: 600; display: flex; align-items: center; flex-wrap: wrap; gap: 6px; }
  .setting-desc { font-size: 12px; color: var(--md-on-surface-variant); line-height: 1.4; }
  .live-badge {
    font-size: 10px; font-weight: 700; padding: 2px 7px; border-radius: 6px;
    background: var(--md-primary-container); color: var(--md-on-primary-container);
  }
  .relog-badge {
    font-size: 10px; font-weight: 700; padding: 2px 7px; border-radius: 6px;
    background: var(--md-tertiary-container); color: var(--md-on-tertiary-container);
  }

  /* M3 Slider + Outlined Number Input */
  .slider-row { display: flex; align-items: center; gap: 12px; }
  input[type="range"].m3-slider {
    -webkit-appearance: none; appearance: none;
    flex: 1; height: 8px; border-radius: 999px;
    background: var(--md-surface-container-highest); outline: none; cursor: pointer;
  }
  input[type="range"].m3-slider::-webkit-slider-thumb {
    -webkit-appearance: none; appearance: none;
    width: 22px; height: 22px; border-radius: 50%;
    background: var(--md-primary); border: 3px solid var(--md-surface-container);
    box-shadow: 0 2px 6px rgba(0,0,0,0.35); cursor: pointer;
    transition: transform 0.12s var(--md-ease);
  }
  input[type="range"].m3-slider::-webkit-slider-thumb:hover { transform: scale(1.16); }
  input[type="range"].m3-slider::-moz-range-thumb {
    width: 20px; height: 20px; border-radius: 50%;
    background: var(--md-primary); border: 3px solid var(--md-surface-container); cursor: pointer;
  }
  .m3-num {
    width: 88px; height: 38px; border-radius: 12px;
    border: 1px solid var(--md-outline); background: var(--md-surface-container-lowest);
    color: var(--md-on-surface); font-family: var(--md-mono); font-size: 13px; font-weight: 600;
    padding: 0 10px; text-align: right; outline: none;
  }
  .m3-num:focus { border-color: var(--md-primary); border-width: 2px; }

  /* M3 Thick Switch (52x32dp) */
  .m3-switch { position: relative; display: inline-block; width: 52px; height: 32px; flex-shrink: 0; }
  .m3-switch input { opacity: 0; width: 0; height: 0; }
  .m3-track {
    position: absolute; inset: 0; border-radius: 9999px; cursor: pointer;
    background: var(--md-surface-container-highest); border: 2px solid var(--md-outline);
    transition: all 0.2s var(--md-ease);
  }
  .m3-track:before {
    content: ""; position: absolute; width: 16px; height: 16px; left: 6px; top: 6px;
    border-radius: 50%; background: var(--md-outline);
    transition: all 0.2s var(--md-ease);
  }
  .m3-switch input:checked + .m3-track {
    background: var(--md-primary); border-color: var(--md-primary);
  }
  .m3-switch input:checked + .m3-track:before {
    width: 24px; height: 24px; left: 22px; top: 2px;
    background: var(--md-on-primary);
  }

  /* ===== Tables & Logs ===== */
  .table-wrap { overflow-x: auto; }
  table.m3-table { width: 100%; border-collapse: collapse; font-size: 13px; }
  table.m3-table th, table.m3-table td {
    padding: 10px 12px; text-align: left; border-bottom: 1px solid var(--md-outline-variant);
  }
  table.m3-table th { font-size: 11px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.6px; color: var(--md-on-surface-variant); }
  .hp-track { width: 68px; height: 7px; border-radius: 999px; background: var(--md-surface-container-highest); overflow: hidden; display: inline-block; vertical-align: middle; margin-right: 4px; }
  .hp-bar { height: 100%; background: var(--md-primary); }

  .log-console {
    background: var(--md-surface-container-lowest);
    border: 1px solid var(--md-outline-variant); border-radius: 16px;
    padding: 14px; font-family: var(--md-mono); font-size: 12px; line-height: 1.55;
    max-height: 520px; overflow-y: auto; white-space: pre-wrap; word-break: break-word;
  }
  .log-WARNING, .log-WARN { color: #f5bf5a; }
  .log-ERROR { color: var(--md-error); }

  /* ===== M3 Floating Action Save Bar (Extended FAB style) ===== */
  .fab-bar {
    position: fixed; right: 24px; bottom: 24px; z-index: 40;
    background: var(--md-primary-container); color: var(--md-on-primary-container);
    border-radius: 24px; padding: 12px 16px;
    box-shadow: 0 8px 28px rgba(0,0,0,0.42);
    display: flex; align-items: center; gap: 12px; flex-wrap: wrap;
    transition: transform 0.22s var(--md-ease), opacity 0.22s var(--md-ease);
  }
  .fab-bar.hidden { transform: translateY(120px); opacity: 0; pointer-events: none; }

  /* ===== M3 Snackbar & Dialog ===== */
  #snackbar {
    position: fixed; left: 50%; bottom: 24px; transform: translate(-50%, 80px);
    background: var(--md-inverse-surface); color: var(--md-inverse-on-surface);
    padding: 12px 20px; border-radius: 12px; font-size: 13px; font-weight: 500;
    box-shadow: 0 6px 20px rgba(0,0,0,0.35); z-index: 60; opacity: 0;
    transition: all 0.22s var(--md-ease); pointer-events: none;
  }
  #snackbar.show { transform: translate(-50%, 0); opacity: 1; }

  .dialog-scrim {
    position: fixed; inset: 0; background: var(--md-scrim);
    display: none; place-items: center; z-index: 70; padding: 16px;
  }
  .dialog-scrim.open { display: grid; }
  .m3-dialog {
    background: var(--md-surface-container-high); border-radius: 28px;
    padding: 24px; width: 100%; max-width: 460px; max-height: 90vh; overflow-y: auto;
    box-shadow: 0 12px 36px rgba(0,0,0,0.45);
  }
  .m3-dialog h3 { margin: 0 0 8px; font-size: 20px; }
  .m3-dialog input[type="password"],
  .m3-dialog input[type="text"],
  .m3-dialog input[type="number"],
  .m3-dialog select {
    width: 100%; height: 44px; border-radius: 12px; margin-top: 6px;
    border: 1px solid var(--md-outline); background: var(--md-surface-container-lowest);
    color: var(--md-on-surface); padding: 0 12px; font-size: 14px; font-family: inherit;
  }
  .dlg-grid { display: grid; gap: 12px; grid-template-columns: 1fr 1fr; margin: 14px 0 18px; }
  .dlg-full { grid-column: 1 / -1; }
  .dlg-lbl { font-size: 12px; font-weight: 600; color: var(--md-on-surface-variant); display: block; }
  .bp-grid { display: grid; gap: 10px; grid-template-columns: repeat(auto-fill, minmax(300px, 1fr)); }
  .bp-card {
    background: var(--md-surface-container-low);
    border: 1px solid color-mix(in srgb, var(--md-outline-variant) 55%, transparent);
    border-radius: 16px; padding: 12px 14px;
    display: flex; align-items: center; justify-content: space-between; gap: 12px;
    transition: border-color 0.18s, background-color 0.18s;
  }
  .bp-card:hover { border-color: var(--md-outline); background: var(--md-surface-container-high); }
  .bp-info { min-width: 0; display: flex; flex-direction: column; gap: 5px; }
  .bp-desc { font-size: 11.5px; color: var(--md-on-surface-variant); line-height: 1.35; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
  .bp-acts { display: flex; align-items: center; gap: 6px; flex-shrink: 0; }
  .srv-stopped { opacity: 0.68; border-style: dashed !important; }
  .srv-footer {
    display: flex; align-items: center; justify-content: space-between; gap: 8px; flex-wrap: wrap;
    padding-top: 10px; border-top: 1px solid color-mix(in srgb, var(--md-outline-variant) 50%, transparent);
  }
  .srv-actions { display: flex; flex-wrap: wrap; gap: 6px; align-items: center; }
  .srv-stats { font-size: 12.5px; color: var(--md-on-surface-variant); display: flex; flex-wrap: wrap; gap: 6px; align-items: center; }
  .srv-stats .sep { opacity: 0.4; }
  .status-pill {
    display: inline-flex; align-items: center; gap: 5px;
    font-size: 11px; font-weight: 700; letter-spacing: 0.3px;
    color: var(--md-on-surface-variant); padding: 3px 8px; border-radius: 999px;
    background: var(--md-surface-container);
  }
  .status-pill.up { color: #4ade80; background: rgba(74, 222, 128, 0.12); }
  [data-theme="light"] .status-pill.up { color: #15803d; background: #dcfce7; }
  .status-pill.off { color: var(--md-error); background: color-mix(in srgb, var(--md-error) 12%, transparent); }
  .qs-btn {
    border: none; background: transparent; color: var(--md-on-surface-variant);
    height: 26px; padding: 0 8px; border-radius: 999px; cursor: pointer;
    font-family: inherit; font-size: 11px; font-weight: 700;
    display: inline-flex; align-items: center; gap: 4px;
    transition: background-color 0.15s, color 0.15s;
  }
  .qs-btn:hover { background: color-mix(in srgb, var(--md-on-surface) 10%, transparent); color: var(--md-on-surface); }
  .qs-btn.active { background: var(--md-tertiary-container); color: var(--md-on-tertiary-container); cursor: default; }
  .server-chips { display: flex; flex-wrap: wrap; gap: 6px; }
  .server-chip {
    border: 1px solid color-mix(in srgb, var(--md-outline-variant) 75%, transparent);
    background: transparent;
    color: var(--md-on-surface-variant); height: 32px; padding: 0 12px; border-radius: 9999px;
    font-family: inherit; font-size: 12px; font-weight: 600; cursor: pointer;
    display: inline-flex; align-items: center; gap: 7px; transition: all 0.16s var(--md-ease);
  }
  .server-chip:hover { background: color-mix(in srgb, var(--md-on-surface) 6%, transparent); color: var(--md-on-surface); }
  .server-chip.active {
    background: var(--md-secondary-container); color: var(--md-on-secondary-container);
    border-color: transparent;
  }
  .dot-teal { background: #2dd4bf; } .dot-amber { background: #fbbf24; } .dot-sky { background: #38bdf8; }
  .dot-purple { background: #c084fc; } .dot-emerald { background: #34d399; } .dot-rose { background: #fb7185; } .dot-indigo { background: #818cf8; }
  .c-dot { width: 8px; height: 8px; border-radius: 50%; flex-shrink: 0; }
  .preset-pill {
    display: inline-flex; align-items: center;
    border-radius: 9999px; overflow: hidden;
    border: 1px solid var(--md-outline-variant);
    background: var(--md-surface-container-low);
    transition: border-color 0.16s var(--md-ease);
  }
  .preset-pill:hover { border-color: var(--md-primary); }
  .preset-pill-main {
    border: none; background: transparent; color: var(--md-on-surface);
    height: 32px; padding: 0 11px 0 12px;
    font-family: inherit; font-size: 12px; font-weight: 600; cursor: pointer;
    display: inline-flex; align-items: center; gap: 6px;
  }
  .preset-pill-main:hover { background: color-mix(in srgb, var(--md-primary) 10%, transparent); }
  .preset-pill-edit {
    border: none; border-left: 1px solid var(--md-outline-variant);
    background: transparent; color: var(--md-on-surface-variant);
    height: 32px; width: 30px; cursor: pointer;
    display: inline-grid; place-items: center; font-size: 13px;
  }
  .preset-pill-edit:hover { background: var(--md-secondary-container); color: var(--md-on-secondary-container); }
  .color-swatch-row { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 6px; }
  .color-swatch {
    width: 28px; height: 28px; border-radius: 50%; border: 2px solid transparent;
    cursor: pointer; padding: 0; transition: transform 0.14s, border-color 0.14s;
  }
  .color-swatch:hover { transform: scale(1.12); }
  .color-swatch.active { border-color: var(--md-on-surface); transform: scale(1.14); box-shadow: 0 0 0 2px var(--md-surface-container-high) inset; }

  /* ===== Pretty Colored Balance Tags (New Balance / 2012 Classic / Blueprints) ===== */
  .bal-tag {
    display: inline-flex; align-items: center; gap: 5px;
    padding: 3px 10px; border-radius: 9999px; font-size: 11px; font-weight: 700;
    letter-spacing: 0.25px; white-space: nowrap;
    border: 1px solid transparent;
  }
  .bal-tag .t-dot { width: 7px; height: 7px; border-radius: 50%; background: currentColor; }

  .tag-teal    { background: rgba(20, 184, 166, 0.18); color: #5eead4; border-color: rgba(45, 212, 191, 0.45); }
  .tag-amber   { background: rgba(245, 158, 11, 0.18); color: #fcd34d; border-color: rgba(251, 191, 36, 0.48); }
  .tag-sky     { background: rgba(56, 189, 248, 0.18); color: #7dd3fc; border-color: rgba(56, 189, 248, 0.45); }
  .tag-purple  { background: rgba(192, 132, 252, 0.18); color: #e9d5ff; border-color: rgba(192, 132, 252, 0.45); }
  .tag-emerald { background: rgba(52, 211, 153, 0.18); color: #6ee7b7; border-color: rgba(52, 211, 153, 0.45); }
  .tag-rose    { background: rgba(251, 113, 133, 0.18); color: #fda4af; border-color: rgba(251, 113, 133, 0.45); }
  .tag-indigo  { background: rgba(129, 140, 248, 0.18); color: #c7d2fe; border-color: rgba(129, 140, 248, 0.45); }

  [data-theme="light"] .tag-teal    { background: #ccfbf1; color: #0f766e; border-color: #5eead4; }
  [data-theme="light"] .tag-amber   { background: #fef3c7; color: #b45309; border-color: #fcd34d; }
  [data-theme="light"] .tag-sky     { background: #e0f2fe; color: #0369a1; border-color: #7dd3fc; }
  [data-theme="light"] .tag-purple  { background: #f3e8ff; color: #7e22ce; border-color: #d8b4fe; }
  [data-theme="light"] .tag-emerald { background: #d1fae5; color: #047857; border-color: #6ee7b7; }
  [data-theme="light"] .tag-rose    { background: #ffe4e6; color: #be123c; border-color: #fda4af; }
  [data-theme="light"] .tag-indigo  { background: #e0e7ff; color: #4338ca; border-color: #a5b4fc; }

  .accent-teal    { border-left: 3px solid #2dd4bf !important; }
  .accent-amber   { border-left: 3px solid #fbbf24 !important; }
  .accent-sky     { border-left: 3px solid #38bdf8 !important; }
  .accent-purple  { border-left: 3px solid #c084fc !important; }
  .accent-emerald { border-left: 3px solid #34d399 !important; }
  .accent-rose    { border-left: 3px solid #fb7185 !important; }
  .accent-indigo  { border-left: 3px solid #818cf8 !important; }

  /* Compact Managed Servers Strip */
  .srv-deck { display: grid; gap: 14px; grid-template-columns: repeat(auto-fit, minmax(340px, 1fr)); }
  .srv-tile {
    background: var(--md-surface-container-low);
    border: 1px solid color-mix(in srgb, var(--md-outline-variant) 55%, transparent);
    border-radius: 20px; padding: 16px 18px; display: flex; flex-direction: column; gap: 12px;
  }
  .srv-tile.stopped { opacity: 0.68; border-style: dashed; }
  .bp-drawer { margin-top: 18px; padding-top: 16px; border-top: 1px solid color-mix(in srgb, var(--md-outline-variant) 50%, transparent); }
  .bp-drawer.hidden { display: none; }
  .filter-bar { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; }

  /* ===== Mobile M3 Bottom Navigation Bar (< 860px) ===== */
  .bottom-nav { display: none; }
  @media (max-width: 860px) {
    .nav-rail { display: none; }
    .top-bar { padding: 12px 14px; }
    .content { padding: 14px 12px 150px; }
    .settings-grid, .rooms-grid { grid-template-columns: 1fr; }
    .bottom-nav {
      display: flex; justify-content: space-around; align-items: center;
      position: fixed; left: 0; right: 0; bottom: 0; z-index: 35;
      height: 74px; padding-bottom: env(safe-area-inset-bottom, 0px);
      background: var(--md-surface-container);
      border-top: 1px solid var(--md-outline-variant);
    }
    .fab-bar { left: 12px; right: 12px; bottom: 86px; justify-content: space-between; }
    #snackbar { bottom: 90px; }
  }
</style>
</head>
<body>
<div class="shell">
  <!-- Desktop M3 Navigation Rail -->
  <aside class="nav-rail" aria-label="Main navigation">
    <div class="rail-brand" title="Fleet Command" style="background:none;padding:0;overflow:hidden;"><img src="__PF_LOGO_URI__" alt="FC" style="width:44px;height:44px;border-radius:14px;display:block;" /></div>
    <button class="nav-item active" data-tab="overview" onclick="switchTab('overview')">
      <span class="nav-pill"><svg viewBox="0 0 24 24"><path d="M3 13h8V3H3v10zm0 8h8v-6H3v6zm10 0h8V11h-8v10zm0-18v6h8V3h-8z"/></svg></span>
      <span class="nav-lbl">Servers</span>
    </button>
    <button class="nav-item" data-tab="balance" onclick="switchTab('balance')">
      <span class="nav-pill"><svg viewBox="0 0 24 24"><path d="M3 17v2h6v-2H3zM3 5v2h10V5H3zm10 16v-2h8v-2h-8v-2h-2v6h2zM7 9v2H3v2h4v2h2V9H7zm14 4v-2H11v2h10zm-6-4h2V7h4V5h-4V3h-2v6z"/></svg></span>
      <span class="nav-lbl">Tune</span>
    </button>
    <button class="nav-item" data-tab="pilots" onclick="switchTab('pilots')">
      <span class="nav-pill"><svg viewBox="0 0 24 24"><path d="M16 11c1.66 0 2.99-1.34 2.99-3S17.66 5 16 5s-3 1.34-3 3 1.34 3 3 3zm-8 0c1.66 0 2.99-1.34 2.99-3S9.66 5 8 5 5 6.34 5 8s1.34 3 3 3zm0 2c-2.33 0-7 1.17-7 3.5V19h14v-2.5c0-2.33-4.67-3.5-7-3.5zm8 0c-.29 0-.62.02-.97.05 1.16.84 1.97 1.97 1.97 3.45V19h6v-2.5c0-2.33-4.67-3.5-7-3.5z"/></svg></span>
      <span class="nav-lbl">Pilots</span>
    </button>
    <button class="nav-item" data-tab="logs" onclick="switchTab('logs')">
      <span class="nav-pill"><svg viewBox="0 0 24 24"><path d="M20 4H4c-1.1 0-2 .9-2 2v12c0 1.1.9 2 2 2h16c1.1 0 2-.9 2-2V6c0-1.1-.9-2-2-2zM7.5 17l-1.41-1.41L9.67 12 6.09 8.41 7.5 7l5 5-5 5zm10.5 0h-6v-2h6v2z"/></svg></span>
      <span class="nav-lbl">Logs</span>
    </button>
  </aside>

  <div class="main-col">
    <!-- M3 Top App Bar -->
    <header class="top-bar">
      <div class="top-title">
        <h1>Fleet Command</h1>
        <div class="sub" id="server-endpoints">Connecting to server...</div>
      </div>
      <div class="top-actions">
        <span class="chip" id="conn-chip"><span class="status-dot" id="conn-dot"></span><span id="conn-text">Online</span></span>
        <button class="md-btn icon" id="btn-theme" onclick="toggleTheme()" title="Toggle Light / Dark theme" aria-label="Toggle theme">
          <svg viewBox="0 0 24 24"><path d="M12 3a9 9 0 1 0 9 9c0-.46-.04-.92-.1-1.36a5.389 5.389 0 0 1-4.4 2.26 5.403 5.403 0 0 1-3.14-9.8c-.44-.06-.9-.1-1.36-.1z"/></svg>
        </button>
        <button class="md-btn tonal sm" id="btn-auto" onclick="toggleAuto()">Auto: ON</button>
        <button class="md-btn outlined sm" onclick="refreshOverview()">Refresh</button>
      </div>
    </header>

    <main class="content">
      <!-- PANEL 1: SERVER MANAGER -->
      <section id="tab-overview" class="panel active">
        <div class="kpi-grid">
          <div class="kpi-card"><div class="k-lbl">Running Servers</div><div class="k-val" id="kpi-servers">0/0</div><div class="k-sub" id="kpi-ports">Ports —</div></div>
          <div class="kpi-card"><div class="k-lbl">Human Pilots</div><div class="k-val" id="kpi-humans">0</div><div class="k-sub" id="kpi-tcp">0 TCP sockets</div></div>
          <div class="kpi-card"><div class="k-lbl">Active AI Fleet</div><div class="k-val" id="kpi-bots">0</div><div class="k-sub" id="kpi-rooms-sub">0 simulating rooms</div></div>
          <div class="kpi-card"><div class="k-lbl">Registered Pilots</div><div class="k-val" id="kpi-users">0</div><div class="k-sub" id="kpi-factions">Inc 0 · Omn 0</div></div>
          <div class="kpi-card"><div class="k-lbl">Uptime</div><div class="k-val" id="kpi-uptime">0s</div><div class="k-sub" id="kpi-mega">Mega-Cannon: 5010</div></div>
        </div>

        <!-- Unified Server Fleet Control Deck -->
        <div class="m3-card">
          <div class="m3-card-head">
            <div>
              <h2>Managed Servers</h2>
              <div class="desc">Start, stop, restart, or spin up dedicated TCP servers. Quick Select always enters the highlighted server.</div>
            </div>
            <div style="display:flex;gap:8px;flex-wrap:wrap;align-items:center;">
              <button class="md-btn danger sm" onclick="resetToDefaults()">Reset Defaults</button>
              <button class="md-btn filled sm" onclick="openCreateServerModal()">
                <svg viewBox="0 0 24 24"><path d="M19 13h-6v6h-2v-6H5v-2h6V5h2v6h6v2z"/></svg>
                New Server
              </button>
            </div>
          </div>
          <div class="srv-deck" id="servers-deck"></div>
          <div class="bp-drawer" id="bp-drawer">
            <div style="display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:8px;margin-bottom:10px;">
              <div style="font-size:12px;font-weight:700;letter-spacing:0.4px;text-transform:uppercase;color:var(--md-on-surface-variant);">Balance Presets</div>
              <button class="md-btn outlined sm" onclick="openPresetEditor(null)">+ New Preset</button>
            </div>
            <div class="bp-grid" id="blueprints-grid"></div>
          </div>
        </div>

        <!-- Merged Match Rooms Grid (New Balance + 2012 Classic + Custom together with colored tags) -->
        <div class="m3-card">
          <div class="m3-card-head">
            <div>
              <h2>All Match Rooms</h2>
              <div class="desc">Custom Balance, 2012 Classic, and custom servers merged in one view — click a tag chip to filter.</div>
            </div>
            <div class="filter-bar" id="room-filter-bar"></div>
          </div>
          <div class="rooms-grid" id="merged-rooms-grid"></div>
        </div>
      </section>

      <!-- PANEL 2: BALANCE & TUNING -->
      <section id="tab-balance" class="panel">
        <div class="m3-card" style="padding:16px 20px;">
          <div class="toolbar-row" style="margin-bottom:12px;">
            <div>
              <div style="font-size:15px;font-weight:700;">Select Managed Server to Tune</div>
              <div class="setting-desc">Every server has its own independent 36-knob balance profile saved to <code>data/servers.json</code>.</div>
            </div>
            <div class="server-chips" id="tune-server-chips"></div>
          </div>

          <div class="toolbar-row" style="margin-bottom:0;">
            <div class="search-box">
              <svg width="18" height="18" viewBox="0 0 24 24" fill="currentColor" style="opacity:0.7"><path d="M15.5 14h-.79l-.28-.27A6.471 6.471 0 0 0 16 9.5 6.5 6.5 0 1 0 9.5 16c1.61 0 3.09-.59 4.23-1.57l.27.28v.79l5 4.99L20.49 19l-4.99-5zm-6 0C7.01 14 5 11.99 5 9.5S7.01 5 9.5 5 14 7.01 14 9.5 11.99 14 9.5 14z"/></svg>
              <input type="text" id="setting-filter" placeholder="Filter settings (e.g. player, bot, speed, mega, respawn)..." oninput="filterSettings()" />
            </div>
            <div id="preset-bar" style="display:flex;flex-wrap:wrap;gap:8px;align-items:center;"></div>
          </div>
        </div>

        <div class="settings-grid">
          <div class="m3-card"><div class="m3-card-head"><div><h2>Matchmaking &amp; Room Limits</h2><div class="desc">Player caps, rank limits &amp; Quick Select sort priority</div></div></div><div id="group-rooms"></div></div>
          <div class="m3-card"><div class="m3-card-head"><div><h2>AI Fleet &amp; Behavior</h2><div class="desc">Bot count, skill, damage, objectives &amp; drops</div></div></div><div id="group-ai"></div></div>
          <div class="m3-card"><div class="m3-card-head"><div><h2>Ships &amp; Survivability</h2><div class="desc">Hull, shields, energy, flight speed &amp; agility</div></div></div><div id="group-ships"></div></div>
          <div class="m3-card"><div class="m3-card-head"><div><h2>Weapons &amp; Overheat</h2><div class="desc">Damage, projectile velocity, cadence &amp; heat bars</div></div></div><div id="group-weapons"></div></div>
          <div class="m3-card"><div class="m3-card-head"><div><h2>Match Rules, Arena &amp; Rewards</h2><div class="desc">Mega-cannon, asteroids, respawn timer &amp; KP prizes</div></div></div><div id="group-rules"></div></div>
          <div class="m3-card"><div class="m3-card-head"><div><h2>Progression, Shop &amp; Accounts</h2><div class="desc">KP unlocks, expansions, tutorial &amp; onboarding</div></div></div><div id="group-qol"></div></div>
        </div>
      </section>

      <!-- PANEL 3: REGISTERED PILOTS -->
      <section id="tab-pilots" class="panel">
        <div class="m3-card">
          <div class="m3-card-head">
            <div><h2>Registered Pilots</h2><div class="desc" id="pilots-count">0 pilots</div></div>
          </div>
          <div class="table-wrap">
            <table class="m3-table">
              <thead><tr><th>ID</th><th>Pilot</th><th>Faction</th><th>Class</th><th>Kill Points</th><th>Deaths</th><th>Player Kills</th><th>Bot Kills</th><th>Expansions</th></tr></thead>
              <tbody id="pilots-tbody"></tbody>
            </table>
          </div>
        </div>
      </section>

      <!-- PANEL 4: LIVE LOGS -->
      <section id="tab-logs" class="panel">
        <div class="m3-card">
          <div class="m3-card-head">
            <div><h2>Live Server Console</h2><div class="desc">Last 150 server events</div></div>
          </div>
          <div class="log-console" id="log-box"></div>
        </div>
      </section>
    </main>
  </div>
</div>

<!-- Mobile M3 Bottom Navigation Bar -->
<nav class="bottom-nav" aria-label="Mobile navigation">
  <button class="nav-item active" data-tab="overview" onclick="switchTab('overview')">
    <span class="nav-pill"><svg viewBox="0 0 24 24"><path d="M3 13h8V3H3v10zm0 8h8v-6H3v6zm10 0h8V11h-8v10zm0-18v6h8V3h-8z"/></svg></span>
    <span class="nav-lbl">Overview</span>
  </button>
  <button class="nav-item" data-tab="balance" onclick="switchTab('balance')">
    <span class="nav-pill"><svg viewBox="0 0 24 24"><path d="M3 17v2h6v-2H3zM3 5v2h10V5H3zm10 16v-2h8v-2h-8v-2h-2v6h2zM7 9v2H3v2h4v2h2V9H7zm14 4v-2H11v2h10zm-6-4h2V7h4V5h-4V3h-2v6z"/></svg></span>
    <span class="nav-lbl">Tune</span>
  </button>
  <button class="nav-item" data-tab="pilots" onclick="switchTab('pilots')">
    <span class="nav-pill"><svg viewBox="0 0 24 24"><path d="M16 11c1.66 0 2.99-1.34 2.99-3S17.66 5 16 5s-3 1.34-3 3 1.34 3 3 3zm-8 0c1.66 0 2.99-1.34 2.99-3S9.66 5 8 5 5 6.34 5 8s1.34 3 3 3zm0 2c-2.33 0-7 1.17-7 3.5V19h14v-2.5c0-2.33-4.67-3.5-7-3.5zm8 0c-.29 0-.62.02-.97.05 1.16.84 1.97 1.97 1.97 3.45V19h6v-2.5c0-2.33-4.67-3.5-7-3.5z"/></svg></span>
    <span class="nav-lbl">Pilots</span>
  </button>
  <button class="nav-item" data-tab="logs" onclick="switchTab('logs')">
    <span class="nav-pill"><svg viewBox="0 0 24 24"><path d="M20 4H4c-1.1 0-2 .9-2 2v12c0 1.1.9 2 2 2h16c1.1 0 2-.9 2-2V6c0-1.1-.9-2-2-2zM7.5 17l-1.41-1.41L9.67 12 6.09 8.41 7.5 7l5 5-5 5zm10.5 0h-6v-2h6v2z"/></svg></span>
    <span class="nav-lbl">Logs</span>
  </button>
</nav>

<!-- M3 Extended FAB Save Bar -->
<div class="fab-bar hidden" id="save-bar">
  <div>
    <div style="font-weight:700;font-size:14px;" id="dirty-count">Unsaved changes</div>
    <div style="font-size:11px;opacity:0.85;" id="save-target-file">data/servers.json</div>
  </div>
  <div style="display:flex;gap:8px;">
    <button class="md-btn outlined sm" style="color:inherit;border-color:currentColor;" onclick="discardChanges()">Discard</button>
    <button class="md-btn filled sm" onclick="saveBalance()">Save &amp; Apply Live</button>
  </div>
</div>

<div id="snackbar"></div>

<!-- M3 Load Preset Confirmation Dialog -->
<div class="dialog-scrim" id="preset-confirm-modal" onclick="if(event.target===this) closeModal('preset-confirm-modal')">
  <div class="m3-dialog">
    <h3 id="pc-title">Load Preset?</h3>
    <div class="setting-desc" id="pc-body" style="margin:10px 0 20px;font-size:13px;line-height:1.5;"></div>
    <div style="display:flex;justify-content:flex-end;gap:8px;">
      <button class="md-btn outlined" onclick="closeModal('preset-confirm-modal')">Cancel</button>
      <button class="md-btn filled" id="pc-confirm-btn" onclick="executeConfirmedPreset()">Load Preset</button>
    </div>
  </div>
</div>

<!-- M3 Create / Edit Preset Dialog -->
<div class="dialog-scrim" id="preset-editor-modal" style="z-index:80;" onclick="if(event.target===this) closeModal('preset-editor-modal')">
  <div class="m3-dialog">
    <h3 id="pe-title">Save New Preset</h3>
    <div class="setting-desc" id="pe-subtitle">Saved to <code>data/presets.json</code> and available in both Tune and Server Spin-Up.</div>
    <input type="hidden" id="pe-id" />
    <div class="dlg-grid">
      <div class="dlg-full"><label class="dlg-lbl">Preset Name<input type="text" id="pe-name" placeholder="e.g. Turbo Dogfight" /></label></div>
      <div><label class="dlg-lbl">Room Tag<input type="text" id="pe-tag" placeholder="[Turbo]" /></label></div>
      <div><label class="dlg-lbl">Default Room Template
        <select id="pe-template">
          <option value="single_room">Single Room (Team Match)</option>
          <option value="full_lobby">Full Lobby (All 5 Modes)</option>
          <option value="full_lobby_bench">Full Lobby + Benchmark</option>
          <option value="capture_the_orb">Capture the Orb (3 Maps)</option>
          <option value="aerie_invasion">Aerie Invasion (3 Maps)</option>
          <option value="dogfight">Dogfight (3 Maps)</option>
          <option value="team_match">Team Match (3 Maps)</option>
          <option value="benchmark">Benchmark &amp; 1v1 Test Lab</option>
        </select>
      </label></div>
      <div class="dlg-full"><label class="dlg-lbl">Description (optional — blank auto-summarizes)<input type="text" id="pe-desc" placeholder="e.g. Fast ships, high HP, 13 bots" /></label></div>
      <div class="dlg-full">
        <span class="dlg-lbl">Tag Badge Color</span>
        <div class="color-swatch-row" id="pe-color-row"></div>
      </div>
      <div class="dlg-full" style="display:flex;align-items:center;justify-content:space-between;gap:12px;padding-top:4px;">
        <div>
          <div style="font-size:13px;font-weight:600;" id="pe-capture-lbl">Save current 36 Tune sliders into this preset</div>
          <div class="setting-desc" id="pe-capture-desc">Captures your current Tune values for this preset.</div>
        </div>
        <label class="m3-switch"><input type="checkbox" id="pe-capture" checked /><span class="m3-track"></span></label>
      </div>
    </div>
    <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;">
      <button class="md-btn danger sm" id="pe-delete-btn" style="display:none;" onclick="deleteEditedPreset()">Delete Preset</button>
      <div style="display:flex;gap:8px;margin-left:auto;">
        <button class="md-btn outlined" onclick="closeModal('preset-editor-modal')">Cancel</button>
        <button class="md-btn filled" onclick="submitPresetEditor()">Save Preset</button>
      </div>
    </div>
  </div>
</div>

<!-- M3 Auth Dialog -->
<div class="dialog-scrim" id="auth-modal">
  <div class="m3-dialog">
    <h3>Admin Token Required</h3>
    <div class="setting-desc">This server is protected by <code>PF_ADMIN_TOKEN</code>. Enter your token to continue.</div>
    <input type="password" id="token-input" placeholder="Enter admin token" />
    <div style="display:flex;justify-content:flex-end;gap:8px;margin-top:14px;">
      <button class="md-btn filled" onclick="submitToken()">Unlock</button>
    </div>
  </div>
</div>

<!-- M3 Create Custom Server Dialog -->
<div class="dialog-scrim" id="create-server-modal" onclick="if(event.target===this) closeModal('create-server-modal')">
  <div class="m3-dialog">
    <h3>Spin Up Custom Server</h3>
    <div class="setting-desc">Starts a live TCP match server immediately and advertises it in the in-game room browser.</div>
    <div class="dlg-grid">
      <div class="dlg-full"><label class="dlg-lbl">Server Name<input type="text" id="cs-label" placeholder="e.g. Custom Fleet" /></label></div>
      <div><label class="dlg-lbl">Room Tag<input type="text" id="cs-tag" value="[Custom]" /></label></div>
      <div><label class="dlg-lbl">TCP Port (blank = auto)<input type="number" id="cs-port" placeholder="Auto (8487+)" min="1024" max="65535" /></label></div>
      <div><label class="dlg-lbl">Room Template
        <select id="cs-template">
          <option value="single_room">Single Room (Team Match)</option>
          <option value="full_lobby">Full Lobby (All 5 Modes)</option>
          <option value="full_lobby_bench">Full Lobby + Benchmark</option>
          <option value="capture_the_orb">Capture the Orb Only (3 Maps)</option>
          <option value="aerie_invasion">Aerie Invasion Only (3 Maps)</option>
          <option value="dogfight">Dogfight Only (3 Maps)</option>
          <option value="team_match">Team Match Only (3 Maps)</option>
          <option value="benchmark">Benchmark &amp; 1v1 Test Lab</option>
        </select>
      </label></div>
      <div>
        <div style="display:flex;justify-content:space-between;align-items:center;">
          <span class="dlg-lbl">Balance Preset</span>
          <button type="button" style="border:none;background:none;color:var(--md-primary);font-size:11px;font-weight:700;cursor:pointer;padding:0;" onclick="openPresetEditor(null)">+ New Preset</button>
        </div>
        <select id="cs-preset" onchange="onCreatePresetChange()">
          <option value="custom_balance">Custom Balance</option>
          <option value="classic_2012">2012 Classic</option>
        </select>
      </div>
      <div><label class="dlg-lbl">Max Players / Room<input type="number" id="cs-cap" value="16" min="4" max="19" /></label></div>
      <div><label class="dlg-lbl">AI Bots / Room<input type="number" id="cs-bots" value="13" min="0" max="17" /></label></div>
      <div class="dlg-full">
        <span class="dlg-lbl">Tag Badge Color</span>
        <div class="color-swatch-row" id="cs-color-row"></div>
      </div>
      <div class="dlg-full" style="display:flex;align-items:center;justify-content:space-between;padding-top:4px;">
        <div><div style="font-size:13px;font-weight:600;">Also save as a reusable preset</div><div class="setting-desc">Adds this server's settings to your Saved Presets list</div></div>
        <label class="m3-switch"><input type="checkbox" id="cs-save-preset" /><span class="m3-track"></span></label>
      </div>
      <div class="dlg-full" style="display:flex;align-items:center;justify-content:space-between;padding-top:4px;">
        <div><div style="font-size:13px;font-weight:600;">Set as Quick Select Target</div><div class="setting-desc">0ms RI priority so Quick Play lands on this server</div></div>
        <label class="m3-switch"><input type="checkbox" id="cs-qs" /><span class="m3-track"></span></label>
      </div>
    </div>
    <div style="display:flex;justify-content:flex-end;gap:8px;">
      <button class="md-btn outlined" onclick="closeModal('create-server-modal')">Cancel</button>
      <button class="md-btn filled" onclick="submitCreateServer()">Launch Server</button>
    </div>
  </div>
</div>

<!-- M3 Add / Edit Room Dialog -->
<div class="dialog-scrim" id="add-room-modal" onclick="if(event.target===this) closeModal('add-room-modal')">
  <div class="m3-dialog">
    <h3 id="ar-title">Add Room to <span id="ar-srv-name">Server</span></h3>
    <div class="setting-desc" id="ar-desc">Immediately adds a persistent room to this server's room browser list.</div>
    <input type="hidden" id="ar-server-id" />
    <input type="hidden" id="ar-room-id" />
    <div class="dlg-grid">
      <div class="dlg-full"><label class="dlg-lbl">Room Name<input type="text" id="ar-name" value="Vanguard Sector" /></label></div>
      <div><label class="dlg-lbl">Game Mode
        <select id="ar-gametype" onchange="onRoomModeChange()">
          <option value="2">Team Match</option>
          <option value="3">Capture the Orb</option>
          <option value="1">Aerie Invasion</option>
          <option value="4">Dogfight</option>
          <option value="6">Beginner Match</option>
          <option value="100">Benchmark Arena</option>
        </select>
      </label></div>
      <div><label class="dlg-lbl">Map
        <select id="ar-map">
          <option value="1">Map 1</option>
          <option value="2">Map 2</option>
          <option value="3">Map 3</option>
          <option value="4">Map 4</option>
          <option value="5">Map 5</option>
        </select>
      </label></div>
      <div><label class="dlg-lbl">Max Players<input type="number" id="ar-cap" value="16" min="2" max="19" /></label></div>
      <div style="display:flex;align-items:center;justify-content:space-between;padding-top:18px;" id="ar-bots-wrap">
        <span class="dlg-lbl">AI Bots</span>
        <label class="m3-switch"><input type="checkbox" id="ar-bots" checked /><span class="m3-track"></span></label>
      </div>
    </div>
    <div style="display:flex;justify-content:flex-end;gap:8px;">
      <button class="md-btn outlined" onclick="closeModal('add-room-modal')">Cancel</button>
      <button class="md-btn filled" id="ar-submit-btn" onclick="submitAddRoom()">Add Room</button>
    </div>
  </div>
</div>

<script>
const SETTINGS_SCHEMA = [
  // Matchmaking & Room Limits
  { key: "room_player_limit", group: "rooms", type: "range", min: 4, max: 19, step: 1, tag: "live",
    label: "Max Players per Standard Room", desc: "Player cap for Team Match, Capture the Orb, Aerie Invasion & Dogfight rooms (4–19)." },
  { key: "beginner_player_limit", group: "rooms", type: "range", min: 4, max: 19, step: 1, tag: "live",
    label: "Max Players in Beginner Room", desc: "Player cap for Training Sector (Beginner Match) rooms (4–19)." },
  { key: "beginner_rank_limit", group: "rooms", type: "range", min: 0, max: 999, step: 1, tag: "relog",
    label: "Beginner Match Max Rank", desc: "Max pilot rank allowed in Beginner Match (999 = open to all ranks)." },
  { key: "ri_delay_ms", group: "rooms", type: "range", min: 0, max: 200, step: 5, tag: "live",
    label: "Room-List Sort Offset (RI ms)", desc: "0ms = Quick Select & top of list; higher ms sorts below without adding gameplay lag." },

  // AI Fleet & Behavior
  { key: "bot_count", group: "ai", type: "range", min: 0, max: 17, step: 1, tag: "live",
    label: "AI Fleet Size per Room", desc: "Target AI pilots spawned when a human enters (auto-capped by room player limit)." },
  { key: "bot_skill", group: "ai", type: "range", min: 0.1, max: 1.0, step: 0.02, tag: "live",
    label: "AI Pilot Skill", desc: "Burst accuracy, target lead, evasive jinks, and firing cadence (0.1 Casual → 1.0 Ace)." },
  { key: "bot_damage_mult", group: "ai", type: "range", min: 0.05, max: 3.0, step: 0.05, tag: "live",
    label: "AI Damage Multiplier", desc: "Scales damage dealt by AI bots independently of human weapons." },
  { key: "bot_hp_mult", group: "ai", type: "range", min: 0.2, max: 5.0, step: 0.05, tag: "live",
    label: "AI Ship HP Multiplier", desc: "Scales AI ship hull/shield durability independently of humans." },
  { key: "bot_pickup_drop_chance", group: "ai", type: "range", min: 0.0, max: 1.0, step: 0.05, tag: "live",
    label: "Pickup Drop Chance", desc: "Probability that a destroyed AI ship drops an energy/shield bonus pack." },
  { key: "bot_objectives", group: "ai", type: "bool", tag: "live",
    label: "Objective-Playing AI", desc: "Bots capture/return orbs, escort carriers, bombard motherships, dock & grab pickups." },

  // Ships & Survivability
  { key: "player_hp_mult", group: "ships", type: "range", min: 0.5, max: 30.0, step: 0.5, tag: "relog",
    label: "Human Player HP Multiplier", desc: "1.0x for balanced production matches; 20x for testing/godmode." },
  { key: "ship_hp_mult", group: "ships", type: "range", min: 0.4, max: 4.0, step: 0.05, tag: "live",
    label: "Global Ship HP Multiplier", desc: "Base HP multiplier applied across all ship hulls." },
  { key: "ship_energy_mult", group: "ships", type: "range", min: 0.4, max: 4.0, step: 0.05, tag: "relog",
    label: "Ship Energy Capacity", desc: "Scales weapon & thruster energy pool size." },
  { key: "ship_speed_mult", group: "ships", type: "range", min: 0.5, max: 2.5, step: 0.05, tag: "live",
    label: "Ship Flight Speed", desc: "Top flight velocity multiplier (1.0x = 2012 archival, 1.25x = modern)." },
  { key: "ship_rot_mult", group: "ships", type: "range", min: 0.5, max: 2.5, step: 0.05, tag: "live",
    label: "Ship Turn Rate", desc: "Steering rotation agility multiplier." },

  // Weapons & Overheat
  { key: "weapon_damage_mult", group: "weapons", type: "range", min: 0.25, max: 4.0, step: 0.05, tag: "live",
    label: "Global Weapon Damage", desc: "Scales primary cannon & missile base damage." },
  { key: "weapon_speed_mult", group: "weapons", type: "range", min: 0.6, max: 2.0, step: 0.05, tag: "live",
    label: "Projectile Speed", desc: "Laser, cannon, and missile flight speed multiplier." },
  { key: "weapon_firerate_mult", group: "weapons", type: "range", min: 0.4, max: 2.0, step: 0.02, tag: "live",
    label: "Fire Delay Multiplier", desc: "Lower = faster firing cadence (0.92x = 8% faster than 2012)." },
  { key: "weapon_energy_mult", group: "weapons", type: "range", min: 0.2, max: 2.0, step: 0.05, tag: "relog",
    label: "Weapon Energy Cost", desc: "Lower = less energy drained per shot." },
  { key: "weapon1_cooldown_ms", group: "weapons", type: "range", min: 0, max: 12000, step: 250, tag: "relog",
    label: "Primary Heat Capacity (ms)", desc: "Heat bar duration before primary cannon overheats (0 = disabled, 2012 default; loaded at login from Quick Select server)." },
  { key: "weapon1_overheat_ms", group: "weapons", type: "range", min: 0, max: 6000, step: 100, tag: "relog",
    label: "Primary Overheat Lockout (ms)", desc: "Cooldown lockout duration when primary gun overheats (0 = disabled; loaded at login from Quick Select server)." },
  { key: "shockwave_push", group: "weapons", type: "range", min: 0, max: 30, step: 1, tag: "relog",
    label: "Shockwave Knockback Force", desc: "Push impulse applied by explosive shockwaves." },
  { key: "cluster_count", group: "weapons", type: "range", min: 1, max: 10, step: 1, tag: "relog",
    label: "Cluster Sub-Projectiles", desc: "Number of mini-projectiles spawned by cluster weapons." },

  // Match Rules, Arena & Rewards
  { key: "mothership_mega_weapon_damage", group: "rules", type: "range", min: 1000, max: 15000, step: 10, tag: "relog",
    label: "Mega-Cannon Damage (Capture the Orb)", desc: "Damage per orb capture against 15,000 HP enemy mothership (5010 = 3 orbs)." },
  { key: "capture_the_orb_kp_prize", group: "rules", type: "range", min: 1, max: 100, step: 1, tag: "relog",
    label: "Orb Capture KP Prize", desc: "Kill Points awarded for each orb capture." },
  { key: "match_won_kp_mult", group: "rules", type: "range", min: 0.5, max: 10.0, step: 0.5, tag: "relog",
    label: "Match Win KP Multiplier", desc: "Scales victory & loss KP rewards across all game modes." },
  { key: "respawn_sec", group: "rules", type: "range", min: 1, max: 15, step: 1, tag: "live",
    label: "Respawn Timer (seconds)", desc: "Delay before destroyed ships respawn at their mothership (bots live, humans on login)." },
  { key: "asteroid_count", group: "rules", type: "range", min: 0, max: 16, step: 1, tag: "relog",
    label: "Arena Asteroids Count", desc: "Number of drifting asteroids spawned on maps (0 = clear space)." },
  { key: "class_selection_rank", group: "rules", type: "range", min: 0, max: 20, step: 1, tag: "relog",
    label: "Class Selection Min Rank", desc: "Minimum rank required to pick Enforcer/Ghost/Mechanic/Hyperjumper." },
  { key: "ghost_missile_lock", group: "rules", type: "bool", tag: "relog",
    label: "Allow Missile Lock on Cloaked Ghosts", desc: "If enabled, homing missiles can lock onto stealthed Ghost ships." },

  // Progression, Shop & Accounts
  { key: "unlock_all_kp", group: "qol", type: "bool", tag: "relog",
    label: "Unlock All KP Ships & Weapons", desc: "Removes Kill Point gates so all gear is usable right away." },
  { key: "free_shop", group: "qol", type: "bool", tag: "relog",
    label: "Free Expansion Shop", desc: "All expansion packs & class resets in the Shop are FREE." },
  { key: "unlock_expansions", group: "qol", type: "bool", tag: "live",
    label: "Auto-Unlock All Expansions", desc: "Pre-activates every expansion pack for all accounts without visiting Shop." },
  { key: "skip_tutorial", group: "qol", type: "bool", tag: "live",
    label: "Skip New-Pilot Tutorial", desc: "Marks tutorial complete so new accounts enter matches immediately." },
  { key: "auto_register", group: "qol", type: "bool", tag: "live",
    label: "Auto-Register on Login", desc: "Automatically creates an account if someone logs in with a new username." },
  { key: "starting_kp", group: "qol", type: "range", min: 0, max: 25000, step: 100, tag: "live",
    label: "New Account Starting KP", desc: "Initial Kill Points granted to newly registered pilots." },
];

let serverBalances = {};
let presetDefaults = {};
let presetsList = [];
let lastPresetsSig = "";
let serverListCache = [];
let activeProfile = "";
let roomFilter = "all";
let serverBalance = null;
let draftBalance = null;
let autoRefresh = true;
let expandedRooms = new Set();
let adminToken = localStorage.getItem("pf_admin_token") || "";

const BADGE_COLORS = [
  { id: "teal", hex: "#2dd4bf", label: "Teal" },
  { id: "amber", hex: "#fbbf24", label: "Amber" },
  { id: "sky", hex: "#38bdf8", label: "Sky" },
  { id: "purple", hex: "#c084fc", label: "Purple" },
  { id: "emerald", hex: "#34d399", label: "Emerald" },
  { id: "rose", hex: "#fb7185", label: "Rose" },
  { id: "indigo", hex: "#818cf8", label: "Indigo" },
];
let editorSelectedColor = "teal";
let createSelectedColor = "teal";

// Restore Material You Light / Dark Theme (Fleet Command Orange)
(function initTheme() {
  const savedTheme = localStorage.getItem("pf_m3_theme") || "dark";
  document.documentElement.dataset.theme = savedTheme;
})();

function toggleTheme() {
  const cur = document.documentElement.dataset.theme === "light" ? "dark" : "light";
  document.documentElement.dataset.theme = cur;
  localStorage.setItem("pf_m3_theme", cur);
}

function authHeaders() {
  const h = { "Content-Type": "application/json" };
  if (adminToken) h["Authorization"] = "Bearer " + adminToken;
  return h;
}

async function apiFetch(url, opts = {}) {
  opts.headers = Object.assign(authHeaders(), opts.headers || {});
  const res = await fetch(url, opts);
  if (res.status === 401) {
    document.getElementById("auth-modal").classList.add("open");
    throw new Error("Unauthorized");
  }
  if (!res.ok) {
    const t = await res.text();
    throw new Error(t || ("HTTP " + res.status));
  }
  return res.json();
}

function submitToken() {
  adminToken = document.getElementById("token-input").value.trim();
  localStorage.setItem("pf_admin_token", adminToken);
  document.getElementById("auth-modal").classList.remove("open");
  refreshOverview();
}

function snack(msg) {
  const el = document.getElementById("snackbar");
  el.textContent = msg;
  el.classList.add("show");
  clearTimeout(window._snackT);
  window._snackT = setTimeout(() => el.classList.remove("show"), 2600);
}

function switchTab(id) {
  document.querySelectorAll(".nav-item").forEach(b => b.classList.toggle("active", b.dataset.tab === id));
  document.querySelectorAll(".panel").forEach(p => p.classList.toggle("active", p.id === "tab-" + id));
}

function toggleAuto() {
  autoRefresh = !autoRefresh;
  document.getElementById("btn-auto").textContent = "Auto: " + (autoRefresh ? "ON" : "OFF");
}

function fmtUptime(sec) {
  sec = Math.max(0, Math.floor(sec));
  const d = Math.floor(sec / 86400);
  const h = Math.floor((sec % 86400) / 3600);
  const m = Math.floor((sec % 3600) / 60);
  const s = sec % 60;
  if (d > 0) return `${d}d ${h}h`;
  if (h > 0) return `${h}h ${m}m`;
  if (m > 0) return `${m}m ${s}s`;
  return `${s}s`;
}

function skillTier(v) {
  if (v <= 0.32) return "Casual";
  if (v <= 0.54) return "Standard";
  if (v <= 0.74) return "Veteran";
  return "Ace";
}

function esc(s) {
  return String(s ?? "").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
}

function paintSliderTrack(rng) {
  if (!rng) return;
  const min = Number(rng.min), max = Number(rng.max), val = Number(rng.value);
  const pct = max > min ? ((val - min) / (max - min)) * 100 : 0;
  rng.style.background = `linear-gradient(to right, var(--md-primary) 0%, var(--md-primary) ${pct}%, var(--md-surface-container-highest) ${pct}%, var(--md-surface-container-highest) 100%)`;
}

function buildBalanceForm() {
  for (const g of ["rooms", "ai", "ships", "weapons", "rules", "qol"]) {
    document.getElementById("group-" + g).innerHTML = "";
  }
  for (const item of SETTINGS_SCHEMA) {
    const container = document.getElementById("group-" + item.group);
    const row = document.createElement("div");
    row.className = "setting-row";
    row.dataset.search = (item.label + " " + item.desc + " " + item.key).toLowerCase();
    const badge = item.tag === "live"
      ? `<span class="live-badge">LIVE</span>`
      : `<span class="relog-badge">NEXT LOGIN</span>`;

    if (item.type === "bool") {
      row.innerHTML = `
        <div class="setting-head">
          <div>
            <div class="setting-title">${esc(item.label)} ${badge}</div>
            <div class="setting-desc">${esc(item.desc)}</div>
          </div>
          <label class="m3-switch">
            <input type="checkbox" id="ctl-${item.key}" onchange="onFieldChange('${item.key}', this.checked)" />
            <span class="m3-track"></span>
          </label>
        </div>`;
    } else {
      row.innerHTML = `
        <div>
          <div class="setting-title">${esc(item.label)} ${badge} <span id="hint-${item.key}" style="color:var(--md-primary);font-size:12px;"></span></div>
          <div class="setting-desc">${esc(item.desc)}</div>
        </div>
        <div class="slider-row">
          <input type="range" class="m3-slider" id="rng-${item.key}" min="${item.min}" max="${item.max}" step="${item.step}"
                 oninput="syncPair('${item.key}', this.value, true)" />
          <input type="number" class="m3-num" id="num-${item.key}" min="${item.min}" max="${item.max}" step="${item.step}"
                 oninput="syncPair('${item.key}', this.value, false)" />
        </div>`;
    }
    container.appendChild(row);
  }
}

function filterSettings() {
  const q = document.getElementById("setting-filter").value.trim().toLowerCase();
  document.querySelectorAll(".setting-row").forEach(row => {
    row.classList.toggle("hidden", q !== "" && !row.dataset.search.includes(q));
  });
}

function syncPair(key, val, fromRange) {
  const n = Number(val);
  if (!Number.isFinite(n)) return;
  const rng = document.getElementById("rng-" + key);
  const num = document.getElementById("num-" + key);
  if (fromRange) num.value = val;
  else rng.value = val;
  paintSliderTrack(rng);
  onFieldChange(key, n);
}

function onFieldChange(key, val) {
  if (!draftBalance) return;
  draftBalance[key] = val;
  updateDynamicHints();
  updateDirtyBar();
}

function updateDynamicHints() {
  if (!draftBalance) return;
  const sh = document.getElementById("hint-bot_skill");
  if (sh) sh.textContent = skillTier(Number(draftBalance.bot_skill));
  const mh = document.getElementById("hint-mothership_mega_weapon_damage");
  if (mh) {
    const orbs = Math.ceil(15000 / Math.max(1, Number(draftBalance.mothership_mega_weapon_damage)));
    mh.textContent = `≈ ${orbs} orb${orbs === 1 ? "" : "s"} to win`;
  }
  const ch = document.getElementById("hint-bot_pickup_drop_chance");
  if (ch) ch.textContent = `${Math.round(Number(draftBalance.bot_pickup_drop_chance) * 100)}%`;
}

function hydrateBalanceForm(cfg) {
  for (const item of SETTINGS_SCHEMA) {
    const v = cfg[item.key];
    if (item.type === "bool") {
      const el = document.getElementById("ctl-" + item.key);
      if (el) el.checked = Boolean(v);
    } else {
      const r = document.getElementById("rng-" + item.key);
      const n = document.getElementById("num-" + item.key);
      if (r) { r.value = v; paintSliderTrack(r); }
      if (n) n.value = v;
    }
  }
  updateDynamicHints();
  updateDirtyBar();
}

function dirtyKeys() {
  if (!serverBalance || !draftBalance) return [];
  return SETTINGS_SCHEMA.map(s => s.key).filter(k => String(serverBalance[k]) !== String(draftBalance[k]));
}

function updateDirtyBar() {
  const dk = dirtyKeys();
  const bar = document.getElementById("save-bar");
  bar.classList.toggle("hidden", dk.length === 0);
  if (dk.length > 0) {
    document.getElementById("dirty-count").textContent = `${dk.length} unsaved change${dk.length === 1 ? "" : "s"}`;
  }
}

function discardChanges() {
  if (!serverBalance) return;
  draftBalance = Object.assign({}, serverBalance);
  hydrateBalanceForm(draftBalance);
}

function closeModal(id) {
  document.getElementById(id).classList.remove("open");
}

function openCreateServerModal() {
  document.getElementById("cs-label").value = "";
  document.getElementById("cs-tag").value = "[Custom]";
  document.getElementById("cs-port").value = "";
  document.getElementById("cs-save-preset").checked = false;
  document.getElementById("cs-qs").checked = false;
  syncCreatePresetSelect(true);
  onCreatePresetChange();
  document.getElementById("create-server-modal").classList.add("open");
}

function renderCreateColorSwatches() {
  const row = document.getElementById("cs-color-row");
  if (!row) return;
  row.innerHTML = BADGE_COLORS.map(c =>
    `<button type="button" class="color-swatch ${createSelectedColor === c.id ? "active" : ""}" ` +
    `style="background:${c.hex};" title="${c.label}" aria-label="${c.label}" onclick="selectCreateColor('${c.id}')"></button>`
  ).join("");
}

function selectCreateColor(c) {
  createSelectedColor = colorKey(c);
  renderCreateColorSwatches();
}

function syncCreatePresetSelect(force, selectValue) {
  const sel = document.getElementById("cs-preset");
  if (!sel) return;
  if (!force && document.activeElement === sel) return;
  const prev = selectValue !== undefined ? selectValue : sel.value;

  const presetOpts = presetsList.map(p => `<option value="${esc(p.id)}">${esc(p.name)}</option>`).join("");
  const extraServers = serverListCache.filter(s => !presetsList.some(p => p.id === s.server_id));
  let html = "";
  if (presetOpts) {
    html += `<optgroup label="Saved Presets">${presetOpts}</optgroup>`;
  }
  if (extraServers.length) {
    html += `<optgroup label="Clone Existing Server">` +
      extraServers.map(s => `<option value="server:${esc(s.server_id)}">${esc(s.label)} (:${s.port})</option>`).join("") +
      `</optgroup>`;
  }
  if (!html) html = `<option value="custom_balance">Custom Balance</option>`;
  sel.innerHTML = html;

  const hasPrev = Array.from(sel.options).some(o => o.value === prev);
  if (hasPrev) sel.value = prev;
}

function onCreatePresetChange() {
  const sel = document.getElementById("cs-preset");
  if (!sel) return;
  const v = sel.value || "";
  if (v.startsWith("server:")) {
    const sid = v.slice(7);
    const s = serverListCache.find(x => x.server_id === sid);
    if (s && s.balance) {
      document.getElementById("cs-cap").value = s.balance.room_player_limit ?? 16;
      document.getElementById("cs-bots").value = s.balance.bot_count ?? 13;
      createSelectedColor = colorKey(s.badge_color);
      renderCreateColorSwatches();
    }
    return;
  }
  const p = presetsList.find(x => x.id === v);
  if (p && p.balance) {
    document.getElementById("cs-cap").value = p.balance.room_player_limit ?? 16;
    document.getElementById("cs-bots").value = p.balance.bot_count ?? 13;
    createSelectedColor = colorKey(p.badge_color);
    renderCreateColorSwatches();
  }
}

function renderColorSwatches() {
  const row = document.getElementById("pe-color-row");
  if (!row) return;
  row.innerHTML = BADGE_COLORS.map(c =>
    `<button type="button" class="color-swatch ${editorSelectedColor === c.id ? "active" : ""}" ` +
    `style="background:${c.hex};" title="${c.label}" aria-label="${c.label}" onclick="selectEditorColor('${c.id}')"></button>`
  ).join("");
}

function selectEditorColor(c) {
  editorSelectedColor = colorKey(c);
  renderColorSwatches();
}

function openPresetEditor(presetId) {
  const existing = presetId ? presetsList.find(p => p.id === presetId) : null;
  document.getElementById("pe-id").value = existing ? existing.id : "";
  document.getElementById("pe-title").textContent = existing ? `Edit Preset: ${existing.name}` : "Save New Preset";
  document.getElementById("pe-name").value = existing ? existing.name : "";
  document.getElementById("pe-tag").value = existing ? existing.tag : "";
  document.getElementById("pe-template").value = existing ? (existing.template || "single_room") : "single_room";
  document.getElementById("pe-desc").value = existing ? (existing.description || "") : "";
  editorSelectedColor = existing ? colorKey(existing.badge_color) : "sky";
  renderColorSwatches();

  const cur = draftBalance || serverBalance;
  const srv = serverListCache.find(s => s.server_id === activeProfile);
  const srvName = srv ? `${srv.label} (:${srv.port})` : "the current Tune sliders";
  const capEl = document.getElementById("pe-capture");
  const capLbl = document.getElementById("pe-capture-lbl");
  const capDesc = document.getElementById("pe-capture-desc");
  if (existing) {
    let diffCount = 0;
    if (cur && existing.balance) {
      diffCount = SETTINGS_SCHEMA.filter(s => String(cur[s.key]) !== String(existing.balance[s.key])).length;
    }
    capEl.checked = diffCount > 0;
    capLbl.textContent = "Update preset's 36 balance values from Tune sliders";
    capDesc.textContent = diffCount > 0
      ? `${diffCount} setting${diffCount === 1 ? "" : "s"} on ${srvName} differ from this preset.`
      : `Turn off to edit name/tag/color only (sliders currently match this preset).`;
  } else {
    capEl.checked = true;
    capLbl.textContent = "Capture current 36 Tune sliders";
    capDesc.textContent = `Saves all 36 balance values from ${srvName} into the new preset.`;
  }

  const delBtn = document.getElementById("pe-delete-btn");
  delBtn.style.display = (existing && presetsList.length > 1) ? "" : "none";
  document.getElementById("preset-editor-modal").classList.add("open");
}

async function submitPresetEditor() {
  const id = document.getElementById("pe-id").value.trim();
  const name = document.getElementById("pe-name").value.trim();
  if (!name) { snack("Please enter a preset name"); return; }
  const payload = {
    id: id || undefined,
    name,
    tag: document.getElementById("pe-tag").value.trim() || `[${name}]`,
    template: document.getElementById("pe-template").value,
    description: document.getElementById("pe-desc").value.trim(),
    badge_color: editorSelectedColor,
  };
  const capture = document.getElementById("pe-capture").checked;
  if (capture && (draftBalance || serverBalance)) {
    payload.balance = Object.assign({}, draftBalance || serverBalance);
  }
  try {
    const res = await apiFetch("/api/admin/presets/save", { method: "POST", body: JSON.stringify(payload) });
    closeModal("preset-editor-modal");
    if (res && Array.isArray(res.presets_list)) {
      applyPresetsUI(res.presets_list, res.preset ? res.preset.id : undefined);
    }
    snack(id ? `Updated preset '${name}'` : `Saved new preset '${name}'`);
    refreshOverview();
  } catch (e) { snack("Save preset failed: " + e.message); }
}

async function deleteEditedPreset() {
  const id = document.getElementById("pe-id").value.trim();
  const existing = presetsList.find(p => p.id === id);
  if (!existing) return;
  if (!confirm(`Delete preset '${existing.name}'? Existing servers keep their settings.`)) return;
  try {
    const res = await apiFetch("/api/admin/presets/delete", { method: "POST", body: JSON.stringify({ preset_id: id }) });
    closeModal("preset-editor-modal");
    if (res && Array.isArray(res.presets_list)) {
      applyPresetsUI(res.presets_list);
    }
    snack(`Deleted preset '${existing.name}'`);
    refreshOverview();
  } catch (e) { snack("Delete preset failed: " + e.message); }
}

function applyPresetsUI(nextPresets, autoSelectPresetId) {
  presetsList = nextPresets || [];
  lastPresetsSig = JSON.stringify(presetsList);
  const bpg = document.getElementById("blueprints-grid");
  if (bpg) {
    bpg.innerHTML = presetsList.map(bp => {
      const ck = colorKey(bp.badge_color);
      const b = bp.balance || {};
      const summary = `${b.ship_hp_mult ?? 1}x HP · ${b.ship_speed_mult ?? 1}x spd · ${b.bot_count ?? 8} bots`;
      return `<div class="bp-card accent-${ck}">
        <div class="bp-info">
          <div style="display:flex;align-items:center;gap:6px;">
            <span class="bal-tag tag-${ck}"><span class="t-dot"></span>${esc(bp.name)}</span>
          </div>
          <div class="bp-desc" title="${esc(bp.description || summary)}">${esc(summary)}</div>
        </div>
        <div class="bp-acts">
          <button class="md-btn ghost icon-sm" title="Edit '${esc(bp.name)}'" aria-label="Edit ${esc(bp.name)}" onclick="openPresetEditor('${esc(bp.id)}')">
            <svg viewBox="0 0 24 24"><path d="M3 17.25V21h3.75L17.81 9.94l-3.75-3.75L3 17.25zM20.71 7.04a.996.996 0 0 0 0-1.41l-2.34-2.34a.996.996 0 0 0-1.41 0l-1.83 1.83 3.75 3.75 1.83-1.83z"/></svg>
          </button>
          <button class="md-btn tonal sm" title="Launch a server using '${esc(bp.name)}'" onclick="launchBlueprint('${esc(bp.id)}', '${esc(bp.name)}')">+ Spin Up</button>
        </div>
      </div>`;
    }).join("");
  }
  renderPresetBar();
  const createOpen = document.getElementById("create-server-modal").classList.contains("open");
  syncCreatePresetSelect(Boolean(autoSelectPresetId), createOpen ? autoSelectPresetId : undefined);
  if (createOpen && autoSelectPresetId) onCreatePresetChange();
}

function renderPresetBar() {
  const bar = document.getElementById("preset-bar");
  if (!bar) return;
  const pills = presetsList.map(p => {
    const ck = colorKey(p.badge_color);
    return `<div class="preset-pill">
      <button class="preset-pill-main" title="Load '${esc(p.name)}' preset values" onclick="confirmLoadPreset('${esc(p.id)}')">
        <span class="bal-tag tag-${ck}" style="padding:1px 7px;border:none;"><span class="t-dot"></span>${esc(p.name)}</span>
      </button>
      <button class="preset-pill-edit" title="Edit '${esc(p.name)}' preset" aria-label="Edit ${esc(p.name)}" onclick="openPresetEditor('${esc(p.id)}')">✎</button>
    </div>`;
  }).join("");
  bar.innerHTML = pills +
    `<button class="md-btn filled sm" title="Save current sliders as a new reusable preset" onclick="openPresetEditor(null)">+ Save as Preset</button>`;
}

function onRoomModeChange() {
  const isBench = Number(document.getElementById("ar-gametype").value) === 100;
  const wrap = document.getElementById("ar-bots-wrap");
  const cb = document.getElementById("ar-bots");
  if (isBench) cb.checked = false;
  cb.disabled = isBench;
  if (wrap) wrap.style.opacity = isBench ? "0.45" : "1";
}

function openAddRoomModal(serverId, label, defaultCap) {
  document.getElementById("ar-server-id").value = serverId;
  document.getElementById("ar-room-id").value = "";
  document.getElementById("ar-title").innerHTML = `Add Room to <span id="ar-srv-name">${esc(label)}</span>`;
  document.getElementById("ar-desc").textContent = "Immediately adds a persistent room to this server's room browser list.";
  document.getElementById("ar-submit-btn").textContent = "Add Room";
  document.getElementById("ar-name").value = "Vanguard Sector";
  document.getElementById("ar-gametype").value = "2";
  document.getElementById("ar-map").value = "1";
  document.getElementById("ar-cap").value = defaultCap || 16;
  document.getElementById("ar-bots").checked = true;
  onRoomModeChange();
  document.getElementById("add-room-modal").classList.add("open");
}

function openEditRoomModal(serverId, roomId) {
  const rooms = (window._lastOverview && window._lastOverview.rooms) || [];
  const r = rooms.find(x => x.server_id === serverId && x.room_id === roomId);
  if (!r) return;
  const srvLabel = r.server_label || serverId;
  document.getElementById("ar-server-id").value = serverId;
  document.getElementById("ar-room-id").value = String(roomId);
  document.getElementById("ar-title").innerHTML = `Edit Room #${roomId} <span style="font-size:14px;font-weight:500;color:var(--md-on-surface-variant);">(${esc(srvLabel)})</span>`;
  document.getElementById("ar-desc").textContent = "Updates this room live in the in-game room browser and saves to data/servers.json.";
  document.getElementById("ar-submit-btn").textContent = "Save Room";
  document.getElementById("ar-name").value = stripRoomTag(r.name);
  document.getElementById("ar-gametype").value = String(r.gametype || 2);
  document.getElementById("ar-map").value = String(r.map_id || 1);
  document.getElementById("ar-cap").value = r.player_limit || 16;
  document.getElementById("ar-bots").checked = Boolean(r.allow_bots);
  onRoomModeChange();
  document.getElementById("add-room-modal").classList.add("open");
}

async function launchBlueprint(bpId, name) {
  try {
    const res = await apiFetch("/api/admin/servers/create", {
      method: "POST",
      body: JSON.stringify({ blueprint: bpId, auto_start: true }),
    });
    snack(`Spun up '${name}' on TCP :${res.port}`);
    refreshOverview();
  } catch (e) { snack("Launch failed: " + e.message); }
}

async function submitCreateServer() {
  const label = document.getElementById("cs-label").value.trim() || "Custom Server";
  const tagRaw = document.getElementById("cs-tag").value.trim();
  const payload = {
    label,
    tag: tagRaw || `[${label}]`,
    template: document.getElementById("cs-template").value,
    preset: document.getElementById("cs-preset").value,
    badge_color: createSelectedColor,
    room_player_limit: Number(document.getElementById("cs-cap").value || 16),
    bot_count: Number(document.getElementById("cs-bots").value || 13),
    quick_select: document.getElementById("cs-qs").checked,
    save_as_preset: document.getElementById("cs-save-preset").checked,
    auto_start: true,
  };
  const portRaw = document.getElementById("cs-port").value.trim();
  if (portRaw) payload.port = Number(portRaw);
  try {
    const res = await apiFetch("/api/admin/servers/create", { method: "POST", body: JSON.stringify(payload) });
    closeModal("create-server-modal");
    snack(`Server '${payload.label}' running on :${res.port}`);
    refreshOverview();
  } catch (e) { snack("Create failed: " + e.message); }
}

async function resetToDefaults() {
  if (!confirm("Reset all servers, rooms, and balance settings back to out-of-the-box defaults? (Registered pilot accounts are kept safe.)")) return;
  try {
    await apiFetch("/api/admin/reset_defaults", { method: "POST", body: "{}" });
    activeProfile = "";
    serverBalance = null;
    draftBalance = null;
    roomFilter = "all";
    expandedRooms.clear();
    snack("Reset to out-of-the-box defaults!");
    refreshOverview();
  } catch (e) { snack("Reset failed: " + e.message); }
}

async function serverAction(action, serverId, label) {
  if (action === "delete" && !confirm(`Delete server '${label}'? Active players will be disconnected.`)) return;
  try {
    await apiFetch(`/api/admin/servers/${action}`, { method: "POST", body: JSON.stringify({ server_id: serverId }) });
    const verbs = { start: "Started", stop: "Stopped", restart: "Restarted", delete: "Deleted", quick_select: "Set Quick Select to" };
    snack(`${verbs[action] || action} '${label}'`);
    refreshOverview();
  } catch (e) { snack(`${action} failed: ${e.message}`); }
}

async function submitAddRoom() {
  const sid = document.getElementById("ar-server-id").value;
  const ridRaw = document.getElementById("ar-room-id").value.trim();
  const isEdit = ridRaw !== "";
  const payload = {
    server_id: sid,
    name: document.getElementById("ar-name").value.trim() || "Custom Arena",
    gametype: Number(document.getElementById("ar-gametype").value),
    map_id: Number(document.getElementById("ar-map").value),
    player_limit: Number(document.getElementById("ar-cap").value || 16),
    allow_bots: document.getElementById("ar-bots").checked,
  };
  if (isEdit) payload.room_id = Number(ridRaw);
  try {
    const endpoint = isEdit ? "/api/admin/room/edit" : "/api/admin/room/add";
    const res = await apiFetch(endpoint, { method: "POST", body: JSON.stringify(payload) });
    closeModal("add-room-modal");
    snack(isEdit ? `Saved room #${payload.room_id} '${payload.name}'` : `Added room #${res.room_id} '${payload.name}'`);
    refreshOverview();
  } catch (e) { snack((isEdit ? "Save" : "Add") + " room failed: " + e.message); }
}

async function deleteRoom(rid, serverId, name) {
  if (!confirm(`Remove room '${name}' (#${rid})?`)) return;
  try {
    await apiFetch("/api/admin/room/delete", { method: "POST", body: JSON.stringify({ room_id: rid, server_id: serverId }) });
    snack(`Removed room #${rid}`);
    refreshOverview();
  } catch (e) { snack("Remove room failed: " + e.message); }
}

function renderTuneChips() {
  const wrap = document.getElementById("tune-server-chips");
  if (!wrap) return;
  wrap.innerHTML = serverListCache.map(s => {
    const ck = colorKey(s.badge_color);
    return `<button class="server-chip ${s.server_id === activeProfile ? "active" : ""}" onclick="selectProfile('${esc(s.server_id)}')">
      <span class="c-dot dot-${ck}"></span>
      <span>${esc(s.label)}</span>
      <span style="font-size:11px;opacity:0.65;font-family:var(--md-mono);">:${s.port}</span>
    </button>`;
  }).join("") +
  `<button class="server-chip" style="border-style:dashed;color:var(--md-primary);" onclick="openCreateServerModal()">+ New Server</button>`;
}

function selectProfile(serverId) {
  activeProfile = serverId;
  serverBalance = serverBalances[serverId] ? Object.assign({}, serverBalances[serverId]) : serverBalance;
  draftBalance = serverBalance ? Object.assign({}, serverBalance) : null;
  const srv = serverListCache.find(s => s.server_id === serverId);
  document.getElementById("save-target-file").textContent = srv
    ? `${srv.label} (:${srv.port}) → data/servers.json`
    : "data/servers.json";
  renderTuneChips();
  if (draftBalance) hydrateBalanceForm(draftBalance);
}

async function saveBalance() {
  try {
    const payload = Object.assign({ server_id: activeProfile }, draftBalance);
    const res = await apiFetch("/api/admin/balance", { method: "POST", body: JSON.stringify(payload) });
    serverBalances = res.balances || serverBalances;
    serverBalance = res.balance;
    draftBalance = Object.assign({}, serverBalance);
    hydrateBalanceForm(draftBalance);
    snack("Saved & applied live!");
    refreshOverview();
  } catch (e) { snack("Save failed: " + e.message); }
}

let pendingPresetName = "";

function fmtSettingVal(item, v) {
  if (item.type === "bool") return v ? "ON" : "OFF";
  return String(v);
}

function confirmLoadPreset(presetId) {
  pendingPresetName = presetId;
  const srv = serverListCache.find(s => s.server_id === activeProfile);
  const srvName = srv ? `${srv.label} (:${srv.port})` : "this server";
  const presetObj = presetsList.find(p => p.id === presetId);
  const presetTitle = presetObj ? presetObj.name : presetId;
  const cur = draftBalance || serverBalance || {};
  const targetBase = Object.assign({}, (presetObj && presetObj.balance) || presetDefaults[presetId] || {});
  if (srv) {
    if (!srv.quick_select && targetBase.ri_delay_ms === 0) targetBase.ri_delay_ms = 35;
    else if (srv.quick_select && targetBase.ri_delay_ms > 0) targetBase.ri_delay_ms = 0;
  }

  const diffs = [];
  for (const item of SETTINGS_SCHEMA) {
    if (!(item.key in targetBase)) continue;
    const oldVal = cur[item.key];
    const newVal = targetBase[item.key];
    if (String(oldVal) !== String(newVal)) {
      diffs.push(
        `<tr>` +
        `<td style="padding:6px 8px;font-weight:600;">${esc(item.label)}</td>` +
        `<td style="padding:6px 8px;font-family:var(--md-mono);color:var(--md-on-surface-variant);text-align:right;">${esc(fmtSettingVal(item, oldVal))}</td>` +
        `<td style="padding:6px 4px;opacity:0.6;text-align:center;">→</td>` +
        `<td style="padding:6px 8px;font-family:var(--md-mono);color:var(--md-primary);font-weight:700;text-align:right;">${esc(fmtSettingVal(item, newVal))}</td>` +
        `</tr>`
      );
    }
  }

  const diffHtml = diffs.length
    ? `<div style="margin-top:12px;max-height:240px;overflow-y:auto;border:1px solid var(--md-outline-variant);border-radius:14px;background:var(--md-surface-container-low);">` +
      `<table class="m3-table" style="font-size:12px;"><thead><tr><th>Setting</th><th style="text-align:right;">Now</th><th></th><th style="text-align:right;">Preset</th></tr></thead><tbody>${diffs.join("")}</tbody></table></div>`
    : `<div class="chip primary" style="margin-top:12px;height:auto;padding:8px 12px;">No changes — this server already matches the ${esc(presetTitle)} preset.</div>`;

  document.getElementById("pc-title").textContent = `Load ${presetTitle} Preset?`;
  document.getElementById("pc-body").innerHTML =
    `You are about to load the saved <b>${esc(presetTitle)}</b> preset onto <b>${esc(srvName)}</b>` +
    (diffs.length ? ` (${diffs.length} setting${diffs.length === 1 ? "" : "s"} will change):` : ".") +
    diffHtml;
  document.getElementById("preset-confirm-modal").classList.add("open");
}

async function executeConfirmedPreset() {
  closeModal("preset-confirm-modal");
  if (pendingPresetName) await applyPreset(pendingPresetName);
}

async function applyPreset(presetId) {
  try {
    const presetObj = presetsList.find(p => p.id === presetId);
    const res = await apiFetch("/api/admin/preset", { method: "POST", body: JSON.stringify({ server_id: activeProfile, preset: presetId }) });
    serverBalances = res.balances || serverBalances;
    serverBalance = res.balance;
    draftBalance = Object.assign({}, serverBalance);
    hydrateBalanceForm(draftBalance);
    snack(`Loaded '${presetObj ? presetObj.name : presetId}' preset`);
    refreshOverview();
  } catch (e) { snack("Preset failed: " + e.message); }
}

async function stepRoomLimit(rid, serverId, newLimit) {
  const clamped = Math.max(2, Math.min(19, newLimit));
  try {
    await apiFetch("/api/admin/room/config", {
      method: "POST",
      body: JSON.stringify({ room_id: rid, server_id: serverId, player_limit: clamped }),
    });
    snack(`Room #${rid} max players set to ${clamped}`);
    refreshOverview();
  } catch (e) { snack("Update failed: " + e.message); }
}

async function toggleRoomBots(rid, serverId, nextState) {
  try {
    await apiFetch("/api/admin/room/config", {
      method: "POST",
      body: JSON.stringify({ room_id: rid, server_id: serverId, allow_bots: nextState }),
    });
    snack(`Room #${rid} AI bots ${nextState ? "enabled" : "disabled"}`);
    refreshOverview();
  } catch (e) { snack("Update failed: " + e.message); }
}

async function resetRoom(rid, serverId) {
  try {
    await apiFetch("/api/admin/room/reset", { method: "POST", body: JSON.stringify({ room_id: rid, server_id: serverId }) });
    snack(`Reset AI fleet in room #${rid}`);
    refreshOverview();
  } catch (e) { snack("Reset failed: " + e.message); }
}

function toggleRoomExpand(key) {
  if (expandedRooms.has(key)) expandedRooms.delete(key);
  else expandedRooms.add(key);
  if (window._lastOverview) renderOverview(window._lastOverview);
}

function toggleBlueprints() {
  const el = document.getElementById("bp-drawer");
  el.classList.toggle("hidden");
  document.getElementById("btn-toggle-bp").textContent = el.classList.contains("hidden") ? "+ Presets" : "Hide Presets";
}

function setRoomFilter(val) {
  roomFilter = val;
  if (window._lastOverview) renderOverview(window._lastOverview);
}

function colorKey(c) {
  return ["teal","amber","sky","purple","emerald","rose","indigo"].includes(c) ? c : "teal";
}

function stripRoomTag(name) {
  return String(name || "").replace(/\s*\[[^\]]+\]\s*$/g, "").trim() || name;
}

function renderRoomCard(r) {
  const isLive = r.humans.length > 0 || (r.ai && r.ai.bot_count > 0);
  const expandKey = `${r.server_id}:${r.room_id}`;
  const expanded = expandedRooms.has(expandKey);
  const ck = colorKey(r.badge_color);
  const cleanTitle = stripRoomTag(r.name);
  const tagText = r.server_label || (r.balance_mode === "archival" ? "2012 Classic" : "Custom Balance");

  let orbHtml = "";
  if (r.ai && r.gametype === 3 && r.ai.orbs) {
    orbHtml = `<div style="display:flex;gap:8px;flex-wrap:wrap;font-size:12px;color:var(--md-on-surface-variant);">
      <span>Orb 1: <b style="color:var(--md-on-surface)">${esc(r.ai.orbs["1"].place)}</b></span>
      <span>Orb 2: <b style="color:var(--md-on-surface)">${esc(r.ai.orbs["2"].place)}</b></span>
    </div>`;
  }

  let botsHtml = "";
  if (expanded && r.ai && r.ai.bots && r.ai.bots.length) {
    botsHtml = `<div class="table-wrap"><table class="m3-table" style="font-size:12px;">
      <thead><tr><th>Pilot</th><th>Team</th><th>Role</th><th>HP</th><th>K/D</th></tr></thead>
      <tbody>${r.ai.bots.map(b => {
        const pct = b.hpmax > 0 ? Math.max(0, Math.min(100, Math.round(b.hp / b.hpmax * 100))) : 0;
        const tlbl = b.rcid === 3 ? "Aerie" : (b.tmid === 1 ? "T1" : "T2");
        return `<tr>
          <td><b>${esc(b.name)}</b></td><td>${tlbl}</td><td>${esc(b.role)}</td>
          <td><span class="hp-track"><span class="hp-bar" style="width:${pct}%"></span></span>${b.hp}</td>
          <td>${b.kills}/${b.deaths}</td>
        </tr>`;
      }).join("")}</tbody></table></div>`;
  }

  const canBots = r.gametype !== 100;
  const humansRow = r.humans.length
    ? `<div style="display:flex;flex-wrap:wrap;gap:6px;">${r.humans.map(h => `<span class="chip primary">#${h.plid} ${esc(h.username)}</span>`).join(" ")}</div>`
    : (!r.server_running ? `<div style="font-size:12px;color:var(--md-on-surface-variant);">Server stopped</div>` : ``);
  const stateBadge = isLive
    ? `<span class="status-pill up"><span class="status-dot"></span>LIVE</span>`
    : `<span style="font-size:11px;font-weight:600;color:var(--md-on-surface-variant);opacity:0.75;">Idle</span>`;
  return `<div class="room-card accent-${ck} ${isLive ? "simulating" : ""} ${r.server_running ? "" : "srv-stopped"}">
    <div class="room-row">
      <div>
        <div style="display:flex;flex-wrap:wrap;align-items:center;gap:6px;margin-bottom:5px;">
          <span class="bal-tag tag-${ck}"><span class="t-dot"></span>${esc(tagText)}</span>
          <span style="font-size:11px;color:var(--md-on-surface-variant);font-family:var(--md-mono);opacity:0.8;">:${r.server_port} #${r.room_id}</span>
        </div>
        <div class="room-name">${esc(cleanTitle)}</div>
        <div class="room-meta">${esc(r.gametype_name)} · ${esc(r.map_name)} · ${r.ai ? r.ai.bot_count : 0} AI</div>
      </div>
      <div style="display:flex;gap:4px;align-items:center;">
        ${stateBadge}
        <button class="md-btn ghost icon-sm" title="Edit room" aria-label="Edit room" onclick="openEditRoomModal('${esc(r.server_id)}', ${r.room_id})">
          <svg viewBox="0 0 24 24"><path d="M3 17.25V21h3.75L17.81 9.94l-3.75-3.75L3 17.25zM20.71 7.04a1.003 1.003 0 0 0 0-1.42l-2.34-2.34a1.003 1.003 0 0 0-1.42 0l-1.83 1.83 3.75 3.75 1.84-1.82z"/></svg>
        </button>
        <button class="md-btn ghost err icon-sm" title="Remove room" aria-label="Remove room" onclick="deleteRoom(${r.room_id}, '${esc(r.server_id)}', '${esc(cleanTitle)}')">
          <svg viewBox="0 0 24 24"><path d="M19 6.41 17.59 5 12 10.59 6.41 5 5 6.41 10.59 12 5 17.59 6.41 19 12 13.41 17.59 19 19 17.59 13.41 12z"/></svg>
        </button>
      </div>
    </div>
    ${humansRow}
    ${orbHtml}
    <div class="room-controls">
      <div class="stepper" title="Max players in this room">
        <button onclick="stepRoomLimit(${r.room_id}, '${esc(r.server_id)}', ${r.player_limit - 1})" aria-label="Decrease">−</button>
        <span>${r.player_limit} max</span>
        <button onclick="stepRoomLimit(${r.room_id}, '${esc(r.server_id)}', ${r.player_limit + 1})" aria-label="Increase">+</button>
      </div>
      <div style="display:flex;gap:6px;flex-wrap:wrap;">
        ${canBots ? `<button class="md-btn ${r.allow_bots ? "tonal" : "outlined"} sm" onclick="toggleRoomBots(${r.room_id}, '${esc(r.server_id)}', ${!r.allow_bots})">Bots ${r.allow_bots ? "ON" : "OFF"}</button>` : ""}
        ${r.ai && r.ai.bot_count > 0 ? `<button class="md-btn outlined sm" onclick="toggleRoomExpand('${expandKey}')">${expanded ? "Hide" : "Fleet (" + r.ai.bot_count + ")"}</button>` : ""}
        ${r.ai ? `<button class="md-btn danger sm" onclick="resetRoom(${r.room_id}, '${esc(r.server_id)}')">Reset</button>` : ""}
      </div>
    </div>
    ${botsHtml}
  </div>`;
}

function renderOverview(data) {
  window._lastOverview = data;
  serverListCache = data.servers || [];
  document.getElementById("conn-dot").className = "status-dot";
  document.getElementById("conn-text").textContent = "Online";
  const rPorts = (data.server.running_ports || []).join(", ") || "none";
  document.getElementById("server-endpoints").textContent =
    `HTTP :${data.server.http_port} · Active TCP: [${rPorts}] · ${data.server.public_host || "auto host"}`;

  document.getElementById("kpi-servers").textContent = `${data.stats.running_servers}/${data.stats.total_servers}`;
  document.getElementById("kpi-ports").textContent = `Ports: ${rPorts}`;
  document.getElementById("kpi-humans").textContent = data.stats.total_humans;
  document.getElementById("kpi-tcp").textContent = `${data.stats.tcp_clients} TCP socket${data.stats.tcp_clients === 1 ? "" : "s"}`;
  document.getElementById("kpi-bots").textContent = data.stats.total_bots;
  document.getElementById("kpi-rooms-sub").textContent = `${data.stats.active_rooms} simulating · ${data.rooms.length} total`;
  document.getElementById("kpi-users").textContent = data.stats.registered_users;
  document.getElementById("kpi-factions").textContent = `Inc ${data.stats.incorruptus_count} · Omn ${data.stats.omnitron_count}`;
  document.getElementById("kpi-uptime").textContent = fmtUptime(data.server.uptime_sec);
  document.getElementById("kpi-mega").textContent = `Mega-Cannon: ${data.balance.mothership_mega_weapon_damage}`;

  // Presets & Blueprints Launcher (dynamic — updates immediately on add/edit/delete)
  const nextPresets = data.presets_list || data.blueprints || [];
  const nextSig = JSON.stringify(nextPresets);
  if (nextSig !== lastPresetsSig) {
    applyPresetsUI(nextPresets);
  } else {
    syncCreatePresetSelect(false);
  }

  // Compact Managed Servers Deck
  const deck = document.getElementById("servers-deck");
  deck.innerHTML = serverListCache.map(s => {
    const ck = colorKey(s.badge_color);
    const roomCount = s.rooms.length;
    const qsControl = s.quick_select
      ? `<span class="qs-btn active" title="Quick Select target (0ms priority)">★ Quick Select</span>`
      : `<button class="qs-btn" title="Set as Quick Select target" onclick="serverAction('quick_select', '${esc(s.server_id)}', '${esc(s.label)}')">☆ Quick Select</button>`;
    const errHtml = s.last_error ? `<div class="chip error" style="height:auto;padding:6px 10px;font-size:11px;">${esc(s.last_error)}</div>` : ``;
    return `<div class="srv-tile accent-${ck} ${s.running ? "" : "stopped"}">
      <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;">
        <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;">
          <span class="bal-tag tag-${ck}"><span class="t-dot"></span>${esc(s.label)}</span>
          <span style="font-family:var(--md-mono);font-size:12px;color:var(--md-on-surface-variant);opacity:0.85;">:${s.port}</span>
        </div>
        <div style="display:flex;align-items:center;gap:6px;">
          ${qsControl}
          <span class="status-pill ${s.running ? "up" : "off"}">
            <span class="status-dot ${s.running ? "" : "err"}"></span>${s.running ? "UP" : "OFF"}
          </span>
        </div>
      </div>
      <div class="srv-stats">
        <span>${roomCount} ${roomCount === 1 ? "room" : "rooms"}</span><span class="sep">·</span>
        <span>${s.balance.room_player_limit}p cap</span><span class="sep">·</span>
        <span>${s.balance.bot_count} bots (${Math.round(s.balance.bot_skill * 100)}%)</span><span class="sep">·</span>
        <span>${s.balance.ship_hp_mult}x HP</span><span class="sep">·</span>
        <span>${s.balance.ship_speed_mult}x speed</span>
      </div>
      ${errHtml}
      <div class="srv-footer">
        <div class="srv-actions">
          <button class="md-btn tonal sm" onclick="switchTab('balance'); selectProfile('${esc(s.server_id)}')">Tune</button>
          <button class="md-btn outlined sm" onclick="openAddRoomModal('${esc(s.server_id)}', '${esc(s.label)}', ${s.balance.room_player_limit})">+ Room</button>
        </div>
        <div class="srv-actions">
          ${s.running
            ? `<button class="md-btn ghost icon-sm" title="Stop server" aria-label="Stop" onclick="serverAction('stop', '${esc(s.server_id)}', '${esc(s.label)}')">
                 <svg viewBox="0 0 24 24"><path d="M6 6h12v12H6z"/></svg>
               </button>
               <button class="md-btn ghost icon-sm" title="Restart server" aria-label="Restart" onclick="serverAction('restart', '${esc(s.server_id)}', '${esc(s.label)}')">
                 <svg viewBox="0 0 24 24"><path d="M17.65 6.35A7.958 7.958 0 0 0 12 4c-4.42 0-7.99 3.58-7.99 8s3.57 8 7.99 8c3.73 0 6.84-2.55 7.73-6h-2.08A5.99 5.99 0 0 1 12 18c-3.31 0-6-2.69-6-6s2.69-6 6-6c1.66 0 3.14.69 4.22 1.78L13 11h7V4l-2.35 2.35z"/></svg>
               </button>`
            : `<button class="md-btn filled sm" onclick="serverAction('start', '${esc(s.server_id)}', '${esc(s.label)}')">Start</button>`}
          ${serverListCache.length > 1
            ? `<button class="md-btn ghost err icon-sm" title="Delete server" aria-label="Delete" onclick="serverAction('delete', '${esc(s.server_id)}', '${esc(s.label)}')">
                 <svg viewBox="0 0 24 24"><path d="M6 19c0 1.1.9 2 2 2h8c1.1 0 2-.9 2-2V7H6v12zM19 4h-3.5l-1-1h-5l-1 1H5v2h14V4z"/></svg>
               </button>` : ""}
        </div>
      </div>
    </div>`;
  }).join("");

  // Filter Chips for Merged Rooms Grid
  const fbar = document.getElementById("room-filter-bar");
  const validIds = new Set(["all", "live", ...serverListCache.map(s => s.server_id)]);
  if (!validIds.has(roomFilter)) roomFilter = "all";
  fbar.innerHTML = [
    `<button class="server-chip ${roomFilter === "all" ? "active" : ""}" onclick="setRoomFilter('all')">All <span style="opacity:0.65;">${data.rooms.length}</span></button>`,
    `<button class="server-chip ${roomFilter === "live" ? "active" : ""}" onclick="setRoomFilter('live')">Live <span style="opacity:0.65;">${data.stats.active_rooms}</span></button>`,
    ...serverListCache.map(s => {
      const ck = colorKey(s.badge_color);
      return `<button class="server-chip ${roomFilter === s.server_id ? "active" : ""}" onclick="setRoomFilter('${esc(s.server_id)}')">
        <span class="c-dot dot-${ck}"></span>
        <span>${esc(s.label)}</span>
        <span style="opacity:0.65;">${s.rooms.length}</span>
      </button>`;
    }),
  ].join("");

  // Merged Rooms Grid (all servers together, sorted New Balance / Quick Select first, each with pretty colored tag)
  const filteredRooms = (data.rooms || []).filter(r => {
    if (roomFilter === "all") return true;
    if (roomFilter === "live") return r.humans.length > 0 || (r.ai && r.ai.bot_count > 0);
    return r.server_id === roomFilter;
  });
  const mgrid = document.getElementById("merged-rooms-grid");
  mgrid.innerHTML = filteredRooms.length
    ? filteredRooms.map(renderRoomCard).join("")
    : `<div style="padding:20px;color:var(--md-on-surface-variant);font-size:13px;">No rooms match this filter.</div>`;

  document.getElementById("pilots-count").textContent = `${data.pilots.length} registered pilots`;
  document.getElementById("pilots-tbody").innerHTML = data.pilots.map(u => `
    <tr>
      <td>${u.id}</td><td><b>${esc(u.username)}</b></td><td>${esc(u.last_side || "none")}</td>
      <td>${esc(u.player_class || "none")}</td><td>${u.kill_points}</td><td>${u.death_points}</td>
      <td>${u.player_kill}</td><td>${u.bot_kill}</td>
      <td style="font-family:var(--md-mono);font-size:11px;color:var(--md-on-surface-variant);">${esc(u.expansion_list || "—")}</td>
    </tr>`).join("");

  const logBox = document.getElementById("log-box");
  const atBottom = logBox.scrollHeight - logBox.scrollTop - logBox.clientHeight < 40;
  logBox.innerHTML = data.logs.map(l =>
    `<div class="log-${esc(l.level)}">[${esc(l.time)}] [${esc(l.level)}] ${esc(l.message)}</div>`
  ).join("");
  if (atBottom) logBox.scrollTop = logBox.scrollHeight;

  serverBalances = data.balances || {};
  presetDefaults = data.presets || presetDefaults;
  if (!activeProfile || !serverBalances[activeProfile]) {
    const prim = serverListCache.find(s => s.quick_select) || serverListCache[0];
    activeProfile = prim ? prim.server_id : "";
  }
  renderTuneChips();
  if (activeProfile && (!serverBalance || dirtyKeys().length === 0)) {
    serverBalance = Object.assign({}, serverBalances[activeProfile]);
    draftBalance = Object.assign({}, serverBalance);
    const srv = serverListCache.find(s => s.server_id === activeProfile);
    document.getElementById("save-target-file").textContent = srv
      ? `${srv.label} (:${srv.port}) → data/servers.json`
      : "data/servers.json";
    hydrateBalanceForm(draftBalance);
  }
}

async function refreshOverview() {
  try {
    const data = await apiFetch("/api/admin/overview");
    renderOverview(data);
  } catch (e) {
    if (e.message !== "Unauthorized") {
      document.getElementById("conn-dot").className = "status-dot err";
      document.getElementById("conn-text").textContent = "Offline";
    }
  }
}

buildBalanceForm();
refreshOverview();
setInterval(() => { if (autoRefresh) refreshOverview(); }, 2000);
</script>
</body>
</html>
"""
ADMIN_HTML = ADMIN_HTML.replace("__PF_LOGO_URI__", _LOGO_DATA_URI)
