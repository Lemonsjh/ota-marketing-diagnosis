"""Independent channel-by-channel comparison with no network requests."""
from html import escape
from .history_charts import (
    diverging_bars_html,
    group_bars_html,
    kpi_wall_html,
    sparkline_svg,
    state_timeline_html,
)
from .history_metrics import metric
from .history_script import SCRIPT
from .history_style import STYLE
from .history_trend import trend
from .report_groups import TITLES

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
    prefix = "↑ " if diff > 0 else "↓ "
    unit = new[2]
    if unit == "名":
        prefix = ""
        text = ("提升" if diff < 0 else "下降") + f"{abs(diff):g}名"
    elif not unit and new[0] in ("已开通", "已报名", "已参与", "已参加", "已上传", "已配置", "已达标",
                                  "未开通", "未报名", "未参与", "未参加", "未上传", "未配置", "未达标"):
        prefix = ""
        text = new[0]
    else:
        text = f"{diff:+g}" + (" 个百分点" if unit == "%" else unit)
    return f'<span class="delta-pill {tone}">{prefix}{escape(text)}</span>', direction or None


def _cell_delta(html):
    return f'<span class="delta-dash">{DASH}</span>' if html == DASH else html


def table(dates, rows, *, has_trend=False):
    headings = ["首次", "上次", "本次"] if len(dates) == 3 else ["首次", "本次"]
    head = "".join(
        f'<th class="{"col-current" if idx == len(dates) - 1 else ""}">{label}<small>{day}</small></th>'
        for idx, (label, day) in enumerate(zip(headings, dates))
    )
    if len(dates) == 3:
        head += "<th>较上次</th>"
    trend_th = '<th class="col-trend">走势</th>' if has_trend else ""
    return ('<div class="scroll"><table><thead><tr><th>指标</th>' + head
            + "<th>较首次</th>" + trend_th + "</tr></thead><tbody>" + "".join(rows) + "</tbody></table></div>")


def line(label, values, rules=None, *, row_class="", trend_cell=None):
    cells = "".join(
        f'<td class="{"col-current" if idx == len(values) - 1 else ""}">{show(v)}</td>'
        for idx, v in enumerate(values)
    )
    for i in reversed(range(len(values) - 1)):
        change, _ = delta(values[i], values[-1], rules is None or rules[i] == rules[-1])
        cells += f"<td>{_cell_delta(change)}</td>"
    if trend_cell is not None:
        cells += f'<td class="col-trend">{trend_cell or f"<span class=delta-dash>{DASH}</span>"}</td>'
    cls = f' class="{row_class}"' if row_class else ""
    return f"<tr{cls}><th>{label}</th>{cells}</tr>"


def score_changes(rows, previous):
    if not rows:
        return ""
    def row(name, old, new, cls=""):
        change = delta(metric("得分", old, "分", 1), metric("得分", new, "分", 1))[0]
        return (f'<tr class="{cls}"><th>{name}</th><td>{old:g}</td>'
                f'<td class="col-current">{new:g}</td><td>{change}</td></tr>')
    body = "".join(row(name, old, new) for name, old, new in sorted(rows, key=lambda r: -abs(r[2] - r[1])))
    body += row("变动项合计", sum(r[1] for r in rows), sum(r[2] for r in rows), "total-row")
    return (f'<div class="scroll moves"><table><thead><tr><th>变动项目</th><th>{previous}</th>'
            f'<th class="col-current">本次</th><th>分差</th></tr></thead><tbody>{body}</tbody></table></div>')


def _inline_visual(series, values, dates):
    state_html = state_timeline_html(values, dates)
    if state_html:
        return state_html
    return sparkline_svg(series, width=76, height=22, compact=True)


