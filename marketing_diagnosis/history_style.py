STYLE = """
:root {
  color-scheme: light;
  --ink: #172e28;
  --muted: #556a62;
  --line: #dbe4de;
  --line-soft: #ecf2ee;
  --paper: #f3f6f4;
  --sheet: #ffffff;
  --brand: #153c32;
  --brand-2: #1f5445;
  --accent: #0f6e53;
  --accent-soft: #ebf5f0;
  --up: #0d6e47;
  --up-bg: #eaf7f0;
  --up-border: #bce4ce;
  --down: #b53422;
  --down-bg: #fdf0ee;
  --down-border: #f3c6bf;
  --flat: #4d625a;
  --flat-bg: #eef2f0;
  --flat-border: #d5dfd9;
  --warn: #9d570b;
  --warn-bg: #fdf5e7;
  --warn-border: #f2d7aa;
  --shadow: 0 4px 16px rgba(18, 52, 42, 0.05);
}
*, *::before, *::after { box-sizing: border-box; }
body {
  margin: 0;
  background: var(--paper);
  color: var(--ink);
  font: 15px/1.55 "PingFang SC", "Microsoft YaHei", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
  font-variant-numeric: tabular-nums;
}
.cmp-wrap { width: 100%; max-width: none; margin: 0 auto; padding-inline: clamp(16px, 2.5vw, 36px); }
main { width: 100%; max-width: none; margin: 0 auto; padding: 18px clamp(16px, 2.5vw, 36px) 72px; }
a { color: var(--accent); text-decoration: none; }
a:hover { text-decoration: underline; }
button { font: inherit; cursor: pointer; }
:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; }

/* Header */
.cmp-header {
  width: 100%;
  background: linear-gradient(135deg, var(--brand) 0%, var(--brand-2) 100%);
  color: #e6f2ec;
  border-bottom: 1px solid #285747;
  box-shadow: 0 3px 14px rgba(18, 52, 42, 0.12);
}
.cmp-header-inner {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 18px;
  flex-wrap: wrap;
  padding-block: 20px 22px;
}
.cmp-meta-row { display: flex; align-items: center; gap: 10px; flex-wrap: wrap; margin-bottom: 6px; }
.cmp-hotel-badge {
  display: inline-flex;
  align-items: center;
  padding: 3px 11px;
  border-radius: 999px;
  background: rgba(255, 255, 255, 0.14);
  color: #ffffff;
  font-size: 14px;
  font-weight: 600;
}
.cmp-period { font-size: 14px; color: #c4ded2; }
.cmp-header h1 { margin: 0 0 4px; color: #ffffff; font-size: clamp(22px, 2.8vw, 30px); line-height: 1.2; letter-spacing: -0.01em; }
.cmp-subtitle { margin: 0; font-size: 14px; color: #afd1c1; }
.cmp-back {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 9px 16px;
  border-radius: 9px;
  background: #ffffff;
  color: var(--brand);
  font-size: 14px;
  font-weight: 700;
  white-space: nowrap;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
  transition: transform 0.15s ease, background 0.15s ease;
}
.cmp-back:hover { text-decoration: none; background: #eef7f2; transform: translateY(-1px); }

/* Channel Tabs */
.cmp-tabs { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; margin: 18px 0; }
.cmp-tabs button {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 9px 22px;
  border-radius: 10px;
  border: 1px solid var(--line);
  background: var(--sheet);
  color: var(--brand);
  font-weight: 600;
  font-size: 14px;
  transition: all 0.15s ease;
}
.cmp-tabs button:hover { background: var(--accent-soft); border-color: #b7d3c4; }
.cmp-tabs button[aria-pressed="true"] {
  background: var(--accent);
  border-color: var(--accent);
  color: #ffffff;
  box-shadow: 0 3px 10px rgba(15, 110, 83, 0.24);
}
.tab-count {
  font-size: 12px;
  font-weight: 600;
  padding: 1px 7px;
  border-radius: 999px;
  background: rgba(15, 110, 83, 0.1);
  color: inherit;
}
.cmp-tabs button[aria-pressed="true"] .tab-count { background: rgba(255, 255, 255, 0.2); }

/* Card Sections */
.cmp-card {
  background: var(--sheet);
  border: 1px solid var(--line);
  border-radius: 14px;
  padding: 22px 26px;
  margin-bottom: 18px;
  box-shadow: var(--shadow);
  scroll-margin-top: 16px;
}
.sec-head {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 12px;
  flex-wrap: wrap;
  margin-bottom: 14px;
}
.sec-head h2, .sec-head h3 { margin: 0; line-height: 1.35; }
h2 { font-size: 19px; color: var(--ink); }
h3 { font-size: 16px; color: var(--ink); }
.sec-note { font-size: 14px; color: var(--muted); font-weight: 400; }
.footnote { margin: 12px 0 0; font-size: 14px; color: var(--muted); }

/* Delta Pills */
.delta-pill {
  display: inline-flex;
  align-items: center;
  gap: 3px;
  padding: 2px 8px;
  border-radius: 6px;
  font-size: 14px;
  font-weight: 700;
  line-height: 1.35;
  white-space: nowrap;
  border: 1px solid transparent;
}
.delta-pill.up { color: var(--up); background: var(--up-bg); border-color: var(--up-border); }
.delta-pill.down { color: var(--down); background: var(--down-bg); border-color: var(--down-border); }
.delta-pill.neutral { color: var(--flat); background: var(--flat-bg); border-color: var(--flat-border); font-weight: 600; }
.delta-pill.rule-changed { color: var(--warn); background: var(--warn-bg); border-color: var(--warn-border); font-weight: 600; }
.delta-dash { color: #95a8a0; }

/* Hero */
.hero {
  display: grid;
  grid-template-columns: minmax(320px, 1fr) minmax(420px, 2.2fr);
  gap: 24px;
  align-items: stretch;
}
.hero-score {
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  padding-right: 22px;
  border-right: 1px solid var(--line-soft);
}
.hero-eyebrow { font-size: 14px; font-weight: 600; color: var(--muted); }
.hero-total {
  margin: 6px 0 12px;
  font-size: 46px;
  font-weight: 800;
  line-height: 1.05;
  color: var(--brand);
  letter-spacing: -0.02em;
}
.hero-benchmarks {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(112px, 1fr));
  gap: 10px;
  margin-bottom: 12px;
}
.bench-box {
  padding: 10px 12px;
  border-radius: 10px;
  background: #f6faf7;
  border: 1px solid var(--line-soft);
}
.bench-label { display: flex; justify-content: space-between; font-size: 12px; color: var(--muted); margin-bottom: 4px; }
.bench-val { font-size: 18px; font-weight: 700; color: var(--ink); }
.hero-deltas { display: flex; flex-direction: column; gap: 7px; }
.hero-delta-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  font-size: 14px;
  color: var(--muted);
}

.hero-trend { display: flex; flex-direction: column; justify-content: space-between; min-width: 0; }
.trend-wrap {
  width: 100%;
  background: #fafcfa;
  border: 1px solid var(--line-soft);
  border-radius: 12px;
  padding: 10px 10px 4px;
}
.trend-svg { display: block; width: 100%; height: auto; max-height: 196px; }
.trend-val { text-anchor: middle; font-size: 14px; font-weight: 700; fill: #18493c; }
.trend-val.is-latest { fill: #0d6e47; font-size: 14px; }
.trend-date { text-anchor: middle; font-size: 13px; fill: #5e746c; }
.trend-axis { text-anchor: end; font-size: 12px; fill: #80968e; }

/* KPI Sparkline Wall */
.kpi-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 14px;
}
.kpi-card {
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  padding: 14px 16px 12px;
  border-radius: 12px;
  background: #fafcfa;
  border: 1px solid var(--line);
  border-top: 3px solid #9ab4aa;
  transition: transform 0.14s ease, box-shadow 0.14s ease;
}
.kpi-card:hover { transform: translateY(-2px); box-shadow: 0 6px 18px rgba(18, 52, 42, 0.08); }
.kpi-card.is-up { border-top-color: var(--up); background: #f8fcf9; }
.kpi-card.is-down { border-top-color: var(--down); background: #fffbf9; }
.kpi-card.is-mixed { border-top-color: var(--warn); background: #fffcf7; }
.kpi-head { display: flex; align-items: center; justify-content: space-between; gap: 8px; min-height: 24px; margin-bottom: 6px; }
.kpi-title {
  font-size: 14.5px; font-weight: 700; color: var(--ink); line-height: 1.3;
  white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
}
.kpi-hint {
  flex-shrink: 0; font-size: 11px; font-weight: 600; color: var(--muted);
  background: #edf2ef; padding: 1px 6px; border-radius: 4px;
}
.kpi-main { display: flex; align-items: baseline; justify-content: space-between; gap: 8px; flex-wrap: wrap; margin-bottom: 6px; }
.kpi-val { font-size: 25px; font-weight: 800; color: var(--brand); line-height: 1.1; }
.kpi-badge-wrap { display: inline-flex; align-items: center; gap: 5px; }
.kpi-cmp-lbl { font-size: 12px; color: var(--muted); }
.kpi-badge-wrap .delta-pill { font-size: 12.5px; padding: 1px 7px; }
.kpi-chart { margin: 4px 0 8px; }
.kpi-spark { display: block; width: 100%; height: 44px; }
.kpi-stages {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 6px;
  padding-top: 8px;
  border-top: 1px dashed var(--line);
}
.kpi-stages.is-two { grid-template-columns: repeat(2, minmax(0, 1fr)); }
.kpi-st { display: flex; flex-direction: column; gap: 2px; }
.kpi-st:nth-child(2):not(:last-child) { text-align: center; }
.kpi-st:last-child { text-align: right; }
.kpi-st-k { font-size: 11.5px; color: var(--muted); }
.kpi-st-v { font-size: 13px; font-weight: 600; color: var(--ink); }
.kpi-st.is-curr .kpi-st-v { color: var(--brand); font-weight: 700; }
.kpi-vs-first {
  display: flex; align-items: center; justify-content: space-between; gap: 8px;
  margin-top: 7px; padding-top: 6px; border-top: 1px solid var(--line-soft);
  font-size: 12px; color: var(--muted);
}
.kpi-vs-first .delta-pill { font-size: 12px; padding: 1px 6px; }

/* Diverging Score Movement Chart */
.div-chart {
  margin: 4px 0 18px;
  padding: 14px 16px;
  border-radius: 12px;
  background: #f9fbfa;
  border: 1px solid var(--line-soft);
}
.div-legend {
  display: flex; justify-content: space-between; font-size: 12px; font-weight: 600;
  color: var(--muted); margin-bottom: 10px; padding-inline: 2px;
}
.div-legend span:first-child { color: var(--down); }
.div-legend span:last-child { color: var(--up); }
.div-row {
  display: grid;
  grid-template-columns: minmax(120px, 210px) 1fr 94px;
  align-items: center;
  gap: 12px;
  padding: 6px 0;
  border-top: 1px solid #edf2ee;
}
.div-row:first-of-type { border-top: 0; }
.div-name { font-size: 13.5px; font-weight: 600; color: var(--ink); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.div-track { display: grid; grid-template-columns: 1fr 2px 1fr; align-items: center; height: 18px; }
.div-side { display: flex; align-items: center; height: 100%; }
.div-side.is-left { justify-content: flex-end; padding-right: 4px; }
.div-side.is-right { justify-content: flex-start; padding-left: 4px; }
.div-axis { width: 2px; height: 22px; background: #c5d4cd; border-radius: 2px; }
.div-bar { display: block; height: 11px; border-radius: 4px; }
.div-bar.is-up { background: linear-gradient(90deg, #1ea36d 0%, #0d6e47 100%); }
.div-bar.is-down { background: linear-gradient(270deg, #e05e4b 0%, #b53422 100%); }
.div-delta { text-align: right; }

/* Grouped Horizontal Bar Chart (G1..G8) */
.gb-chart {
  margin-bottom: 18px;
  padding: 16px 18px;
  border-radius: 12px;
  background: #f9fbfa;
  border: 1px solid var(--line-soft);
}
.gb-legend { display: flex; align-items: center; flex-wrap: wrap; gap: 16px; margin-bottom: 12px; font-size: 12.5px; color: var(--muted); font-weight: 600; }
.gb-leg-item { display: inline-flex; align-items: center; gap: 6px; }
.gb-swatch { display: inline-block; width: 12px; height: 9px; border-radius: 3px; }
.gb-swatch.bar-first, .gb-fill.bar-first { background: #c5d3cc; }
.gb-swatch.bar-prev, .gb-fill.bar-prev { background: #6fb298; }
.gb-swatch.bar-curr, .gb-fill.bar-curr { background: #0f6e53; }
.gb-row {
  display: grid;
  grid-template-columns: minmax(150px, 210px) 1fr auto;
  align-items: center;
  gap: 14px;
  padding: 10px 0;
  border-top: 1px solid #e7efea;
}
.gb-row:first-of-type { border-top: 0; padding-top: 4px; }
.gb-title { font-size: 14px; font-weight: 700; color: var(--brand); }
.gb-bars { display: flex; flex-direction: column; gap: 4px; min-width: 0; }
.gb-line { display: flex; align-items: center; gap: 8px; min-height: 12px; }
.gb-fill { display: inline-block; height: 9px; border-radius: 4px; max-width: calc(100% - 48px); transition: width 0.25s ease; }
.gb-num { font-size: 12px; font-weight: 700; color: var(--ink); white-space: nowrap; }
.gb-empty { font-size: 11.5px; color: #96a8a0; }
.gb-deltas { display: flex; align-items: center; gap: 10px; flex-shrink: 0; }
.gb-deltas > div { display: flex; flex-direction: column; align-items: flex-end; gap: 2px; min-width: 72px; }
.gb-deltas small { font-size: 11px; color: var(--muted); }

/* Inline Table Sparkline & Status Timeline */
.col-trend { width: 92px; text-align: center !important; }
.mini-spark { display: inline-block; width: 76px; height: 22px; vertical-align: middle; }
.state-track { display: inline-flex; align-items: center; justify-content: center; gap: 0; vertical-align: middle; }
.st-dot { width: 9px; height: 9px; border-radius: 50%; display: inline-block; border: 1.5px solid #ffffff; box-shadow: 0 0 0 1px #c3d1ca; }
.st-dot.is-good { background: var(--up); box-shadow: 0 0 0 1px var(--up); }
.st-dot.is-bad { background: var(--down); box-shadow: 0 0 0 1px var(--down); }
.st-dot.is-missing { background: #d0dbd5; }
.st-line { width: 14px; height: 2px; background: #cfdcd5; display: inline-block; }

/* Movement Summary & Highlights */
.counts-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 12px;
  margin-bottom: 14px;
}
.count-card {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 12px 16px;
  border-radius: 10px;
  border: 1px solid var(--line-soft);
  background: #f8fbf9;
}
.count-card.is-up { background: var(--up-bg); border-color: var(--up-border); color: var(--up); }
.count-card.is-down { background: var(--down-bg); border-color: var(--down-border); color: var(--down); }
.count-card.is-flat { background: var(--flat-bg); border-color: var(--flat-border); color: var(--flat); }
.count-card strong { font-size: 24px; line-height: 1; }
.count-card span { font-size: 14px; font-weight: 600; }

[hidden] { display:none !important; }
.trend-wrap.mobile { display:none; }
.moves { margin: 0 0 20px; }
.moves table { min-width:0; }
.moves th:first-child { width:42%; }
.moves a { color:var(--brand); text-decoration:underline; text-underline-offset:3px; }
.item-row { scroll-margin-top:18px; }
.item-row:target { background:#f2faf6; }
.highlights { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
.hl-box {
  padding: 16px 18px;
  border-radius: 12px;
  border: 1px solid var(--line-soft);
  background: #fbfdfb;
}
.hl-box.is-up { border-top: 3px solid var(--up); background: #f5fbf7; border-color: #d6ede0; border-top-color: var(--up); }
.hl-box.is-down { border-top: 3px solid var(--down); background: #fff9f7; border-color: #f4deda; border-top-color: var(--down); }
.hl-box h3 { margin: 0 0 10px; font-size: 15px; display: flex; align-items: center; gap: 6px; }
.hl-box.is-up h3 { color: var(--up); }
.hl-box.is-down h3 { color: var(--down); }
.hl-list { list-style: none; margin: 0; padding: 0; display: flex; flex-direction: column; gap: 8px; }
.hl-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding: 9px 11px;
  border-radius: 8px;
  background: rgba(255, 255, 255, 0.85);
  border: 1px solid rgba(20, 50, 40, 0.06);
}
.hl-main { min-width: 0; }
.hl-name { font-size: 15px; font-weight: 600; color: var(--ink); overflow-wrap: anywhere; }
.hl-vals { font-size: 15px; color: var(--muted); margin-top: 2px; }
.hl-vals .arrow { color: #8fa39b; margin: 0 4px; }
.hl-empty { font-size: 15px; color: var(--muted); padding: 4px 0; }

/* Tables */
.scroll { overflow-x: auto; border: 1px solid var(--line); border-radius: 10px; }
table { width: 100%; min-width: 720px; border-collapse: collapse; font-size: 15px; background: var(--sheet); }
thead th {
  background: #edf3ee;
  color: #1f4034;
  font-size: 14px;
  font-weight: 700;
  text-align: right;
  padding: 11px 12px;
  border-bottom: 1px solid #cddad2;
}
thead th small { display: block; margin: 2px 0 0; font-size: 13px; font-weight: 500; color: var(--muted); }
tbody th, tbody td {
  text-align: right;
  padding: 11px 12px;
  border-bottom: 1px solid var(--line-soft);
  max-width: 220px;
  overflow-wrap: anywhere;
}
th:first-child { text-align: left; width: 28%; font-weight: 600; color: var(--ink); }
tbody tr:last-child th, tbody tr:last-child td { border-bottom: 0; }
tbody tr:hover { background: #f6faf7; }
th.col-current, td.col-current { background: #f4faf6; font-weight: 700; color: var(--brand); }
thead th.col-current { background: #dff0e6; color: var(--brand); }
tbody tr.total-row th, tbody tr.total-row td {
  background: #e9f4ee;
  font-weight: 700;
  color: var(--brand);
  border-top: 2px solid #bed6c8;
}

/* Details Toolbar & Accordion */
.detail-toolbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  flex-wrap: wrap;
  margin: 26px 0 14px;
}
.detail-toolbar h2 { margin: 0; }
.detail-actions { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
.filter-group {
  display: inline-flex;
  background: #e6eee9;
  padding: 3px;
  border-radius: 9px;
  gap: 3px;
}
.filter-btn {
  border: 0;
  background: transparent;
  color: var(--brand);
  font-size: 14px;
  font-weight: 600;
  padding: 6px 12px;
  border-radius: 7px;
  transition: all 0.15s ease;
}
.filter-btn[aria-pressed="true"] {
  background: var(--sheet);
  color: var(--accent);
  box-shadow: 0 1px 4px rgba(15, 50, 40, 0.12);
}
.toggle-all-btn {
  border: 1px solid var(--line);
  background: var(--sheet);
  color: var(--brand);
  font-size: 14px;
  font-weight: 600;
  padding: 7px 13px;
  border-radius: 8px;
}
.toggle-all-btn:hover { background: var(--accent-soft); }

.group-card .sec-head {
  padding-bottom: 10px;
  border-bottom: 1px solid var(--line-soft);
  margin-bottom: 4px;
}
.group-badge { display: inline-flex; align-items: center; gap: 8px; font-size: 15px; font-weight: 600; color: var(--muted); }
.group-badge strong { color: var(--brand); }

details.item-row { border-top: 1px solid var(--line-soft); }
details.item-row:first-of-type { border-top: 0; }
details.item-row summary {
  list-style: none;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  cursor: pointer;
  padding: 13px 6px;
  border-radius: 8px;
  transition: background 0.12s ease;
}
details.item-row summary::-webkit-details-marker { display: none; }
details.item-row summary:hover { background: #f6faf7; }
.sum-left { display: flex; align-items: center; gap: 9px; min-width: 0; font-weight: 600; color: var(--ink); }
.sum-chevron {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 18px;
  height: 18px;
  color: #6a8279;
  font-size: 12px;
  transition: transform 0.18s ease;
  flex-shrink: 0;
}
details.item-row[open] .sum-chevron { transform: rotate(90deg); color: var(--accent); }
.state-dot { width: 8px; height: 8px; border-radius: 50%; flex-shrink: 0; background: #bccac3; }
.state-dot.up { background: var(--up); }
.state-dot.down { background: var(--down); }
.sum-right { display: inline-flex; align-items: center; gap: 8px; flex-shrink: 0; font-size: 15px; color: var(--muted); }
.sum-score { font-weight: 700; color: var(--ink); }
.item-body { padding: 4px 0 16px; }
.filter-empty {
  text-align: center;
  padding: 28px 16px;
  color: var(--muted);
  background: var(--sheet);
  border: 1px dashed var(--line);
  border-radius: 12px;
}

@media (max-width: 1180px) {
  .kpi-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}
@media (max-width: 820px) {
  .cmp-wrap { padding-inline: 12px; }
  main { padding: 14px 12px 64px; }
  .cmp-header-inner { padding-block: 16px; }
  .cmp-card { padding: 16px; }
  .hero { grid-template-columns: 1fr; gap: 18px; }
  .hero-score { padding-right: 0; padding-bottom: 16px; border-right: 0; border-bottom: 1px solid var(--line-soft); }
  .kpi-grid { grid-template-columns: 1fr; }
  .div-row { grid-template-columns: 110px 1fr 82px; gap: 8px; }
  .gb-row { grid-template-columns: 1fr; gap: 8px; }
  .gb-deltas { justify-content: flex-start; }
  .gb-deltas > div { align-items: flex-start; }
  .counts-grid { grid-template-columns: 1fr; }
  .highlights { grid-template-columns: 1fr; }
  th:first-child { position: sticky; left: 0; background: #f6faf8; width: 150px; z-index: 1; }
  thead th:first-child { background: #edf3ee; }
  tbody tr.total-row th:first-child { background: #e9f4ee; }
  table { min-width: 640px; font-size: 15px; }
}
@media (max-width: 560px) {
  .kpi-top {min-height:0}
  .trend-wrap.desktop {display:none}
  .trend-wrap.mobile {display:block;padding:4px 0}
  .trend-svg {max-height:none}
  .moves th,.moves td {padding:9px 4px;font-size:14px}
  .moves .delta-pill {padding:2px 4px;font-size:13px}
  .counts-grid {grid-template-columns:repeat(3,1fr);gap:6px}
  .count-card {flex-direction:column;gap:6px;padding:10px 0}
  .count-card span {font-size:13px}
  .sec-head {flex-wrap:wrap}
  .sum-left {min-width:0}
}
@media print {
  body { background: #ffffff; }
  .cmp-back, .cmp-tabs, .detail-actions { display: none !important; }
  .cmp-card { box-shadow: none; break-inside: avoid; }
}
"""
