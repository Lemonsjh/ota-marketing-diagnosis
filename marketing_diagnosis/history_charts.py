"""Pure offline inline-SVG charts for diagnosis history comparisons."""
from __future__ import annotations

import re
from html import escape

DASH = "—"
_GOOD_STATES = frozenset({"已开通", "已报名", "已参与", "已参加", "已上传", "已配置", "已达标", "正常展示"})
_BAD_STATES = frozenset({"未开通", "未报名", "未参与", "未参加", "未上传", "未配置", "未达标", "未展示"})
_SKIP_KPI_LABEL = re.compile(r"同行均值|竞争圈平均|排名|天数|有效.*天|样本|覆盖|^\d{4}-\d\d\s*·| · (?:流失|房费|RevPAR|出租率|间夜)")
_KPI_TIERS = (
    (0, "口碑评分", re.compile(r"评分")),
    (1, "转化效率", re.compile(r"转化率|点击率")),
    (2, "收益水平", re.compile(r"出租率|RevPAR|ADR|房费")),
    (3, "流量与订单", re.compile(r"订单|曝光|访客|浏览|间夜|份额")),
    (4, "推广与服务", re.compile(r"ROI|回复率|未回复|HOS|PSI|信息分|排名|低效房型占比")),
)


def _metric_num(val):
    return val[1] if val and val[1] is not None else None


def _tone_for_series(valid_points, direction):
    if len(valid_points) < 2 or not direction:
        return "neutral", "#527066"
    diff = round(valid_points[-1][1][1] - valid_points[-2][1][1], 4)
    if not diff:
        diff = round(valid_points[-1][1][1] - valid_points[0][1][1], 4)
    if not diff:
        return "neutral", "#527066"
    sign = direction * (1 if diff > 0 else -1)
    if sign > 0:
        return "up", "#0d6e47"
    if sign < 0:
        return "down", "#b53422"
    return "neutral", "#527066"


def sparkline_svg(series, *, width=220, height=48, compact=False, uid="sp", color_override=None):
    """Render an inline SVG sparkline across all available dated points."""
    valid = [(idx, day, val) for idx, (day, val) in enumerate(series) if _metric_num(val) is not None]
    if len(valid) < 2:
        return ""
    sample = valid[-1][2]
    direction = sample[3]
    invert_y = sample[2] == "名"
    _, color = _tone_for_series([(d, v) for _, d, v in valid], direction)
    if color_override:
        color = color_override
    nums = [v[1] for _, _, v in valid]
    lo, hi = min(nums), max(nums)
    # Prevent tiny relative fluctuations (e.g. 4.3 -> 4.4) from exaggerating into full-height cliffs
    if not compact and hi > lo:
        mid = (hi + lo) / 2.0
        min_span = abs(mid) * 0.12 if sample[2] != "%" else max(1.5, abs(mid) * 0.12)
        if (hi - lo) < min_span:
            half = min_span / 2.0
            lo, hi = mid - half, mid + half
    pad_x = 5.0 if compact else 14.0
    pad_y = 4.0 if compact else 8.0
    span_x = width - pad_x * 2
    span_y = height - pad_y * 2
    total_slots = max(1, len(series) - 1)

    pts = []
    for idx, day, val in valid:
        x = pad_x + span_x * (idx / total_slots)
        if hi == lo:
            y = height / 2.0
        else:
            ratio = (val[1] - lo) / (hi - lo)
            if invert_y:
                ratio = 1.0 - ratio
            y = pad_y + span_y * (1.0 - ratio)
        pts.append((x, y, day, val))

    line_d = " ".join(
        f"{'M' if i == 0 or valid[i][0] != valid[i-1][0] + 1 else 'L'}{p[0]:.1f} {p[1]:.1f}"
        for i, p in enumerate(pts)
    )
    cls = "mini-spark" if compact else "kpi-spark"
    stroke_w = "1.8" if compact else "2.2"
    parts = [f'<svg class="{cls}" viewBox="0 0 {width} {height}" role="img" aria-label="趋势图">']
    if not compact and len(valid) == len(series):
        gid = f"spg-{uid}"
        area_d = f"{line_d} L{pts[-1][0]:.1f} {height - 2:.1f} L{pts[0][0]:.1f} {height - 2:.1f} Z"
        parts.append(
            f'<defs><linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1">'
            f'<stop offset="0%" stop-color="{color}" stop-opacity="0.22"/>'
            f'<stop offset="100%" stop-color="{color}" stop-opacity="0.01"/>'
            f'</linearGradient></defs>'
            f'<path d="{area_d}" fill="url(#{gid})"/>'
        )
    parts.append(
        f'<path d="{line_d}" fill="none" stroke="{color}" stroke-width="{stroke_w}" '
        f'stroke-linecap="round" stroke-linejoin="round"/>'
    )
    if compact and len(valid) == len(series):
        lx, ly, lday, lval = pts[-1]
        parts.append(f'<circle cx="{lx:.1f}" cy="{ly:.1f}" r="2.6" fill="{color}"><title>{escape(lday)} · {escape(lval[0])}</title></circle>')
    else:
        for i, (x, y, day, val) in enumerate(pts):
            is_last = i == len(pts) - 1
            r = 3.8 if is_last else 2.4
            stroke = ' stroke="#ffffff" stroke-width="1.5"' if is_last else ""
            parts.append(
                f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{color}"{stroke}>'
                f'<title>{escape(day)} · {escape(val[0])}</title></circle>'
            )
    return "".join(parts) + "</svg>"


