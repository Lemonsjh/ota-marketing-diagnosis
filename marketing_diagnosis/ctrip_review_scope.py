"""Channels included in the Ctrip reputation analysis."""

PLATFORMS = (("ctrip", "携程", 5), ("qunar", "去哪儿", 3), ("zhixing", "智行", 1))
REPUTATION_FULL_SCORE = sum(weight for _, _, weight in PLATFORMS)
TONGCHENG = ("tongcheng", "同程", "同程旅行")
SOURCE_COLUMNS = ("platform_scope", "channel_source")


def is_tongcheng_review(row):
    return any(str(row.get(key) or "").strip().lower() in TONGCHENG
               for key in (*SOURCE_COLUMNS, "platform", "platform_key", "platform_name"))


def current_reputation_item(item):
    """Apply today's reporting scope to a previously saved reputation result."""
    rows = [row for row in item.get("platforms") or [] if isinstance(row, dict)]
    platforms = [row for row in rows if not is_tongcheng_review(row)]
    if len(platforms) == len(rows):
        return item
    scores = [row["score"] for row in platforms if isinstance(row.get("score"), (int, float))]
    connected = sum(row.get("data_status") != "missing" for row in platforms)
    return {**item, "platforms": platforms, "full_score": REPUTATION_FULL_SCORE,
            "item_score": round(sum(scores), 2) if scores else None, "note": "",
            "data_status": "success" if connected == len(PLATFORMS) else "partial" if connected else "missing"}


def ctrip_review_filters(columns, params):
    placeholders = ", ".join(["%s"] * len(TONGCHENG))
    filters = []
    for column in SOURCE_COLUMNS:
        if column in columns:
            filters.append(f"COALESCE(LOWER(TRIM(`{column}`)), '') NOT IN ({placeholders})")
            params.extend(TONGCHENG)
    return filters
