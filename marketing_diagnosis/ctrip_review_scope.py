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


def load_review_trend(cursor, table, hotel_id):
    from datetime import timedelta
    from marketing_diagnosis.db_loader import _safe_identifier, _table_columns
    from marketing_diagnosis.meituan_recent_reviews import _window

    start, end = _window()
    trend = {"period_start": start.isoformat(), "period_end": end.isoformat(),
             "period_days": 15, "includes_today": True, "daily_points": [], "data_status": "error"}
    columns, error = _table_columns(cursor, table)
    if error or not hotel_id or not {"hotel_id", "review_time", "platform_scope"} <= set(columns):
        return trend
    params = [hotel_id, start.isoformat(), (end + timedelta(days=1)).isoformat()]
    filters = ctrip_review_filters(columns, params)
    names = {name: key for key, label, _ in PLATFORMS for name in (key, label)}
    names["去哪兒"] = "qunar"
    filters.append("LOWER(TRIM(platform_scope)) IN (" + ", ".join(["%s"] * len(names)) + ")")
    try:
        cursor.execute(
            f"SELECT DATE(review_time) AS review_date, LOWER(TRIM(platform_scope)) AS source, COUNT(*) AS review_count FROM {_safe_identifier(table)} "
            "WHERE hotel_id=%s AND review_time>=%s AND review_time<%s AND "
            + " AND ".join(filters) + " GROUP BY DATE(review_time), LOWER(TRIM(platform_scope))",
            params + list(names),
        )
        counts = {(start + timedelta(days=i)).isoformat(): dict.fromkeys(names.values(), 0)
                  for i in range(15)}
        for row in cursor.fetchall():
            day = str(row["review_date"])
            counts[day][names[row["source"]]] += int(row["review_count"])
    except Exception as exc:
        return {**trend, "error_type": type(exc).__name__}
    return {**trend, "data_status": "ok", "daily_points": [
        {"review_date": day, "total": sum(values.values()), **values}
        for day, values in counts.items()
    ]}
