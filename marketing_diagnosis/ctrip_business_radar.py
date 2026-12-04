"""Read the hotel's current-day Ctrip business radar snapshot."""

from marketing_diagnosis.db_loader import _safe_identifier
from marketing_diagnosis.report_opening_data import _query, number, report_time


KEY = "ctrip_business_radar"
TABLE = "ctrip_ota_business_radar"
FACTOR_COLUMNS = {
    "info_score": "information_score",
    "friendliness_score": "attractiveness_score",
    "quality_score": "quality_score",
    "popularity_score": "operation_score",
    "service_fee_score": "service_fee_score",
}
GRADE_COLUMNS = {
    "same_city": "city_grade",
    "same_city_star": "city_star_grade",
    "same_business_circle": "business_zone_grade",
    "similar_hotel": "competitor_grade",
}
MAX_SCORE = 5


def load_business_radar(cursor, table, hotel_id):
    as_of = report_time()
    payload = {"business_date": as_of.date().isoformat(), "factors": {}, "grades": {}}
    if not hotel_id:
        return payload

    columns = ",".join([*FACTOR_COLUMNS.values(), *GRADE_COLUMNS.values()])
    try:
        rows = _query(cursor, f"""
            SELECT {columns}
            FROM {_safe_identifier(table)}
            WHERE hotel_id = %s AND platform_scope = %s AND business_date = %s
              AND snapshot_time <= %s
            ORDER BY snapshot_time DESC LIMIT 1
        """, (hotel_id, "ctrip", as_of.date(), as_of))
    except Exception:
        # Optional for hotels whose collection service has not installed this table.
        return payload
    if not rows:
        return payload

    row = rows[0]
    payload["factors"] = {
        name: value for name, column in FACTOR_COLUMNS.items()
        if (value := number(row.get(column))) is not None and value <= MAX_SCORE
    }
    payload["grades"] = {
        name: value for name, column in GRADE_COLUMNS.items()
        if (value := str(row.get(column) or "").strip())
    }
    return payload
