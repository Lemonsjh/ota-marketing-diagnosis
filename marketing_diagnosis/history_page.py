"""Independent channel-by-channel comparison with no network requests."""
from html import escape
from .history_metrics import metric
from .report_groups import TITLES
from .history_style import STYLE

NAMES = {"meituan": "美团", "ctrip": "携程"}
DASH = "—"


def score(items, group=None):
    parts = {k: v for k, v in items.items() if (group is None or v["group"] == group) and v["score"] is not None}
    return (metric("得分", sum(v["score"] for v in parts.values()), "分", 1) if parts else None,
            {k: v["rule"] for k, v in parts.items()})


def show(v):
    return escape(v[0]) if v else DASH


def delta(old, new, compatible=True):
    if not old or not new:
        return DASH, None
    if not compatible:
        return '<span class="delta-pill rule-changed">口径变化</span>', None
    if old[2] != new[2]:
        return DASH, None
    if old[1] is None or new[1] is None:
        if old[0] == new[0]:
            return '<span class="delta-pill neutral">持平</span>', 0
        return '<span class="delta-pill neutral">有变化</span>', None
    diff = round(new[1] - old[1], 2)
    if not diff:
        if old[0] == new[0]:
            return '<span class="delta-pill neutral">持平</span>', 0
        return '<span class="delta-pill neutral">有变化</span>', None
    direction = new[3] * (1 if diff > 0 else -1)
    tone = {1: "up", -1: "down", 0: "neutral"}[direction]
    prefix = {1: "▲ ", -1: "▼ ", 0: ""}[direction]
    unit = new[2]
    if unit == "名":
        text = ("提升" if diff < 0 else "下降") + f"{abs(diff):g}名"
    elif not unit and new[0] in ("已开通", "已报名", "已参与", "已参加", "已上传", "已配置", "已达标",
                                  "未开通", "未报名", "未参与", "未参加", "未上传", "未配置", "未达标"):
        text = new[0]
    else:
        text = f"{diff:+g}" + (" 个百分点" if unit == "%" else unit)
    return f'<span class="delta-pill {tone}">{prefix}{escape(text)}</span>', direction or None


def _cell_delta(html):
    return f'<span class="delta-dash">{DASH}</span>' if html == DASH else html


def table(dates, rows):
    headings = ["首次", "上次", "本次"] if len(dates) == 3 else ["首次", "本次"]
    head = "".join(
        f'<th class="{"col-current" if idx == len(dates) - 1 else ""}">{label}<small>{day}</small></th>'
        for idx, (label, day) in enumerate(zip(headings, dates))
    )
    if len(dates) == 3:
        head += "<th>较上次</th>"
    return ('<div class="scroll"><table><thead><tr><th>指标</th>' + head
            + "<th>较首次</th></tr></thead><tbody>" + "".join(rows) + "</tbody></table></div>")


def line(label, values, rules=None, *, row_class=""):
    cells = "".join(
        f'<td class="{"col-current" if idx == len(values) - 1 else ""}">{show(v)}</td>'
        for idx, v in enumerate(values)
    )
    for i in reversed(range(len(values) - 1)):
        change, _ = delta(values[i], values[-1], rules is None or rules[i] == rules[-1])
        cells += f"<td>{_cell_delta(change)}</td>"
    cls = f' class="{row_class}"' if row_class else ""
    return f"<tr{cls}><th>{label}</th>{cells}</tr>"


