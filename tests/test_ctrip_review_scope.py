from marketing_diagnosis import db_loader_v16
from marketing_diagnosis.channel_score_totals import ctrip_direct_total, ctrip_score_items
from marketing_diagnosis.ctrip_review_scope import TONGCHENG


def test_mysql_review_queries_exclude_tongcheng_before_limit_and_count():
    class Cursor:
        def execute(self, sql, params=()):
            self.sql = sql
            if not sql.startswith("SHOW COLUMNS"):
                assert "`platform_scope`)), '') NOT IN (%s, %s, %s)" in sql
                assert "`channel_source`)), '') NOT IN (%s, %s, %s)" in sql
                assert tuple(params)[:7] == ("xian", *TONGCHENG, *TONGCHENG)

        def fetchall(self):
            if self.sql.startswith("SHOW COLUMNS"):
                return [{"Field": column} for column in ("hotel_id", "review_time", "platform_scope", "channel_source")]
            return []

    cursor = Cursor()
    rows, overview = db_loader_v16._load_ctrip_configuration(
        cursor, "ctrip_ota_review_overview", 20, "xian", "channel_source", ctrip_review_only=True,
    )
    assert rows == [] and overview["status"] == "empty"
    assert "LIMIT" in cursor.sql
    counts, detail = db_loader_v16._load_ctrip_yesterday_counts(cursor, "ctrip_ota_review_detail", "xian")
    assert "GROUP BY" in cursor.sql and detail["status"] == "ok"
    assert [row["platform_scope"] for row in counts] == ["ctrip", "qunar", "zhixing"]
    assert all(row["yesterday_new_review_count"] == 0 for row in counts)


def test_saved_reputation_result_excludes_old_tongcheng_points():
    old_result = {"ctrip_items": {"12": {"item_score": 4, "full_score": 10, "platforms": [
        {"platform_key": "ctrip", "score": 0, "data_status": "success"},
        {"platform_key": "qunar", "score": 3, "data_status": "success"},
        {"platform_key": "tongcheng", "score": 1, "data_status": "success"},
        {"platform_key": "zhixing", "score": 0, "data_status": "success"},
    ]}}}
    assert ctrip_direct_total(old_result) == 3
    assert ctrip_score_items(old_result)[0]["full_score"] == 9
