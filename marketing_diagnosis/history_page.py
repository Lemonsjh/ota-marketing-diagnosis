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
        return '<small>口径变化</small>', None
    if old[2] != new[2]:
        return DASH, None
    if old[1] is None or new[1] is None:
        return ("持平", 0) if old[0] == new[0] else ("有变化", None)
    diff = round(new[1] - old[1], 2)
    if not diff:
        return ("持平", 0) if old[0] == new[0] else ("有变化", None)
    direction = new[3] * (1 if diff > 0 else -1)
    tone = {1: "up", -1: "down", 0: "neutral"}[direction]
    unit = new[2]
    if unit == "名":
        text = ("提升" if diff < 0 else "下降") + f"{abs(diff):g}名"
    elif not unit and new[0] in ("已开通", "已报名", "已参与", "已参加", "已上传", "已配置", "已达标",
                                  "未开通", "未报名", "未参与", "未参加", "未上传", "未配置", "未达标"):
        text = new[0]
    else:
        text = f"{diff:+g}" + (" 个百分点" if unit == "%" else unit)
    return f'<b class="{tone}">{escape(text)}</b>', direction or None


def table(dates, rows):
    headings = ["首次", "上次", "本次"] if len(dates) == 3 else ["首次", "本次"]
    head = "".join(f"<th>{label}<small>{day}</small></th>" for label, day in zip(headings, dates))
    if len(dates) == 3:
        head += "<th>较上次</th>"
    return ('<div class="scroll"><table><thead><tr><th>指标</th>' + head
            + "<th>较首次</th></tr></thead><tbody>" + "".join(rows) + "</tbody></table></div>")


def line(label, values, rules=None):
    cells = "".join(f"<td>{show(v)}</td>" for v in values)
    for i in reversed(range(len(values)-1)):
        change, _ = delta(values[i], values[-1], rules is None or rules[i] == rules[-1])
        cells += f"<td>{change}</td>"
    return f"<tr><th>{label}</th>{cells}</tr>"


def trend(rows):
    points = [(day, *score(items)) for day, items in rows]
    values = [v[1] for _, v, _ in points if v]
    if not values:
        return "<p>暂无可比较的得分</p>"
    low, high = min(values) - 2, max(values) + 2
    parts = ['<svg viewBox="0 0 620 160" role="img" aria-label="历次诊断得分趋势">']
    for y in (30, 75, 120):
        parts.append(f'<path d="M32 {y}H588" stroke="#e4ece8"/>')
    prev = None
    for i, (day, value, rule) in enumerate(points):
        if not value:
            prev = None
            continue
        x = 36 + 548 * i / (len(points)-1)
        y = 120 - (value[1]-low) * 90 / (high-low)
        if prev and prev[2] == rule:
            parts.append(f'<path d="M{prev[0]} {prev[1]}L{x} {y}" stroke="#08765c" stroke-width="3"/>')
        prev = (x, y, rule)
        parts.append(f'<circle cx="{x}" cy="{y}" r="5" fill="#08765c"><title>{day} · {show(value)}</title></circle>')
        if len(points) <= 7 or i in (0, len(points)-1):
            parts.append(f'<text x="{x}" y="{y-13}">{value[1]:g}</text><text x="{x}" y="149">{day[5:]}</text>')
    return "".join(parts) + "</svg>"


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
        if any(scores):
            change, state = delta(scores[-2], scores[-1], rules[-2] == rules[-1])
            changes["scores"].append(state)
            if state:
                changes["breakdown"].append((abs(scores[-1][1]-scores[-2][1]), f"{name} {change}"))
        labels = dict.fromkeys(k for v in versions[::-1] for k in v.get("metrics", {}))
        for label in labels:
            values = [v.get("metrics", {}).get(label) for v in versions]
            if not any(values):
                continue
            rows.append(line(escape(label), values))
            change, state = delta(values[-2], values[-1])
            if state and not any(x in label for x in (" · 流失", " · 房费", " · RevPAR", " · 出租率", " · 间夜")):
                priority = 0 if any(t in label for t in ("评分", "转化率", "ROI", "低效房型占比", "订单数", "未回复")) else 1
                text = f"<li>{name} · {escape(label)}<br>{show(values[-2])} → {show(values[-1])}　{change}</li>"
                changes[state].append((priority, text))
        diff = delta(scores[-2], scores[-1], rules[-2] == rules[-1])[0]
        info = f"{show(scores[-1])}　{diff}" if scores[-1] else "查看指标"
        body = table(dates, rows) if rows else "<p>暂无可对比的指标</p>"
        parts.append(f"<details><summary>{name}<span>{info}</span></summary>{body}</details>")
    return "".join(parts)