def trend(rows, channel="ch"):
    points = [(day, *score(items)) for day, items in rows]
    values = [v[1] for _, v, _ in points if v]
    if not values:
        return '<p class="sec-note">暂无可比较的得分</p>'
    min_v, max_v = min(values), max(values)
    pad = max(2.0, round((max_v - min_v) * 0.2, 1))
    low, high = max(0.0, min_v - pad), max_v + pad
    if high - low < 4:
        high = low + 4
    grad_id = f"trend-grad-{channel}"
    left, right, top, bottom = 54.0, 578.0, 26.0, 128.0
    span_x = right - left
    span_y = bottom - top

    parts = [
        f'<div class="trend-wrap"><svg class="trend-svg" viewBox="0 0 620 162" role="img" aria-label="历次诊断得分趋势">',
        f'<defs><linearGradient id="{grad_id}" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="#0f6e53" stop-opacity="0.22"/>'
        f'<stop offset="100%" stop-color="#0f6e53" stop-opacity="0.01"/>'
        f'</linearGradient></defs>',
    ]
    for frac in (0.0, 0.5, 1.0):
        y = top + span_y * frac
        tick = high - (high - low) * frac
        dash = ' stroke-dasharray="3 4"' if frac != 1.0 else ""
        parts.append(f'<line x1="{left}" y1="{y:.1f}" x2="{right}" y2="{y:.1f}" stroke="#dfe9e3"{dash}/>')
        parts.append(f'<text class="trend-axis" x="{left - 8}" y="{y + 4:.1f}">{tick:.0f}</text>')

    coords = []
    n = len(points)
    for i, (day, value, rule) in enumerate(points):
        if not value:
            coords.append(None)
            continue
        x = left + (span_x * i / (n - 1) if n > 1 else span_x / 2)
        y = bottom - (value[1] - low) * span_y / (high - low)
        coords.append((x, y, day, value, rule, i))

    # Build contiguous rule-compatible segments for area fill + stroke
    segments, current_seg = [], []
    for pt in coords:
        if pt is None:
            if current_seg:
                segments.append(current_seg)
                current_seg = []
            continue
        if current_seg and current_seg[-1][4] != pt[4]:
            segments.append(current_seg)
            current_seg = [pt]
        else:
            current_seg.append(pt)
    if current_seg:
        segments.append(current_seg)

    for seg in segments:
        if len(seg) >= 2:
            line_d = " ".join(
                f"{'M' if idx == 0 else 'L'}{p[0]:.1f} {p[1]:.1f}"
                for idx, p in enumerate(seg)
            )
            area_d = f"{line_d} L{seg[-1][0]:.1f} {bottom:.1f} L{seg[0][0]:.1f} {bottom:.1f} Z"
            parts.append(f'<path d="{area_d}" fill="url(#{grad_id})"/>')
            parts.append(f'<path d="{line_d}" fill="none" stroke="#0f6e53" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/>')

    step = 1 if n <= 7 else max(2, (n - 1) // 5)
    for pt in coords:
        if pt is None:
            continue
        x, y, day, value, _, i = pt
        is_latest = i == n - 1
        if is_latest:
            parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="9.5" fill="#0f6e53" fill-opacity="0.16"/>')
        r = 5.5 if is_latest else 4.5
        parts.append(
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="#0f6e53" stroke="#ffffff" stroke-width="2">'
            f'<title>{day} · {show(value)}</title></circle>'
        )
        show_label = n <= 7 or i in (0, n - 1) or (i % step == 0 and n - 1 - i >= step * 0.6)
        if show_label:
            val_cls = "trend-val is-latest" if is_latest else "trend-val"
            parts.append(f'<text class="{val_cls}" x="{x:.1f}" y="{max(14.0, y - 11):.1f}">{value[1]:g}</text>')
            parts.append(f'<text class="trend-date" x="{x:.1f}" y="149">{day[5:]}</text>')
    return "".join(parts) + "</svg></div>"


def details(group, snapshots, dates, changes):
    parts = []
    for key, item in snapshots[-1].items():
        if item["group"] != group:
            continue
        versions = [s.get(key, {}) for s in snapshots]
        scores = [metric("得分", v.get("score"), "分", 1) for v in versions]
        rules = [v.get("rule") for v in versions]
        rows = [line("诊断得分", scores, rules)] if any(scores) else []
        name = escape(item["name"])
        score_state = None
        if any(scores):
            change, score_state = delta(scores[-2], scores[-1], rules[-2] == rules[-1])
            changes["scores"].append(score_state)
            if score_state:
                changes["breakdown"].append(
                    (abs(scores[-1][1] - scores[-2][1]), f'<span class="score-chip">{name} {change}</span>')
                )
        metric_changed = False
        labels = dict.fromkeys(k for v in versions[::-1] for k in v.get("metrics", {}))
        for label in labels:
            values = [v.get("metrics", {}).get(label) for v in versions]
            if not any(values):
                continue
            rows.append(line(escape(label), values))
            change, state = delta(values[-2], values[-1])
            if state:
                metric_changed = True
            if state and not any(x in label for x in (" · 流失", " · 房费", " · RevPAR", " · 出租率", " · 间夜")):
                priority = 0 if any(t in label for t in ("评分", "转化率", "ROI", "低效房型占比", "订单数", "未回复")) else 1
                text = (
                    f'<li class="hl-item"><div class="hl-main">'
                    f'<div class="hl-name">{name} · {escape(label)}</div>'
                    f'<div class="hl-vals">{show(values[-2])}<span class="arrow">→</span><strong>{show(values[-1])}</strong></div>'
                    f'</div>{change}</li>'
                )
                changes[state].append((priority, text))
        diff_html = delta(scores[-2], scores[-1], rules[-2] == rules[-1])[0]
        if score_state == 1:
            row_state = "up"
        elif score_state == -1:
            row_state = "down"
        elif metric_changed:
            row_state = "changed"
        else:
            row_state = "flat"
        dot_cls = "up" if row_state == "up" else "down" if row_state == "down" else ""
        if scores[-1]:
            right = f'<span class="sum-score">{show(scores[-1])}</span>{_cell_delta(diff_html)}'
        else:
            right = '<span class="sec-note">查看指标</span>'
        body = table(dates, rows) if rows else '<p class="sec-note">暂无可对比的指标</p>'
        parts.append(
            f'<details class="item-row" data-state="{row_state}">'
            f'<summary><span class="sum-left"><span class="sum-chevron">▸</span>'
            f'<span class="state-dot {dot_cls}"></span><span>{name}</span></span>'
            f'<span class="sum-right">{right}</span></summary>'
            f'<div class="item-body">{body}</div></details>'
        )
    return "".join(parts)


def channel_page(channel, history):
    selected = history if len(history) == 2 else [history[0], *history[-2:]]
    dates, snapshots = zip(*selected)
    totals, rules = zip(*(score(s) for s in snapshots))
    changes = {"breakdown": [], 1: [], -1: [], "scores": []}
    groups, cards = [], []
    comparison = "较上次" if len(dates) == 3 else "较首次"
    for group, title in enumerate(TITLES):
        anchor = f"{channel}-g{group+1}"
        heading = f"G{group+1}　{title}"
        vals, versions = zip(*(score(s, group) for s in snapshots))
        content = details(group, snapshots, dates, changes)
        grp_diff, _ = delta(vals[-2], vals[-1], versions[-2] == versions[-1])
        grp_badge = (
            f'<span class="group-badge">本次 <strong>{show(vals[-1])}</strong> {_cell_delta(grp_diff)}</span>'
            if vals[-1] else ""
        )
        cards.append(
            f'<section id="{anchor}" class="cmp-card group-card">'
            f'<div class="sec-head"><h3>{heading}</h3>{grp_badge}</div>'
            f'{content or "<p class=sec-note>暂无独立指标</p>"}</section>'
        )
        groups.append(line(f'<a href="#{anchor}">{heading}</a>', vals, versions))
    groups.append(line("综合得分", totals, rules, row_class="total-row"))

    cards_top = []
    for state, title, box_cls, icon in (
        (1, "改善的指标", "is-up", "▲"),
        (-1, "需关注的指标", "is-down", "▼"),
    ):
        unique = {}
        for _, text in sorted(changes[state], key=lambda x: x[0]):
            unique.setdefault(text.split(" · ")[0], text)
        lis = "".join(list(unique.values())[:4]) or '<li class="hl-empty">暂无明显变化</li>'
        cards_top.append(f'<div class="hl-box {box_cls}"><h3><span>{icon}</span>{title}</h3><ul class="hl-list">{lis}</ul></div>')

    counts = changes["scores"]
    chips = "".join(chip for _, chip in sorted(changes["breakdown"], reverse=True))
    breakdown = f'<div class="chip-list">{chips}</div>' if chips else ""

    benchmarks = [
        f'<div class="bench-box"><div class="bench-label"><span>首次</span><span>{dates[0][5:]}</span></div>'
        f'<div class="bench-val">{show(totals[0])}</div></div>'
    ]
    if len(dates) == 3:
        benchmarks.append(
            f'<div class="bench-box"><div class="bench-label"><span>上次</span><span>{dates[1][5:]}</span></div>'
            f'<div class="bench-val">{show(totals[1])}</div></div>'
        )
    delta_rows = [
        f'<div class="hero-delta-row"><span>{comparison}（{dates[-2][5:]}）</span>'
        f'{_cell_delta(delta(totals[-2], totals[-1], rules[-2] == rules[-1])[0])}</div>'
    ]
    if len(dates) == 3:
        delta_rows.append(
            f'<div class="hero-delta-row"><span>较首次（{dates[0][5:]}）</span>'
            f'{_cell_delta(delta(totals[0], totals[-1], rules[0] == rules[-1])[0])}</div>'
        )

    return f'''<section class="cmp-card hero">
    <div class="hero-score">
      <div>
        <div class="hero-eyebrow">本次综合得分 · {dates[-1]}</div>
        <div class="hero-total">{show(totals[-1])}</div>
        <div class="hero-benchmarks">{"".join(benchmarks)}</div>
      </div>
      <div class="hero-deltas">{"".join(delta_rows)}</div>
    </div>
    <div class="hero-trend">
      <div class="sec-head"><h3>历次诊断得分趋势</h3><span class="sec-note">共 {len(history)} 个诊断日</span></div>
      {trend(history, channel)}
    </div>
    </section>
    <section class="cmp-card">
      <div class="sec-head"><h2>得分变化</h2><span class="sec-note">{comparison} · 仅统计可比评分项</span></div>
      <div class="counts-grid">
        <div class="count-card is-up"><span>▲ 涨分项目</span><strong>{counts.count(1)}</strong></div>
        <div class="count-card is-down"><span>▼ 降分项目</span><strong>{counts.count(-1)}</strong></div>
        <div class="count-card is-flat"><span>— 持平项目</span><strong>{counts.count(0)}</strong></div>
      </div>
      {breakdown}
      <div class="highlights">{"".join(cards_top)}</div>
    </section>
    <section class="cmp-card">
      <div class="sec-head"><h2>板块对比</h2><span class="sec-note">点击板块名称快速定位明细</span></div>
      {table(dates, groups)}
      <p class="footnote">— 表示未计分或缺少数据。评分规则或计分项变化时，保留原分数，不计算分差，趋势线断开。</p>
    </section>
    <div class="detail-toolbar">
      <div><h2>各项表现明细</h2><span class="sec-note">点击条目展开历史指标对照</span></div>
      <div class="detail-actions">
        <div class="filter-group" role="group" aria-label="筛选诊断项">
          <button type="button" class="filter-btn" data-filter="all" aria-pressed="true">全部</button>
          <button type="button" class="filter-btn" data-filter="changed" aria-pressed="false">仅看有变化</button>
          <button type="button" class="filter-btn" data-filter="down" aria-pressed="false">仅看降分</button>
        </div>
        <button type="button" class="toggle-all-btn" data-toggle="expand">全部展开</button>
      </div>
    </div>
    <div class="detail-groups">{"".join(cards)}<p class="filter-empty" hidden>当前筛选条件下没有匹配的项目。</p></div>'''


def render(result, data):
    tabs, panels = [], []
    for channel, rows in data.items():
        tabs.append(
            f'<button type="button" data-view="{channel}">{NAMES[channel]}'
            f'<span class="tab-count">{len(rows)} 次</span></button>'
        )
        panels.append(f'<div id="{channel}" class="panel">{channel_page(channel, rows)}</div>')
    name = escape(str(result.get("hotel_name") or result["hotel_id"]))
    return f"""<!doctype html><html lang="zh-CN"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{name} · 经营改善对比</title>
<style>{STYLE}</style><body><main>
<header class="cmp-header">
  <div>
    <div class="cmp-meta-row">
      <span class="cmp-hotel-badge">{name}</span>
      <span class="cmp-period">统计周期 {escape(result['period_start'])} 至 {escape(result['period_end'])}</span>
    </div>
    <h1>经营改善对比</h1>
    <p class="cmp-subtitle">同口径对比历次诊断得分与核心经营指标变化</p>
  </div>
  <a id="back" class="cmp-back" href="report.html">返回诊断报告 ↗</a>
</header>
<nav class="cmp-tabs" role="tablist" aria-label="对比渠道">{''.join(tabs)}</nav>
{''.join(panels)}
</main>
<script>
const tabs=[...document.querySelectorAll('button[data-view]')];
function select(key){{
  tabs.forEach(t=>{{
    t.setAttribute('aria-pressed',t.dataset.view===key);
    document.getElementById(t.dataset.view).hidden=t.dataset.view!==key;
  }});
  document.getElementById('back').href='report.html?channel='+key;
}}
for(const t of tabs)t.onclick=()=>{{select(t.dataset.view);history.replaceState(null,'','?channel='+t.dataset.view);}};
for(const panel of document.querySelectorAll('.panel')){{
  const filterBtns=[...panel.querySelectorAll('.filter-btn')];
  const toggleBtn=panel.querySelector('.toggle-all-btn');
  const groups=[...panel.querySelectorAll('.group-card')];
  const empty=panel.querySelector('.filter-empty');
  function applyFilter(mode){{
    filterBtns.forEach(b=>b.setAttribute('aria-pressed',b.dataset.filter===mode));
    let visibleItems=0;
    for(const g of groups){{
      let groupVisible=0;
      for(const d of g.querySelectorAll('details.item-row')){{
        const st=d.dataset.state;
        const show=mode==='all'||(mode==='down'?st==='down':st!=='flat');
        d.hidden=!show;
        if(show){{groupVisible++;visibleItems++;}}
      }}
      g.hidden=mode!=='all'&&groupVisible===0;
    }}
    if(empty)empty.hidden=mode==='all'||visibleItems>0;
  }}
  filterBtns.forEach(b=>b.onclick=()=>applyFilter(b.dataset.filter));
  if(toggleBtn){{
    toggleBtn.onclick=()=>{{
      const expand=toggleBtn.dataset.toggle==='expand';
      for(const d of panel.querySelectorAll('details.item-row')){{if(!d.hidden)d.open=expand;}}
      toggleBtn.dataset.toggle=expand?'collapse':'expand';
      toggleBtn.textContent=expand?'全部收起':'全部展开';
    }};
  }}
}}
const key=location.hash.slice(1).split('-')[0]||new URLSearchParams(location.search).get('channel');
select(tabs.some(t=>t.dataset.view===key)?key:tabs[0].dataset.view);
</script></body></html>"""
