from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from marketing_diagnosis.three_teacher_knowledge import search_materials


class ThreeTeacherKnowledgeTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "corpus.json"
        self.corpus = {
            "version": "v1.0.4",
            "cards": {
                "PZL:K23": {
                    "title": "收益管理培训",
                    "section": "第 66 页",
                    "teacher": "彭占利",
                    "text": "保留库存与停售时，应明确释放条件。",
                    "topic": "保留库存与停售",
                },
                "WYH:HOK-000002": {
                    "title": "OTA 动态定价怎么做",
                    "section": "第 8 讲第 2 段",
                    "teacher": "魏云豪",
                    "text": "结合需求、竞对、本店预订增速和剩余库存判断调价。",
                    "topic": "动态定价",
                },
                "GJ:HOK-000136": {
                    "title": "掌握流量思维和转化率思维",
                    "section": "第 17 讲第 2 段",
                    "teacher": "葛健",
                    "text": "分别看每个渠道的流量和转化，先明确对应的运营问题。",
                    "topic": "渠道转化",
                },
            },
            "routes": [{
                "groups": [["调价", "余量"], ["定价", "房型"]],
                "priority": 100,
                "supports": ["WYH:HOK-000013", "WYH:HOK-000002", "PZL:K23"],
                "related": ["GJ:HOK-000136"],
                "limits": ["应结合实际需求、可售库存和同条件竞品判断。"],
            }],
        }
        self.write_corpus()

    def write_corpus(self):
        self.path.write_text(json.dumps(self.corpus, ensure_ascii=False), encoding="utf-8")

    def test_retrieval_uses_the_reviewed_card_and_provenance(self):
        materials = search_materials(self.path, "同类房型动态定价应该怎么做？")
        item = materials[0]
        self.assertEqual(item["doc_id"], "WYH:HOK-000002")
        self.assertEqual(item["teacher"], "魏云豪")
        self.assertEqual(item["title"], "OTA 动态定价怎么做")
        self.assertEqual(item["section"], "第 8 讲第 2 段")
        self.assertIn("预订增速", item["text"])
        self.assertEqual([item["doc_id"] for item in materials], ["WYH:HOK-000002", "PZL:K23"])
        self.assertIn("适用限制（整理）", item["text"])

    def test_explicit_teacher_scope_does_not_borrow_another_teacher(self):
        materials = search_materials(self.path, "只按彭占利老师的课程，同类房型动态定价应该怎么做？")
        self.assertEqual([item["doc_id"] for item in materials], ["PZL:K23"])
        self.assertEqual(materials[0]["teacher"], "彭占利")

    def test_unknown_query_returns_no_match(self):
        self.assertEqual(search_materials(self.path, "量子计算如何纠错？"), [])

    def test_low_paid_orders_alias_matches_funnel_topic(self):
        self.corpus["routes"].append({
            "groups": [["浏览.{0,4}不下单"]], "priority": 70,
            "supports": ["GJ:HOK-000136"], "related": [], "limits": [],
        })
        self.write_corpus()
        materials = search_materials(self.path, "OTA 浏览量不少，支付订单偏少，应该先检查哪些环节？")
        self.assertEqual([item["doc_id"] for item in materials], ["GJ:HOK-000136"])

    def test_corpus_change_invalidates_retrieval_revision(self):
        query = "同类房型动态定价应该怎么做？"
        before = search_materials(self.path, query)[0]["corpus_revision"]
        self.corpus["cards"]["WYH:HOK-000002"]["text"] += "同时明确可比的入住日。"
        self.write_corpus()
        after = search_materials(self.path, query)
        self.assertTrue(before)
        self.assertNotEqual(before, after[0]["corpus_revision"])
        self.assertIn("明确可比的入住日", after[0]["text"])


if __name__ == "__main__":
    unittest.main()