def state_timeline_html(values, dates):
    """Render compact visual status dots for binary/state indicators (已开通/未开通)."""
    if not any(v and v[0] in (_GOOD_STATES | _BAD_STATES) for v in values):
        return ""
    nodes = []
    for day, v in zip(dates, values):
        if not v:
            cls, title = "is-missing", f"{day} · {DASH}"
        elif v[0] in _GOOD_STATES:
            cls, title = "is-good", f"{day} · {v[0]}"
        elif v[0] in _BAD_STATES:
            cls, title = "is-bad", f"{day} · {v[0]}"
        else:
            cls, title = "is-missing", f"{day} · {v[0]}"
        nodes.append(f'<span class="st-dot {cls}" title="{escape(title)}"></span>')
    return '<span class="state-track" aria-hidden="true">' + '<span class="st-line"></span>'.join(nodes) + "</span>"


def kpi_wall_html(channel, history, selected_dates, selected_snapshots, delta_fn, show_fn):
    """Build a visual KPI Sparkline Card grid for the top business indicators."""
    candidates = []
    latest_snap = selected_snapshots[-1]
    prev_snap = selected_snapshots[-2]
    first_snap = selected_snapshots[0]

    for item_key, item in latest_snap.items():
        item_name = str(item.get("name") or item_key)
        metrics = item.get("metrics") or {}
        for label, current_val in metrics.items():
            if not current_val or _metric_num(current_val) is None:
                continue
            if current_val[0] in (_GOOD_STATES | _BAD_STATES):
                continue
            if channel == "ctrip" and item_key == "3" and label in {
                "列表曝光 / 访客规模", "曝光到详情转化", "详情到订单页转化", "订单页到提交转化", "竞争圈排名表现"
            }:
                continue
            if _SKIP_KPI_LABEL.search(label):
                continue
            tier = None
            for idx, _, pattern in _KPI_TIERS:
                if pattern.search(label):
                    tier = idx
                    break
            if tier is None:
                continue
            series = [
                (day, (snap.get(item_key, {}).get("metrics") or {}).get(label))
                for day, snap in history
            ]
            valid_count = sum(1 for _, v in series if _metric_num(v) is not None)
            if valid_count < 2:
                continue
            prev_val = (prev_snap.get(item_key, {}).get("metrics") or {}).get(label)
            first_val = (first_snap.get(item_key, {}).get("metrics") or {}).get(label)
            chg_html, state = delta_fn(prev_val, current_val)
            changed_bonus = 0 if state in (1, -1) else 1
            candidates.append((
                changed_bonus, tier, item_key, item_name, label,
                current_val, prev_val, first_val, chg_html, state, series,
            ))

    if not candidates:
        return ""

    # Pick diverse KPIs (avoid duplicates of the same label / item) up to 8 cards
    candidates.sort(key=lambda x: (x[0], x[1], x[2], x[4]))
    by_item = {}
    for candidate in candidates:
        by_item.setdefault(candidate[2], []).append(candidate)
    chosen = [items[i] for i in range(8) for items in by_item.values() if len(items) > i][:8]

    cards = []
    is_three = len(selected_dates) == 3
    comparison = "较上次" if is_three else "较首次"
    for idx, (_, _, _, item_name, label, curr, prev, first, chg_html, state, series) in enumerate(chosen):
        first_chg_html, first_state = delta_fn(first, curr)
        mixed = is_three and state == 1 and first_state == -1
        if mixed:
            tone = "is-mixed"
            spark_color = "#b06a14"
        elif state == 1:
            tone = "is-up"
            spark_color = "#0d6e47"
        elif state == -1:
            tone = "is-down"
            spark_color = "#b53422"
        else:
            tone = ""
            spark_color = "#527066"
        spark = sparkline_svg(series, width=240, height=44, compact=False, uid=f"{channel}-{idx}", color_override=spark_color)
        generic_labels = ("近30天订单", "成交金额", "预订订单金额（元）", "推广订单", "订单数")
        short_item = item_name.split("·")[-1].strip() if "·" in item_name else item_name
        title = f"{short_item} · {label}" if label in generic_labels and short_item not in label else label
        hint = '<span class="kpi-hint">越低越好</span>' if curr[3] == -1 else ""
        delta_cell = f'<span class="delta-dash">{DASH}</span>' if chg_html == DASH else chg_html
        first_delta_cell = f'<span class="delta-dash">{DASH}</span>' if first_chg_html == DASH else first_chg_html
        if is_three:
            stages = (
                f'<div class="kpi-stages">'
                f'<div class="kpi-st"><span class="kpi-st-k">首次 {escape(selected_dates[0][5:])}</span><span class="kpi-st-v">{show_fn(first)}</span></div>'
                f'<div class="kpi-st"><span class="kpi-st-k">上次 {escape(selected_dates[1][5:])}</span><span class="kpi-st-v">{show_fn(prev)}</span></div>'
                f'<div class="kpi-st is-curr"><span class="kpi-st-k">本次 {escape(selected_dates[2][5:])}</span><span class="kpi-st-v">{show_fn(curr)}</span></div>'
                f'</div>'
                f'<div class="kpi-vs-first"><span>较首次</span>{first_delta_cell}</div>'
            )
        else:
            stages = (
                f'<div class="kpi-stages is-two">'
                f'<div class="kpi-st"><span class="kpi-st-k">首次 {escape(selected_dates[0][5:])}</span><span class="kpi-st-v">{show_fn(first)}</span></div>'
                f'<div class="kpi-st is-curr"><span class="kpi-st-k">本次 {escape(selected_dates[1][5:])}</span><span class="kpi-st-v">{show_fn(curr)}</span></div>'
                f'</div>'
            )
        cards.append(
            f'<div class="kpi-card {tone}">'
            f'<div class="kpi-head"><span class="kpi-title" title="{escape(item_name)} · {escape(label)}">{escape(title)}</span>{hint}</div>'
            f'<div class="kpi-main"><span class="kpi-val">{show_fn(curr)}</span><div class="kpi-badge-wrap"><span class="kpi-cmp-lbl">{comparison}</span>{delta_cell}</div></div>'
            f'<div class="kpi-chart">{spark}</div>'
            f'{stages}'
            f'</div>'
        )
    return (
        f'<section class="cmp-card">'
        f'<div class="sec-head"><h2>核心经营指标走势</h2>'
        f'<span class="sec-note">节点从左到右对应首次 → {"上次 → " if is_three else ""}本次</span></div>'
        f'<div class="kpi-grid">{"".join(cards)}</div>'
        f'</section>'
    )


