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
    assert 'data-filter="changed"' in html and 'data-filter="down"' in html
    assert 'class="toggle-all-btn"' in html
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