def channel_page(channel, history):
    selected = history if len(history) == 2 else [history[0], *history[-2:]]
    dates, snapshots = zip(*selected)
    totals, rules = zip(*(score(s) for s in snapshots))
    changes = {"breakdown": [], 1: [], -1: [], "scores": []}
    groups, cards = [], []
    for group, title in enumerate(TITLES):
        anchor = f"{channel}-g{group+1}"
        heading = f"G{group+1}　{title}"
        vals, versions = zip(*(score(s, group) for s in snapshots))
        content = details(group, snapshots, dates, changes)
        cards.append(f'<section id="{anchor}"><h3>{heading}</h3>{content or "<p>暂无独立指标</p>"}</section>')
        groups.append(line(f'<a href="#{anchor}">{heading}</a>', vals, versions))
    groups.append(line("综合得分", totals, rules))
    cards_top = []
    for state, title in ((1, "改善的指标"), (-1, "需关注的指标")):
        unique = {}
        for _, text in sorted(changes[state], key=lambda x: x[0]):
            unique.setdefault(text.split(" · ")[0], text)
        lis = "".join(list(unique.values())[:3]) or "<li>暂无明显变化</li>"
        cards_top.append(f'<div><h3>{title}</h3><ul>{lis}</ul></div>')
    counts = changes["scores"]
    breakdown = "　".join(label for _, label in sorted(changes["breakdown"], reverse=True))
    breakdown = f'<p class="breakdown">{breakdown}</p>' if breakdown else ""
    comparison = "较上次" if len(dates) == 3 else "较首次"
    extra = f'<p>较首次　{delta(totals[0],totals[-1],rules[0]==rules[-1])[0]}</p>' if len(dates) == 3 else ""
    return f'''<section class="hero"><div><h3>本次综合得分</h3><strong>{show(totals[-1])}</strong>
    <p>{comparison}　{delta(totals[-2],totals[-1],rules[-2]==rules[-1])[0]}</p>{extra}</div>
    <div><h3>历次诊断得分 <small>共 {len(history)} 个诊断日</small></h3>{trend(history)}</div></section>
    <section><h2>得分变化 <small>{comparison} · 仅统计可比评分项</small></h2>
    <div class="counts"><b class="up">{counts.count(1)} 项涨分</b><b class="down">{counts.count(-1)} 项降分</b>
    <b>{counts.count(0)} 项持平</b></div>{breakdown}<div class="highlights">{"".join(cards_top)}</div></section>
    <section><h2>板块对比</h2>{table(dates,groups)}
    <p>点击板块查看明细。— 表示未计分或缺少数据。评分规则或计分项变化时，保留原分数，不计算分差，趋势线断开。</p></section>
    <h2>各项表现 <small>展开查看历史指标</small></h2>{"".join(cards)}'''


def render(result, data):
    tabs, panels = [], []
    for channel, rows in data.items():
        tabs.append(f'<button data-view="{channel}">{NAMES[channel]}</button>')
        panels.append(f'<div id="{channel}" class="panel">{channel_page(channel, rows)}</div>')
    name = escape(str(result.get("hotel_name") or result["hotel_id"]))
    return f"""<!doctype html><html lang="zh-CN"><meta charset="utf-8">
    <meta name="viewport" content="width=device-width,initial-scale=1"><title>{name} · 经营改善对比</title>
    <style>{STYLE}</style><body><main><header><div>{name}<h1>经营改善对比</h1>
    本次统计周期　{escape(result['period_start'])} 至 {escape(result['period_end'])}</div>
    <a id="back" href="report.html">返回诊断报告 ↗</a></header>
    <nav>{''.join(tabs)}</nav>{''.join(panels)}</main>
    <script>
    const tabs=[...document.querySelectorAll('button[data-view]')];
    function select(key){{
      tabs.forEach(t=>{{
        t.setAttribute('aria-pressed',t.dataset.view===key);
        document.getElementById(t.dataset.view).hidden=t.dataset.view!==key;
      }});
      document.getElementById('back').href='report.html?channel='+key;
    }}
    for(const t of tabs)t.onclick=()=>{{select(t.dataset.view);history.replaceState(null,'','?channel='+t.dataset.view)}};
    const key=location.hash.slice(1).split('-')[0]||new URLSearchParams(location.search).get('channel');
    select(tabs.some(t=>t.dataset.view===key)?key:tabs[0].dataset.view);
    </script></body></html>"""
