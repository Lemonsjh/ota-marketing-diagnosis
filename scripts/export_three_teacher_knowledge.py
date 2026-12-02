"""Export reviewed course evidence from a prepared v1.0.4 portable release."""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path, PurePosixPath


VERSION = "v1.0.4"


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def verify_release(release: Path) -> int:
    module = release.parent.parent
    active = read_json(module / "active.json")
    if (active.get("release_id") != VERSION
            or active.get("release_path") != f"releases/{VERSION}"
            or release != module / "releases" / VERSION):
        raise ValueError("--release must point to the active portable v1.0.4 release")
    checked = subprocess.run(
        [sys.executable, "-B", str(module / "run.py"), "--verify"],
        env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"},
        capture_output=True, encoding="utf-8", timeout=90, check=False,
    )
    verification = json.loads(checked.stdout)
    if checked.returncode or verification.get("pass_") is not True:
        raise ValueError(f"course release verification failed: {verification.get('error', 'unknown error')}")
    return verification["review_layer"]["reviewed_cards"]


def _source_title(source: dict) -> str:
    raw = PurePosixPath(source["original_ref"]["path"].replace("\\", "/"))
    title = source.get("legacy", {}).get("title") or raw.stem
    title = re.sub(r"^\d{1,3}[_-]", "", title.strip())
    title = re.sub(r"^【音频版】|[_ -]\d{3,4}p\s*$", "", title)
    return title.strip()


def _condition_text(value: str | list[str]) -> str:
    return value if isinstance(value, str) else "、".join(value)


def _budget_decomposition(release: Path, card: dict, pages: dict, source: dict) -> tuple[str, list[str]]:
    reviewed_pages = {row["page_id"]: row for row in read_json(release / "data/pdf-visual-review.json")["reviewed_pages"]}
    peng = Path(read_json(release / "source-lock.json")["roots"]["peng"])
    records = (peng / "Data/pages.jsonl").read_text(encoding="utf-8-sig").splitlines()
    excerpts = (
        ("BG-066", "按淡旺季分解", "按季节分配各月目标。"),
        ("BG-067", "累计滚动平均分解", "月初按月均领任务，月末对照累计进度。"),
    )
    paragraphs = []
    for page_id, quote, summary in excerpts:
        page = pages[page_id]
        review = reviewed_pages[page_id]
        number = page["physical_page"]
        record = json.loads(records[page["record_ref"]["line1"] - 1])
        if (page_id not in card["source_refs"] or page["unified_source_id"] != source["unified_source_id"]
                or review["source_id"] != source["unified_source_id"] or review["physical_page"] != number
                or review["original_pdf_sha256"] != source["raw_sha256"]
                or record["id"] != page_id or record["page"] != number or quote not in record["text"]):
            raise ValueError(f"invalid budget decomposition source: {page_id}")
        paragraphs.append(f"PDF 第 {number} 页课件原文：『{quote}』\n方法摘要：{summary}")
    paragraphs.append("两页均为课件中的教学示意，实际预算须按本店经营条件设定。")
    numbers = "、".join(str(pages[page_id]["physical_page"]) for page_id, _, _ in excerpts)
    return f"PDF 第 {numbers} 页", paragraphs


def export_release(release: Path) -> dict:
    reviewed_count = verify_release(release)
    data = release / "data"
    reviewed = read_json(data / "reviewed-attribution.json")["cards"]
    if len(reviewed) != reviewed_count:
        raise ValueError("reviewed card count does not match the verified release")
    current = set(read_json(data / "allowlist.json")["current_ids"])
    cards = {row["unified_id"]: row for row in read_json(data / "cards.json") if row["status"] == "current"}
    if not set(reviewed) <= current & cards.keys():
        raise ValueError("reviewed evidence references a card outside the current allowlist")
    teachers = {row["teacher_id"]: row["name"] for row in read_json(data / "teachers.json")}
    sources = {row["unified_source_id"]: row for row in read_json(data / "sources.json")}
    pages = {row["original_page_id"]: row for row in read_json(data / "pages.json")}
    units = {row["unified_unit_id"]: row for row in read_json(data / "units.json")}
    guards = read_json(data / "source-guards.json")
    titles = guards.get("display_titles", {})

    result = {}
    for card_id, evidence in sorted(reviewed.items()):
        card = cards[card_id]
        teacher = evidence["teacher"]
        if teacher == "PZL":
            location = pages[evidence["ref"]]
            section = f"PDF 第 {location['physical_page']} 页"
        else:
            location = units[f"{teacher}:{evidence['ref']}"]
            unit = location["legacy"]
            span = unit["source_span"]
            first, last = span["line_start1"], span["line_end1"]
            lines = str(first) if first == last else f"{first}–{last}"
            section = f"{unit['title']}（转写稿第 {lines} 行）"
        source_id = location["unified_source_id"]
        if (teacher != card["teacher_id"] or source_id not in card["unified_source_ids"]
                or sources[source_id]["teacher_id"] != teacher
                or sources[source_id]["raw_sha256"] != evidence["source_sha256"]):
            raise ValueError(f"course evidence provider/source mismatch: {card_id}")

        if card_id == "PZL:K38":
            section, paragraphs = _budget_decomposition(release, card, pages, sources[source_id])
        else:
            quote_type = "课件文本节选" if teacher == "PZL" else "课程转写节选"
            paragraphs = [f"复核摘要：{evidence['point']}", f"{quote_type}：\n{evidence['quote']}"]
            condition = _condition_text(card["applicable_when"])
            if condition:
                paragraphs.append(f"适用条件或边界（知识库整理）：{condition}")
        limits = [row["rule"] for row in guards["cards"].get(card_id, [])]
        if limits:
            paragraphs.append("使用限制（知识库整理）：" + "；".join(limits))
        title = titles.get(card_id) or card["title"]
        result[card_id] = {
            "title": _source_title(sources[source_id]),
            "section": section,
            "teacher": teachers[teacher],
            "text": "\n\n".join(paragraphs),
            "topic": " ".join([title, *card["topics"], evidence["point"]]),
        }

    routes = []
    for route in read_json(data / "business-concept-index.json")["routes"]:
        categories = {
            kind: list(dict.fromkeys(card_id for teacher in route["teacher_cards"].values()
                                     for card_id in teacher[kind] if card_id in result))
            for kind in ("supports", "related")
        }
        routes.append({
            "groups": route["pattern_groups"],
            "priority": route["priority"],
            **categories,
            "limits": [guards["concept_limits"][key]["rule"] for key in route["limitations"]],
        })
    return {"version": VERSION, "cards": result, "routes": routes}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--release", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    corpus = export_release(args.release.resolve())
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(corpus, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{corpus['version']}: {len(corpus['cards'])} reviewed cards, {len(corpus['routes'])} concept routes")


if __name__ == "__main__":
    main()
