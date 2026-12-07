from __future__ import annotations

import unittest

from marketing_diagnosis.db_loader_v9 import _latest_summary_rows
from marketing_diagnosis.reporting_v30 import _room_type_card
from marketing_diagnosis.room_type_classification_v42 import patch_room_type_summary


class RoomTypeClassificationTests(unittest.TestCase):
    def _result(self):
        return {
            "items": [
                {
                    "standard_item_id": 2,
                    "item_name": "房型 RevPAR 与低效房型",
                    "base_score": 8,
                    "participates_in_score": True,
                    "fields": [],
                }
            ]
        }

    def _row(self, name, occupancy, snapshot="2026-07-16 10:00:00", section="summary"):
        return {
            "section": section,
            "room_type_name": name,
            "room_count": 5,
            "room_nights": 90,
            "occupancy_rate": occupancy,
            "room_revenue": 18000,
            "average_room_price": 200,
            "revpar": 120,
            "snapshot_time": snapshot,
        }

    def test_loader_keeps_only_latest_summary_per_room_type(self):
        rows = [
            self._row("大床房", 0.50, "2026-07-15 10:00:00"),
            self._row("大床房", 0.75, "2026-07-16 10:00:00"),
            self._row("双床房", 0.80),
            self._row("明细行", 0.10, section="detail"),
        ]
        selected = _latest_summary_rows(rows)
        self.assertEqual([row["room_type_name"] for row in selected], ["双床房", "大床房"])
        self.assertEqual(next(row for row in selected if row["room_type_name"] == "大床房")["occupancy_rate"], 0.75)

    def test_item_02_uses_all_on_sale_room_types_as_denominator(self):
        result = self._result()
        sections = {
            "room_type_performance_daily": [
                self._row("低效房", 50),
                self._row("正常房", 80),
                self._row("出租率缺失房", None),
            ]
        }
        patch_room_type_summary(result, sections)
        item = result["items"][0]

        self.assertEqual(item["source_table"], "jl11_room_type_classification")
        self.assertEqual(len(item["records"]), 3)
        low = next(record for record in item["records"] if record["room_type_name"] == "低效房")
        self.assertTrue(low["is_low"])
        self.assertEqual(low["room_count"], 5)
        self.assertEqual(low["room_nights"], 90)
        self.assertEqual(low["room_revenue"], 18000)
        self.assertEqual(low["average_room_price"], 200)
        self.assertEqual(low["revpar"], 120)

        fields = {field["label"]: field["value"] for field in item["fields"]}
        self.assertEqual(fields["全部在售房型数"], 3)
        self.assertEqual(fields["客房数"], 15)
        self.assertEqual(fields["低效房型数"], 1)
        self.assertAlmostEqual(fields["低效房型占比"], 1 / 3)
        self.assertEqual(item["item_score"], 0)

    def test_current_pipeline_uses_summary_rows_for_both_channels(self):
        from marketing_diagnosis.latest import process

        result = process({"hotel_id": "test", "platform": "multi", "sections": {
            "room_type_performance_daily": [
                self._row("大床房", 80), self._row("双床房", 90),
                {"room_type_name": "旧日度记录", "room_type_id": "old",
                 "business_date": "2026-10-28", "room_count": 999,
                 "occupancy_rate": 0.10, "revpar": 10},
            ],
        }})
        meituan = next(item for item in result["visual_diagnosis"]["items"]
                       if item["standard_item_id"] == 2)
        for item in (meituan, result["ctrip_items"]["2"]):
            self.assertEqual(item["source_table"], "jl11_room_type_classification")
            fields = {field["label"]: field["value"] for field in item["fields"]}
            self.assertEqual(fields["全部在售房型数"], 2)
            self.assertEqual(fields["客房数"], 10)
            self.assertEqual(fields["低效房型数"], 0)
            self.assertEqual(item["item_score"], 8)

    def test_missing_jl11_rows_are_mandatory_zero(self):
        result = self._result()
        patch_room_type_summary(result, {})
        item = result["items"][0]
        self.assertEqual(item["item_score"], 0)
        self.assertEqual(item["score_ratio"], 0)
        self.assertEqual(item["data_status"], "zero")
        self.assertIn("按0分计入总分", item["note"])
        self.assertNotIn("<tfoot>", _room_type_card(item))

    def test_report_total_uses_weighted_metrics_for_both_channels(self):
        from marketing_diagnosis.latest import build_dual_channel_html, process

        rows = [
            {**self._row("大床房", 50), "room_count": 100, "room_nights": 50, "room_revenue": 5000},
            {**self._row("双床房", 75), "room_count": 200, "room_nights": 150, "room_revenue": 30000},
        ]
        result = process({"hotel_id": "test", "platform": "multi",
                          "sections": {"room_type_performance_daily": rows}})
        expected = ("<tfoot><tr><th scope='row'>合计</th><td>300</td><td>200</td><td>66.67%</td>"
                    "<td>35,000</td><td>175</td><td>116.67</td><td>—</td></tr></tfoot>")
        self.assertEqual(build_dual_channel_html(result).count(expected), 2)
        meituan_item = next(item for item in result["visual_diagnosis"]["items"] if item["standard_item_id"] == 2)
        for item in (meituan_item, result["ctrip_items"]["2"]):
            self.assertEqual(len(item["records"]), 2)
            self.assertEqual(item["item_score"], 0)

    def test_sub_one_percent_occupancy_is_not_multiplied_by_100(self):
        result = self._result()
        rows = [self._row(str(value), value) for value in (0, 0.67, 1, 60, 80)]
        patch_room_type_summary(result, {"room_type_performance_daily": rows})
        item = result["items"][0]
        record = next(r for r in item["records"] if r["room_type_name"] == "0.67")
        self.assertEqual(record["occupancy_points"], 0.67)
        self.assertTrue(record["is_low"])
        fields = {f["label"]: f["value"] for f in item["fields"]}
        self.assertEqual(fields["低效房型数"], 3)
        html = _room_type_card(item)
        for value in ("0.00%", "0.67%", "1.00%", "60.00%", "80.00%"):
            self.assertIn(value, html)
        self.assertNotIn("67.00%", html)
        self.assertIn("得分为0", html)
        self.assertNotIn("真实为0", html)

    def test_report_has_only_near_30_day_columns(self):
        result = self._result()
        patch_room_type_summary(
            result,
            {"room_type_performance_daily": [self._row("大床房", 0.75)]},
        )
        html = _room_type_card(result["items"][0])
        for header in (
            "客房数",
            "间夜数",
            "出租率",
            "房费",
            "平均房费",
            "RevPAR",
        ):
            self.assertIn(f"<th>{header}</th>", html)
        self.assertIn("<strong>近30天</strong>", html)
        self.assertNotIn("当日出租率", html)
        self.assertNotIn("当日 RevPAR", html)
        self.assertNotIn("近30天出租率", html)


if __name__ == "__main__":
    unittest.main()
