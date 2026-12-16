import json
from marketing_diagnosis import report_history as history
from marketing_diagnosis.history_metrics import metric
from marketing_diagnosis.history_page import delta, render
from scripts.cleanup_reports import build_parser


def run(root, day, value, hotel="hotel1", time="120000", start="01"):
    stamp = f"202612{day}-{time}"
    period = f"2026-12-{start}_2026-12-07"
    folder = root / "reports" / hotel / "multi" / period / stamp
    folder.mkdir(parents=True)
    data = dict(hotel_id=hotel, run_id=stamp, period_start=period[:10], period_end=period[-10:],
                enabled_channels=["meituan"], visual_diagnosis={"items": [
                    dict(standard_item_id=13, item_name="口碑<script>", item_score=value,
                         fields=[dict(label="美团评分", value=value)])]})
    (folder / "report.html").write_text("ok")
    (folder / "report.json").write_text(json.dumps(data))
    return data, folder


def test_daily_history_and_scope(tmp_path, monkeypatch):
    monkeypatch.delenv("S14_HISTORY_DB", raising=False)
    assert history.collect(*run(tmp_path, "07", 0)) == {}
    assert history.collect(*run(tmp_path, "07", 4, time="130000")) == {}
    assert history.collect(*run(tmp_path, "08", 3, hotel="hotel2")) == {}
    assert history.collect(*run(tmp_path, "08", 3, start="02")) == {}
    data, path = run(tmp_path, "09", 2)
    rows = history.collect(data, path)
    assert list(rows) == ["meituan"]
    assert len(rows["meituan"]) == 2
    assert rows["meituan"][0][1]["13"]["score"] == 4
    assert "较上次" not in render(data, rows)
    assert (tmp_path / "diagnosis_history.sqlite3").exists()
    data, path = run(tmp_path, "10", 0)
    html = history.publish(data, path / "report.html").read_text(encoding="utf8")
    assert "较上次" in html and "-2分" in html and "-4分" in html
    assert "口碑&lt;script&gt;" in html
    assert 'class="total-row"' in html
    assert 'class="bench-box"' in html
    assert 'class="kpi-grid"' in html and 'class="kpi-spark"' in html
    assert 'class="div-chart"' in html and 'class="gb-chart"' in html
    assert 'class="mini-spark"' in html
    assert 'data-filter="changed"' in html and 'data-filter="down"' in html
    assert 'class="toggle-all-btn"' in html
    assert "max-width: none" in html
    assert "align-items:center" in history.link("<head></head><header><button>导出报告</button></header>")
    assert "section>div.scroll tr:last-child" not in html


def test_import_and_rule_changes(tmp_path, monkeypatch):
    monkeypatch.delenv("S14_HISTORY_DB", raising=False)
    run(tmp_path, "07", 3)
    data, path = run(tmp_path, "09", 4)
    data["visual_diagnosis"]["rule_version"] = "changed"
    rows = history.collect(data, path)
    assert "口径变化" in render(data, rows)
    assert delta(None, metric("评分", 0)) == ("—", None)
    assert delta(metric("未回复", 5), metric("未回复", 0))[1] == 1
    assert delta(metric("排名", "2/21"), metric("排名", "4/21"))[1] == -1
    assert delta(metric("推广投入", 20), metric("推广投入", 30))[1] is None
    assert "百分点" in delta(metric("转化率", "6%"), metric("转化率", "8%"))[0]
    assert build_parser().parse_args([]).retention_days == 60


def test_history_failure_keeps_report(tmp_path, monkeypatch):
    from marketing_diagnosis import reporting_current as reports
    data, path = run(tmp_path, "08", 4)
    target = path / "report.html"
    monkeypatch.setattr(reports, "_write_reports", lambda *a: {"report_html": str(target)})
    monkeypatch.setattr(reports, "build_html", lambda *a: "working")
    monkeypatch.setattr(reports, "write_rectification", lambda *a: None)
    monkeypatch.setenv("S14_HISTORY_DB", str(path / "public.db"))
    reports.write_reports(data, path)
    assert target.read_text() == "working"
    assert not (path / "public.db").exists()


