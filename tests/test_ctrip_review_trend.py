import datetime as dt

from marketing_diagnosis.ctrip_review_scope import load_review_trend
from marketing_diagnosis.latest import build_ctrip_html, build_dual_channel_html, normalize_dataset, process


class Cursor:
    def execute(self, sql, params=()):
        self.sql = sql
        if not sql.startswith("SHOW"):
            assert params[:3] == ["hotel1", "2026-11-27", "2026-12-12"]
            assert "hotel_id=%s" in sql and sql.count("NOT IN") == 2
            assert "GROUP BY DATE(review_time)" in sql

    def fetchall(self):
        if self.sql.startswith("SHOW"):
            return [{"Field": k} for k in ("hotel_id", "platform_scope", "channel_source", "review_time")]
        return [{"review_date": dt.date(2026, 12, 11), "source": "qunar", "review_count": 2},
                {"review_date": dt.date(2026, 12, 11), "source": "智行", "review_count": 1}]


def test_ctrip_trend(monkeypatch):
    monkeypatch.setattr("marketing_diagnosis.meituan_recent_reviews._window",
                        lambda: (dt.date(2026, 11, 27), dt.date(2026, 12, 11)))
    trend = load_review_trend(Cursor(), "ctrip_ota_review_detail", "hotel1")
    assert [p["total"] for p in trend["daily_points"]] == [0] * 14 + [3]
    data = normalize_dataset({"hotel_id": "hotel1", "ctrip_review_trend": trend})
    result = process(data)
    for render in (build_ctrip_html, build_dual_channel_html):
        page = render(result)
        assert "合计（携程＋去哪儿＋智行） 3条" in page
        assert "携程 0条" in page and "去哪儿 2条" in page and "智行 1条" in page
        assert page.count("name='review-source'") == 4
        assert page.count("· 合计（携程＋去哪儿＋智行）") == 30
    assert load_review_trend(Cursor(), "ctrip_ota_review_detail", None)["daily_points"] == []
