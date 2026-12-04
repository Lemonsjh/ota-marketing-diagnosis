from datetime import datetime
from decimal import Decimal
import re

from marketing_diagnosis import ctrip_business_radar as radar
from marketing_diagnosis.latest import build_ctrip_html, build_dual_channel_html, normalize_dataset, process
from marketing_diagnosis.report_groups import Blocks


def test_radar_reads_only_current_business_date_and_preserves_zero(monkeypatch):
    as_of = datetime(2026, 12, 4, 14, 30)
    monkeypatch.setattr(radar, "report_time", lambda: as_of)

    class Cursor:
        def execute(self, sql, params):
            assert "hotel_id = %s AND platform_scope = %s AND business_date = %s" in sql
            assert "snapshot_time <= %s" in sql
            assert params == ("zhiting", "ctrip", as_of.date(), as_of)

        def fetchall(self):
            return [{"information_score": Decimal("0.00"), "quality_score": 4.2,
                     "operation_score": None, "service_fee_score": 7, "city_grade": "B"}]

    payload = radar.load_business_radar(Cursor(), radar.TABLE, "zhiting")
    assert payload == {"business_date": "2026-12-04", "factors": {"info_score": 0, "quality_score": 4.2},
                       "grades": {"same_city": "B"}}


def test_radar_replaces_psi_in_carrythrough_and_last_card():
    payload = {"business_date": "2026-12-04", "factors": {key: 4.2 for key in radar.FACTOR_COLUMNS}}
    normalized = normalize_dataset({radar.KEY: payload})
    normalized["sections"]["ctrip_psi_score"] = [{"psi_total_score": 5.6}]
    result = process(normalized)

    assert result[radar.KEY] == payload
    assert result["ctrip_items"]["6"]["psi_total_score"] == 5.6
    assert result["ctrip_items"]["6"]["participates_in_score"] is False
    assert result["ctrip_items"]["6"]["item_score"] is None
    assert result["ctrip_summary"]["total_score"] == 0
    assert result["ctrip_summary"]["full_score"] == 91

    for build in (build_ctrip_html, build_dual_channel_html):
        main = re.findall(r"<main\b[^>]*>(.*?)</main>", build(result), re.S)[-1]
        nodes = Blocks(main).nodes
        assert nodes[-2][1]["id"].endswith("topic-8")
        assert nodes[-1][1]["id"] == "ct-radar"
        assert "当日综合经营表现" in main and "radar-series" in main
        assert "PSI 服务质量分" not in main
        assert "满分91分" in main
