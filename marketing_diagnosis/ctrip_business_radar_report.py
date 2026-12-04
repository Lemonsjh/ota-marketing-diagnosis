"""Render the Ctrip business radar in the diagnosis report."""
from __future__ import annotations

from html import escape
from math import cos, pi, sin
from typing import Any

TITLE = "当日综合经营表现"
FACTORS = (
    ("info_score", "信息分"),
    ("friendliness_score", "友好度"),
    ("quality_score", "品质度"),
    ("popularity_score", "欢迎度"),
    ("service_fee_score", "服务费"),
)
GRADES = (
    ("same_city", "同城市"),
    ("same_city_star", "同城市星级"),
    ("same_business_circle", "同商圈"),
    ("similar_hotel", "同类酒店"),
)
SCALE = 5
CENTER = (230, 161)
RADIUS = 111

STYLE = """<style id='CTRIP_BUSINESS_RADAR_STYLE'>
.ct-business-radar .radar-date{font-variant-numeric:tabular-nums;white-space:nowrap}
.ct-business-radar .radar-layout{
  display:grid;grid-template-columns:minmax(0,1.2fr) minmax(0,1fr);
  gap:clamp(12px,2vw,28px);align-items:stretch
}
.ct-business-radar .radar-plot{
  margin:0;padding:6px 8px 10px;background:#f7fbf8;border:1px solid #dbe7df;
  border-radius:12px;text-align:center
}
.ct-business-radar .radar-plot svg{display:block;width:100%;max-width:440px;height:auto;margin:auto}
.ct-business-radar .radar-plot figcaption{font-size:.82rem;color:#536a61}
.ct-business-radar .radar-grid,.ct-business-radar .radar-axis{fill:none;stroke:#c9d9d1;stroke-width:1}
.ct-business-radar .radar-axis{stroke-dasharray:4 4}
.ct-business-radar .radar-series{fill:#168463;fill-opacity:.14;stroke:#0a7659;stroke-width:2.6;stroke-linejoin:round}
.ct-business-radar .radar-segment{stroke:#0a7659;stroke-width:2.6;stroke-linecap:round}
.ct-business-radar .radar-dot{fill:#08785a;stroke:#fff;stroke-width:2}
.ct-business-radar .radar-axis-label{fill:#294d3f;font-size:17px;font-weight:650}
.ct-business-radar .radar-detail{display:grid;gap:20px;align-content:center}
.ct-business-radar .radar-detail h4{margin:0 0 8px;color:#1a3d32;font-size:1rem}
.ct-business-radar dl{margin:0}
.ct-business-radar dd{margin:0;color:#173e31;font-variant-numeric:tabular-nums}
.ct-business-radar .radar-factors>div{
  display:flex;justify-content:space-between;gap:12px;padding:7px 2px;border-bottom:1px solid #dfe8e2
}
.ct-business-radar .radar-factors dd{font-weight:700}
.ct-business-radar .radar-factors dd.radar-missing{color:#64756e;font-weight:400}
.ct-business-radar .radar-grades{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px}
.ct-business-radar .radar-grades>div{padding:8px 10px;background:#edf5ef;border-radius:8px}
.ct-business-radar .radar-grades dt{color:#536a61;font-size:.78rem}
.ct-business-radar .radar-grades dd{margin-top:3px;font-size:1.15rem;font-weight:700}
.ct-business-radar .radar-empty{margin:0;color:#536a61}
.ct-business-radar .radar-empty+.radar-detail{margin-top:14px}
@media screen and (max-width:820px){
  .ct-business-radar .radar-layout{grid-template-columns:1fr}
}
@media screen and (max-width:420px){
  .ct-business-radar .radar-grades{grid-template-columns:repeat(2,minmax(0,1fr))}
}
@media print{
  .ct-business-radar .radar-layout{break-inside:avoid;gap:12px}
  .ct-business-radar .radar-plot svg{max-width:265px}
  .ct-business-radar .radar-detail{gap:9px}
  .ct-business-radar .radar-factors>div,.ct-business-radar .radar-grades>div{padding:4px}
}
</style>"""


def _score(value: Any) -> float | None:
    if isinstance(value, bool):
        return None
    try:
        score = float(value)
    except (TypeError, ValueError, OverflowError):
        return None
    return score if 0 <= score <= SCALE else None


def _coordinates(index: int, scale: float) -> tuple[float, float]:
    angle = 2 * pi * index / len(FACTORS) - pi / 2
    return CENTER[0] + RADIUS * scale * cos(angle), CENTER[1] + RADIUS * scale * sin(angle)


