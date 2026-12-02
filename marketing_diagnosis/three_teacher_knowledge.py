"""Query the reviewed course snapshot exported from the three-teacher release."""
from __future__ import annotations

import hashlib
import json
import re
from collections.abc import Iterable
from pathlib import Path

TEACHERS = {"PZL": "彭占利", "WYH": "魏云豪", "GJ": "葛健"}
TEACHER_NAMES = {key: (value, value[0] + "老师") for key, value in TEACHERS.items()}
COMMON = re.compile(r"酒店|老师|有没有|应该|怎么办|怎么|如何|怎样|为什么|什么|问题|排查|一般|我们|本店|情况|课程|观点|方法|讲过")
CARD_ID = re.compile(r"(?:PZL|WYH|GJ):[A-Z0-9-]+\Z")
QUERY_TERMS = (
    (r"共用(?:库存|房量)", "共享库存"),
    (r"浏览.{0,12}(?:订单(?:偏)?少|没单|少单)", "浏览不下单"),
    (r"(?:促销|活动|折扣).*(?:原本就会订|常客改用|挤占原有)|(?:常客|老客).{0,8}(?:改用|改订).{0,6}折扣", "促销存量折损"),
    (r"保护.{0,4}(?:客人|住客).{0,5}(?:信息|隐私)", "避免公开个人信息"),
)


def load_corpus(path: Path) -> dict:
    raw = path.read_bytes()
    corpus = json.loads(raw)
    if corpus["version"] != "v1.0.4" or not isinstance(corpus["cards"], dict) or not corpus["cards"]:
        raise ValueError("invalid three-teacher course snapshot")
    return {**corpus, "revision": hashlib.sha256(raw).hexdigest()}


def _grams(text: str) -> set[str]:
    text = COMMON.sub(" ", text.lower())
    terms = set(re.findall(r"[a-z][a-z0-9]+", text))
    for word in re.findall(r"[\u4e00-\u9fff]+", text):
        terms.update(word[i:i + 2] for i in range(len(word) - 1))
    return terms


def _best_routes(routes: list[dict], query: str) -> list[dict]:
    matched = [route for route in routes if any(
        group and all(re.search(pattern, query, flags=re.I) for pattern in group) for group in route["groups"]
    )]
    if not matched:
        return []
    priority = max(route["priority"] for route in matched)
    return [route for route in matched if route["priority"] == priority]


def _lexical_cards(cards: dict, query: str) -> list[str]:
    terms = _grams(query)
    if not terms:
        return []
    ranked = []
    for key, card in cards.items():
        topic_terms = terms & _grams(card["topic"])
        body_terms = terms & _grams(card["text"])
        if len(topic_terms) >= 2 or (topic_terms and len(topic_terms | body_terms) >= 3):
            ranked.append((3 * len(topic_terms) + len(body_terms), key))
    ranked.sort(key=lambda row: (-row[0], row[1]))
    return [key for _, key in ranked]


def _diverse_candidates(ids: Iterable[str], cards: dict) -> list[str]:
    ids = [key for key in dict.fromkeys(ids) if key in cards]
    first = {}
    for key in ids:
        first.setdefault(cards[key]["teacher"], key)
    return list(dict.fromkeys([*first.values(), *ids]))[:3]


def search_materials(path: Path, query: str) -> list[dict]:
    corpus = load_corpus(path)
    named = {TEACHERS[key] for key, names in TEACHER_NAMES.items() if any(name in query for name in names)}
    cards = {key: card for key, card in corpus["cards"].items() if not named or card["teacher"] in named}
    compact = re.sub(r"\s+", "", query)
    expanded = " ".join([compact, *(term for pattern, term in QUERY_TERMS if re.search(pattern, compact))])
    routes = _best_routes(corpus["routes"], expanded)
    supports = [key for route in routes for key in route["supports"] if key in cards]
    related = [key for route in routes for key in route["related"] if key in cards]
    candidates = (supports or related) if routes else _lexical_cards(cards, expanded)
    materials = []
    for key in _diverse_candidates(candidates, cards):
        card = cards[key]
        limits = dict.fromkeys(
            limit for route in routes if key in route["supports"] or key in route["related"]
            for limit in route["limits"]
        )
        text = card["text"]
        if routes and key not in supports:
            text = "本题仅供相关旁证。\n" + text
        if limits:
            text += "\n适用限制（整理）：" + "；".join(limits)
        materials.append({
            "doc_id": key, "title": card["title"], "section": card["section"], "teacher": card["teacher"],
            "text": text, "corpus_revision": corpus["revision"],
        })
    return materials


def matches_snapshot(path: Path, materials: list[dict]) -> bool:
    corpus = load_corpus(path)
    return all(
        item.get("corpus_revision") == corpus["revision"]
        and CARD_ID.fullmatch(item["doc_id"])
        and item["doc_id"] in corpus["cards"]
        for item in materials
    )