def test_change_direction_and_neutral_filter():
    from marketing_diagnosis.history_page import channel_page
    down = delta(metric("未回复", 1), metric("未回复", 0))[0]
    up = delta(metric("低效房型占比", "62.5%"), metric("低效房型占比", "75%"))[0]
    assert 'pill up">↓ -1' in down and 'pill down">↑ +12.5' in up

    def row(day, spend, score):
        return day, {"9": dict(name="推广", group=6, rule=1, score=score,
                               metrics={"推广投入": metric("推广投入", spend)})}

    first = row("2026-12-01", 10, 2)
    same = channel_page("ctrip", [first, row("2026-12-02", 15, 2)])
    assert 'data-state="changed"' in same
    changed = channel_page("ctrip", [first, row("2026-12-02", 15, 0)])
    assert 'href="#ctrip-g7-item-0"' in changed and 'id="ctrip-g7-item-0"' in changed
    assert '变动项合计' in changed and '↓ -2分' in changed


def test_review_rate_excluded_from_new_and_saved_history(tmp_path, monkeypatch):
    monkeypatch.delenv("S14_HISTORY_DB", raising=False)
    first, path = run(tmp_path, "07", 3)
    first["report_opening"] = {"reviews": {"platforms": [
        {"platform": "meituan", "review_count": 1, "checkout_orders": 4, "rate": 0.25}]}}
    history.collect(first, path)
    import sqlite3
    with sqlite3.connect(tmp_path / "diagnosis_history.sqlite3") as db:
        saved = json.loads(db.execute("SELECT items FROM diagnosis_history").fetchone()[0])
        assert "reviews" not in saved and "13" in saved
        saved["reviews"] = {"name": "昨日点评率"}
        db.execute("UPDATE diagnosis_history SET items=?", (json.dumps(saved),))
    data, folder = run(tmp_path, "09", 4)
    data["report_opening"] = first["report_opening"]
    rows = history.collect(data, folder)["meituan"]
    assert len(rows) == 2 and all("reviews" not in items and "13" in items for _, items in rows)
    assert data["report_opening"]["reviews"]["platforms"][0]["rate"] == 0.25


def test_charts_skip_subscores_and_break_on_missing_dates():
    from marketing_diagnosis.history_charts import sparkline_svg, kpi_wall_html
    from marketing_diagnosis.history_page import show
    v = metric("评分", 4)
    svg = sparkline_svg([("12-01", v), ("12-02", None), ("12-03", v)])
    assert " L" not in svg and svg.count("<circle") == 2
    flow = {"订单页到提交转化": v, **{f"访客{i}": v for i in range(9)}}
    items = {"3": {"metrics": flow}, "9": {"metrics": {"ROI": metric("ROI", 2)}}}
    days = ["2026-12-01", "2026-12-02"]
    page = kpi_wall_html("ctrip", list(zip(days, [items, items])), days, [items, items], delta, show)
    assert "ROI" in page and "订单页到提交转化" not in page


def test_kpi_cards_clarity_and_trend_axis_spacing():
    import re
    from marketing_diagnosis.history_charts import kpi_wall_html
    from marketing_diagnosis.history_page import show
    from marketing_diagnosis.history_trend import trend

    days = ["2026-12-01", "2026-12-10", "2026-12-16"]
    snaps = [
        {"5": {"name": "大盘份额", "metrics": {"昨日本店大盘份额": metric("昨日本店大盘份额", "4.76%")}},
         "13": {"name": "口碑", "metrics": {"有效评分天数": metric("有效评分天数", 29), "低效房型占比": metric("低效房型占比", "62.5%")}}},
        {"5": {"name": "大盘份额", "metrics": {"昨日本店大盘份额": metric("昨日本店大盘份额", "1.86%")}},
         "13": {"name": "口碑", "metrics": {"有效评分天数": metric("有效评分天数", 29), "低效房型占比": metric("低效房型占比", "62.5%")}}},
        {"5": {"name": "大盘份额", "metrics": {"昨日本店大盘份额": metric("昨日本店大盘份额", "2.44%")}},
         "13": {"name": "口碑", "metrics": {"有效评分天数": metric("有效评分天数", 29), "低效房型占比": metric("低效房型占比", "75%")}}},
    ]
    wall = kpi_wall_html("meituan", list(zip(days, snaps)), days, snaps, delta, show)
    assert "有效评分天数" not in wall
    assert "kpi-card is-mixed" in wall
    assert "首次 12-01" in wall and "上次 12-10" in wall and "本次 12-16" in wall
    assert "kpi-vs-first" in wall and "越低越好" in wall

    points = [(d, metric("得分", s, "分", 1), [1]) for d, s in zip(days, (70, 75, 78))]
    for narrow in (False, True):
        svg = trend(points, "meituan", narrow=narrow)
        axis_x = float(re.search(r'class="trend-axis" x="([\d.]+)"', svg).group(1))
        first_val_x = float(re.search(r'class="trend-val[^"]*" x="([\d.]+)"', svg).group(1))
        assert first_val_x - axis_x >= 24.0