def diverging_bars_html(breakdown_rows, delta_fn, metric_fn):
    """Render a centered diverging bar chart of score movements (right=up, left=down)."""
    if not breakdown_rows:
        return ""
    items = []
    for link_html, old_val, new_val in breakdown_rows:
        signed_diff = round(new_val - old_val, 2)
        if not signed_diff:
            continue
        chg_html = delta_fn(metric_fn("得分", old_val, "分", 1), metric_fn("得分", new_val, "分", 1))[0]
        items.append((abs(signed_diff), signed_diff, link_html, chg_html))
    if not items:
        return ""
    ordered = sorted(items, key=lambda item: (-item[0], -item[1]))
    max_abs = max(item[0] for item in ordered) or 1.0
    rows = []
    for abs_diff, signed_diff, link_html, chg_html in ordered:
        pct = round(abs_diff / max_abs * 100.0, 2)
        if signed_diff > 0:
            left_bar = ""
            right_bar = f'<span class="div-bar is-up" style="width:{pct}%"></span>'
        else:
            left_bar = f'<span class="div-bar is-down" style="width:{pct}%"></span>'
            right_bar = ""
        rows.append(
            f'<div class="div-row">'
            f'<div class="div-name">{link_html}</div>'
            f'<div class="div-track">'
            f'<div class="div-side is-left">{left_bar}</div>'
            f'<div class="div-axis"></div>'
            f'<div class="div-side is-right">{right_bar}</div>'
            f'</div>'
            f'<div class="div-delta">{chg_html}</div>'
            f'</div>'
        )
    return (
        '<div class="div-chart" role="region" aria-label="得分变动归因图">'
        '<div class="div-legend"><span>◀ 降分拖累项</span><span>涨分贡献项 ▶</span></div>'
        + "".join(rows)
        + "</div>"
    )


