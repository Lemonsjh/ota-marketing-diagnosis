from html import escape


def trend(points, channel="ch", narrow=False):
    values = [v[1] for _, v, _ in points if v]
    if not values:
        return '<p class="sec-note">暂无可比较的得分</p>'
    min_v, max_v = min(values), max(values)
    pad = max(2.0, round((max_v - min_v) * 0.2, 1))
    low, high = max(0.0, min_v - pad), max_v + pad
    if high - low < 4:
        high = low + 4
    grad_id = f"trend-grad-{channel}-{int(narrow)}"
    width = 320 if narrow else 620
    variant = "mobile" if narrow else "desktop"
    axis_x = 38.0 if narrow else 46.0
    grid_left = 44.0 if narrow else 54.0
    grid_right = width - (12.0 if narrow else 18.0)
    plot_left = 64.0 if narrow else 78.0
    plot_right = width - (26.0 if narrow else 38.0)
    top, bottom = 32.0, 124.0
    span_x = plot_right - plot_left
    span_y = bottom - top

    parts = [
        f'<div class="trend-wrap {variant}"><svg class="trend-svg" viewBox="0 0 {width} 162" role="img" aria-label="历次诊断得分趋势">',
        f'<defs><linearGradient id="{grad_id}" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="#0f6e53" stop-opacity="0.22"/>'
        f'<stop offset="100%" stop-color="#0f6e53" stop-opacity="0.01"/>'
        f'</linearGradient></defs>',
    ]
    for frac in (0.0, 0.5, 1.0):
        y = top + span_y * frac
        tick = round(high - (high - low) * frac, 1)
        tick_text = f"{tick:g}"
        dash = ' stroke-dasharray="3 4"' if frac != 1.0 else ""
        parts.append(f'<line x1="{grid_left}" y1="{y:.1f}" x2="{grid_right}" y2="{y:.1f}" stroke="#dfe9e3"{dash}/>')
        parts.append(f'<text class="trend-axis" x="{axis_x}" y="{y + 4:.1f}">{tick_text}</text>')

    coords = []
    n = len(points)
    for i, (day, value, rule) in enumerate(points):
        if not value:
            coords.append(None)
            continue
        x = plot_left + (span_x * i / (n - 1) if n > 1 else span_x / 2)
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
            f'<title>{day} · {escape(value[0])}</title></circle>'
        )
        show_label = n <= 7 or i in (0, n - 1) or (i % step == 0 and n - 1 - i >= step * 0.6)
        if narrow and n > 4:
            show_label = i in (0, (n - 1) // 2, n - 1)
        if show_label:
            val_cls = "trend-val is-latest" if is_latest else "trend-val"
            parts.append(f'<text class="{val_cls}" x="{x:.1f}" y="{max(15.0, y - 13):.1f}">{value[1]:g}</text>')
            parts.append(f'<text class="trend-date" x="{x:.1f}" y="149">{day[5:]}</text>')
    return "".join(parts) + "</svg></div>"