def _point(point: tuple[float, float]) -> str:
    return f"{point[0]:.1f},{point[1]:.1f}"


def _line(css_class: str, start: tuple[float, float], end: tuple[float, float]) -> str:
    x1, y1 = start
    x2, y2 = end
    return f"<line class='{css_class}' x1='{x1:.1f}' y1='{y1:.1f}' x2='{x2:.1f}' y2='{y2:.1f}'/>"


def _value_label(value: float) -> str:
    text = f"{value:.2f}".rstrip("0")
    return text + "0" if text.endswith(".") else text


def _plot(values: list[float | None]) -> str:
    rings = "".join(
        "<polygon class='radar-grid' points='"
        + " ".join(_point(_coordinates(index, level / SCALE)) for index in range(len(FACTORS))) + "'/>"
        for level in range(1, SCALE + 1)
    )
    axes = "".join(_line("radar-axis", CENTER, _coordinates(index, 1)) for index in range(len(FACTORS)))
    labels = []
    for index, (_, label) in enumerate(FACTORS):
        x, y = _coordinates(index, 1.20)
        anchor = "middle" if not index else ("start" if index <= 2 else "end")
        labels.append(f"<text class='radar-axis-label' x='{x:.1f}' y='{y:.1f}' text-anchor='{anchor}'>{label}</text>")

    points = [_coordinates(index, value / SCALE) if value is not None else None for index, value in enumerate(values)]
    known_points = [point for point in points if point is not None]
    if len(known_points) == len(FACTORS):
        series = "<polygon class='radar-series' points='" + " ".join(map(_point, known_points)) + "'/>"
    else:
        series = "".join(
            _line("radar-segment", start, end)
            for start, end in zip(points, points[1:] + points[:1])
            if start is not None and end is not None
        )
    markers = "".join(
        f"<circle class='radar-dot' cx='{point[0]:.1f}' cy='{point[1]:.1f}' r='4.5'>"
        f"<title>{label} {_value_label(value)}</title></circle>"
        for (_, label), value, point in zip(FACTORS, values, points)
        if value is not None and point is not None
    )
    return (
        "<figure class='radar-plot'><svg viewBox='0 0 460 295' aria-hidden='true'>"
        f"{rings}{axes}{series}{markers}{''.join(labels)}</svg>"
        "<figcaption>各项满分 5 分</figcaption></figure>"
    )


def _factor_rows(values: list[float | None]) -> str:
    rows = "".join(
        f"<div><dt>{label}</dt><dd>{_value_label(value)}</dd></div>"
        if value is not None
        else f"<div><dt>{label}</dt><dd class='radar-missing' aria-label='暂无数据'>—</dd></div>"
        for (_, label), value in zip(FACTORS, values)
    )
    return f"<section><h4>各因子得分</h4><dl class='radar-factors'>{rows}</dl></section>"


def _grade_cards(grades: dict[str, Any]) -> str:
    rendered = []
    for key, label in GRADES:
        grade = str(grades.get(key) or "").strip()
        if grade and not grade.endswith("级"):
            grade += "级"
        rendered.append(f"<div><dt>{label}</dt><dd>{escape(grade) or '—'}</dd></div>")
    if not any(grades.get(key) for key, _ in GRADES):
        return ""
    return f"<section><h4>区域表现</h4><dl class='radar-grades'>{''.join(rendered)}</dl></section>"


def card(payload: dict[str, Any], anchor: str) -> str:
    factors = payload.get("factors") or {}
    grades = _grade_cards(payload.get("grades") or {})
    values = [_score(factors.get(key)) for key, _ in FACTORS]
    if any(value is not None for value in values):
        body = (
            f"<div class='radar-layout'>{_plot(values)}"
            f"<div class='radar-detail'>{_factor_rows(values)}{grades}</div></div>"
        )
    else:
        body = "<p class='radar-empty'>当日暂无经营雷达评分。</p>"
        if grades:
            body += f"<div class='radar-detail'>{grades}</div>"
    date = payload.get("business_date")
    period = (
        "<div class='card-tags'><div class='title-meta-item title-period radar-date'>"
        f"<small>经营日期</small><strong>{escape(str(date))}</strong></div></div>"
        if date else ""
    )
    return (
        f"<article class='diagnosis-card ct-business-radar' id='{escape(anchor, quote=True)}'>"
        f"<div class='card-top'><div class='rule-no'>06</div><div class='card-title'><h3>{TITLE}</h3></div>"
        f"{period}</div><div class='result-area'>{body}</div></article>"
    )