def group_bars_html(group_entries, dates, delta_fn, show_fn):
    """Render a visual grouped horizontal bar chart comparing G1..G8 scores across snapshots."""
    scored_groups = [entry for entry in group_entries if any(_metric_num(v) is not None for v in entry[2])]
    if not scored_groups:
        return ""
    all_nums = [_metric_num(v) for _, _, vals, _ in scored_groups for v in vals if _metric_num(v) is not None]
    max_val = max(all_nums) if all_nums else 1.0
    if max_val <= 0:
        max_val = 1.0

    is_three = len(dates) == 3
    labels = ("首次", "上次", "本次") if is_three else ("首次", "本次")
    bar_classes = ("bar-first", "bar-prev", "bar-curr") if is_three else ("bar-first", "bar-curr")
    legend = "".join(
        f'<span class="gb-leg-item"><i class="gb-swatch {cls}"></i>{lbl}（{escape(day[5:])}）</span>'
        for cls, lbl, day in zip(bar_classes, labels, dates)
    )

    rows = []
    for anchor, heading, vals, versions in scored_groups:
        bars = []
        for cls, lbl, val in zip(bar_classes, labels, vals):
            num = _metric_num(val)
            if num is None:
                bars.append(f'<div class="gb-line"><span class="gb-empty">{lbl} {DASH}</span></div>')
            else:
                pct = round(num / max_val * 100.0, 2) if num > 0 else 0.0
                bars.append(
                    f'<div class="gb-line" title="{escape(heading)} · {lbl} {show_fn(val)}">'
                    f'<span class="gb-fill {cls}" style="width:{pct}%"></span>'
                    f'<span class="gb-num">{num:g}分</span></div>'
                )
        d_prev, _ = delta_fn(vals[-2], vals[-1], versions[-2] == versions[-1])
        d_prev_html = f'<span class="delta-dash">{DASH}</span>' if d_prev == DASH else d_prev
        if is_three:
            d_first, _ = delta_fn(vals[0], vals[-1], versions[0] == versions[-1])
            d_first_html = f'<span class="delta-dash">{DASH}</span>' if d_first == DASH else d_first
            deltas = (
                f'<div class="gb-deltas">'
                f'<div><small>较上次</small>{d_prev_html}</div>'
                f'<div><small>较首次</small>{d_first_html}</div>'
                f'</div>'
            )
        else:
            deltas = f'<div class="gb-deltas"><div><small>较首次</small>{d_prev_html}</div></div>'

        rows.append(
            f'<div class="gb-row">'
            f'<a class="gb-title" href="#{escape(anchor)}">{escape(heading)}</a>'
            f'<div class="gb-bars">{"".join(bars)}</div>'
            f'{deltas}'
            f'</div>'
        )
    return (
        '<div class="gb-chart" role="region" aria-label="八大板块得分条形对比">'
        f'<div class="gb-legend">{legend}</div>'
        + "".join(rows)
        + "</div>"
    )