def details(group, snapshots, dates, changes, anchor, history):
    parts = []
    for key, item in snapshots[-1].items():
        if item["group"] != group:
            continue
        versions = [s.get(key, {}) for s in snapshots]
        scores = [metric("得分", v.get("score"), "分", 1) for v in versions]
        rules = [v.get("rule") for v in versions]
        score_series = [(day, metric("得分", snap[key].get("score"), "分", 1)
                         if key in snap and snap[key].get("rule") == rules[-1] else None)
                        for day, snap in history]
        rows = [
            line("诊断得分", scores, rules, trend_cell=sparkline_svg(score_series, width=76, height=22, compact=True))
        ] if any(scores) else []
        name = escape(item["name"])
        target = f"{anchor}-item-{len(parts)}"
        score_state = None
        if any(scores):
            _, score_state = delta(scores[-2], scores[-1], rules[-2] == rules[-1])
            changes["scores"].append(score_state)
            if score_state:
                changes["breakdown"].append((f'<a href="#{target}">{name}</a>', scores[-2][1], scores[-1][1]))
        metric_changed = scores[-2] != scores[-1]
        labels = dict.fromkeys(k for v in versions[::-1] for k in v.get("metrics", {}))
        for label in labels:
            values = [v.get("metrics", {}).get(label) for v in versions]
            if not any(values):
                continue
            metric_series = [
                (day, (snap.get(key, {}).get("metrics") or {}).get(label))
                for day, snap in history
            ]
            rows.append(line(escape(label), values, trend_cell=_inline_visual(metric_series, values, dates)))
            change, state = delta(values[-2], values[-1])
            if values[-2] != values[-1]:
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
        body = table(dates, rows, has_trend=True) if rows else '<p class="sec-note">暂无可对比的指标</p>'
        parts.append(
            f'<details id="{target}" class="item-row" data-state="{row_state}">'
            f'<summary><span class="sum-left"><span class="sum-chevron">▸</span>'
            f'<span class="state-dot {dot_cls}"></span><span>{name}</span></span>'
            f'<span class="sum-right">{right}</span></summary>'
            f'<div class="item-body">{body}</div></details>'
        )
    return "".join(parts)


def channel_page(channel, history):
    points = [(day, *score(items)) for day, items in history]
    selected = history if len(history) == 2 else [history[0], *history[-2:]]
    dates, snapshots = zip(*selected)
    totals, rules = zip(*(score(s) for s in snapshots))
    changes = {"breakdown": [], 1: [], -1: [], "scores": []}
    groups, group_entries, cards = [], [], []
    comparison = "较上次" if len(dates) == 3 else "较首次"
    for group, title in enumerate(TITLES):
        anchor = f"{channel}-g{group+1}"
        heading = f"G{group+1}　{title}"
        vals, versions = zip(*(score(s, group) for s in snapshots))
        content = details(group, snapshots, dates, changes, anchor, history)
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
        group_entries.append((anchor, heading, vals, versions))
        groups.append(line(f'<a href="#{anchor}">{heading}</a>', vals, versions))
    groups.append(line("综合得分", totals, rules, row_class="total-row"))

    kpi_section = kpi_wall_html(channel, history, dates, snapshots, delta, show)
    div_chart = diverging_bars_html(changes["breakdown"], delta, metric)
    breakdown = score_changes(changes["breakdown"], comparison[1:])
    gb_chart = group_bars_html(group_entries, dates, delta, show)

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
      {trend(points, channel)}{trend(points, channel, narrow=True)}
    </div>
    </section>
    {kpi_section}
    <section class="cmp-card">
      <div class="sec-head"><h2>得分变化归因</h2><span class="sec-note">{comparison} · 仅统计可比评分项</span></div>
      <div class="counts-grid">
        <div class="count-card is-up"><span>▲ 涨分项目</span><strong>{counts.count(1)}</strong></div>
        <div class="count-card is-down"><span>▼ 降分项目</span><strong>{counts.count(-1)}</strong></div>
        <div class="count-card is-flat"><span>— 持平项目</span><strong>{counts.count(0)}</strong></div>
      </div>
      {div_chart}
      {breakdown}
      <div class="highlights">{"".join(cards_top)}</div>
    </section>
    <section class="cmp-card">
      <div class="sec-head"><h2>板块对比</h2><span class="sec-note">条形图直观对比各期得分 · 点击板块定位明细</span></div>
      {gb_chart}
      {table(dates, groups)}
      <p class="footnote">— 表示未计分或缺少数据。评分规则或计分项变化时，保留原分数，不计算分差，趋势线断开。</p>
    </section>
    <div class="detail-toolbar">
      <div><h2>各项表现明细</h2><span class="sec-note">展开查看历次迷你走势与指标对照</span></div>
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
<style>{STYLE}</style><body>
<header class="cmp-header">
  <div class="cmp-wrap cmp-header-inner">
    <div>
      <div class="cmp-meta-row">
        <span class="cmp-hotel-badge">{name}</span>
        <span class="cmp-period">统计周期 {escape(result['period_start'])} 至 {escape(result['period_end'])}</span>
      </div>
      <h1>经营改善对比</h1>
      <p class="cmp-subtitle">同口径对比历次诊断得分与核心经营指标走势</p>
    </div>
    <a id="back" class="cmp-back" href="report.html">返回诊断报告 ↗</a>
  </div>
</header>
<main>
<nav class="cmp-tabs" role="tablist" aria-label="对比渠道">{''.join(tabs)}</nav>
{''.join(panels)}
</main>
<script>{SCRIPT}</script></body></html>"""
