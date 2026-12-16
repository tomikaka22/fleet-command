"""Material You (Material Design 3) Responsive Admin & Balance WebUI for Pocket Fleet 1.5.7.

Served directly by PocketFleetHTTPServer at GET / and GET /admin with zero
external dependencies (works offline, on LAN, over USB adb reverse, and in Podman Quadlet).
"""

from __future__ import annotations

ADMIN_HTML = r"""<!DOCTYPE html>
<html lang="en" data-theme="dark">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover" />
<title>Pocket Fleet — Material You Console</title>
<link rel="icon" type="image/png" href="data:image/png;base64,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" />
<style>
  /* ===== Material Design 3 (Material You) — Pocket Fleet Orange Palette ===== */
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
    <div class="rail-brand" title="Pocket Fleet" style="background:none;padding:0;overflow:hidden;"><img src="data:image/png;base64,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" alt="PF" style="width:44px;height:44px;border-radius:14px;display:block;" /></div>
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
        <h1>Pocket Fleet Command</h1>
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

<!-- M3 Add Room Dialog -->
<div class="dialog-scrim" id="add-room-modal" onclick="if(event.target===this) closeModal('add-room-modal')">
  <div class="m3-dialog">
    <h3>Add Room to <span id="ar-srv-name">Server</span></h3>
    <div class="setting-desc">Immediately adds a persistent room to this server's room browser list.</div>
    <input type="hidden" id="ar-server-id" />
    <div class="dlg-grid">
      <div class="dlg-full"><label class="dlg-lbl">Room Name<input type="text" id="ar-name" value="Vanguard Sector" /></label></div>
      <div><label class="dlg-lbl">Game Mode
        <select id="ar-gametype">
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
      <div style="display:flex;align-items:center;justify-content:space-between;padding-top:18px;">
        <span class="dlg-lbl">AI Bots</span>
        <label class="m3-switch"><input type="checkbox" id="ar-bots" checked /><span class="m3-track"></span></label>
      </div>
    </div>
    <div style="display:flex;justify-content:flex-end;gap:8px;">
      <button class="md-btn outlined" onclick="closeModal('add-room-modal')">Cancel</button>
      <button class="md-btn filled" onclick="submitAddRoom()">Add Room</button>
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
    label: "Primary Heat Capacity (ms)", desc: "Heat bar duration before primary cannon overheats (0 disables overheat)." },
  { key: "weapon1_overheat_ms", group: "weapons", type: "range", min: 0, max: 6000, step: 100, tag: "relog",
    label: "Primary Overheat Lockout (ms)", desc: "Cooldown lockout duration when primary gun overheats." },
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

// Restore Material You Light / Dark Theme (Pocket Fleet Orange)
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

function openAddRoomModal(serverId, label, defaultCap) {
  document.getElementById("ar-server-id").value = serverId;
  document.getElementById("ar-srv-name").textContent = label;
  document.getElementById("ar-cap").value = defaultCap || 16;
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
  const payload = {
    server_id: sid,
    name: document.getElementById("ar-name").value.trim() || "Custom Arena",
    gametype: Number(document.getElementById("ar-gametype").value),
    map_id: Number(document.getElementById("ar-map").value),
    player_limit: Number(document.getElementById("ar-cap").value || 16),
    allow_bots: document.getElementById("ar-bots").checked,
  };
  try {
    const res = await apiFetch("/api/admin/room/add", { method: "POST", body: JSON.stringify(payload) });
    closeModal("add-room-modal");
    snack(`Added room #${res.room_id} '${payload.name}'`);
    refreshOverview();
  } catch (e) { snack("Add room failed: " + e.message); }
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
