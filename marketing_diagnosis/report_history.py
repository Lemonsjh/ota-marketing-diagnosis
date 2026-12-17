"""Private daily snapshots. The published comparison is an offline HTML document."""
import json
import logging
import os
import re
import sqlite3
from contextlib import closing
from datetime import date, datetime
from marketing_diagnosis.site_footer import add_footer
from pathlib import Path

from .history_metrics import snapshot

LOG = logging.getLogger(__name__)
CHANNELS = ("meituan", "ctrip")


def _row(result, hotel, run, period):
    if result.get("hotel_id") != hotel or result.get("run_id") != run:
        return
    day = datetime.strptime(run, "%Y%m%d-%H%M%S").date().isoformat()
    start, end = result["period_start"], result["period_end"]
    if period != f"{start}_{end}":
        return
    days = (date.fromisoformat(end) - date.fromisoformat(start)).days + 1
    if days <= 0:
        return
    enabled = result.get("enabled_channels")
    if enabled is None:
        enabled = [result.get("platform")]
    for channel in CHANNELS:
        if channel in enabled and (items := snapshot(result, channel)):
            yield (hotel, channel, days, day, run, json.dumps(items, ensure_ascii=False, allow_nan=False))


def _save(db, rows):
    db.executemany("""INSERT INTO diagnosis_history VALUES (?,?,?,?,?,?)
        ON CONFLICT(hotel,channel,days,day) DO UPDATE SET run=excluded.run, items=excluded.items
        WHERE excluded.run >= diagnosis_history.run""", rows)


def collect(result, folder):
    folder = Path(folder).resolve()
    hotel = folder.parents[2].name
    current = list(_row(result, hotel, folder.name, folder.parent.name))
    if not current:
        return {}
    root = folder.parents[3]
    path = Path(os.environ.get("S14_HISTORY_DB") or root.parent / "diagnosis_history.sqlite3").resolve()
    if path.is_relative_to(root):
        raise ValueError("history database must be outside the report root")
    history = {}
    with closing(sqlite3.connect(path, timeout=10)) as db, db:
        db.execute("""CREATE TABLE IF NOT EXISTS diagnosis_history (
            hotel TEXT, channel TEXT, days INTEGER, day TEXT, run TEXT, items TEXT,
            PRIMARY KEY(hotel,channel,days,day))""")
        db.execute("CREATE TABLE IF NOT EXISTS imported_hotels (hotel TEXT PRIMARY KEY)")
        if not db.execute("SELECT 1 FROM imported_hotels WHERE hotel=?", (hotel,)).fetchone():
            for file in folder.parents[2].glob("*/*/*/report.json"):
                if file.parent == folder or not file.resolve().is_relative_to(folder.parents[2]):
                    continue
                if not file.with_suffix(".html").is_file() or not re.fullmatch(r"\d{8}-\d{6}", file.parent.name):
                    continue
                try:
                    saved = json.loads(file.read_text(encoding="utf-8"))
                    _save(db, list(_row(saved, hotel, file.parent.name, file.parent.parent.name)))
                except (OSError, ValueError, KeyError, TypeError, AttributeError):
                    LOG.warning("Skipped incompatible history run %s", file.parent.name)
            db.execute("INSERT OR IGNORE INTO imported_hotels VALUES (?)", (hotel,))
        _save(db, current)
        for _, channel, days, day, _, items in current:
            old = db.execute("""SELECT day,items FROM diagnosis_history
                WHERE hotel=? AND channel=? AND days=? AND day<? ORDER BY day""", (hotel, channel, days, day))
            rows = [(stamp, json.loads(data)) for stamp, data in old]
            for _, snapshot_items in rows:
                snapshot_items.pop("reviews", None)  # Older snapshots included yesterday’s review rate.
            if rows:
                history[channel] = rows + [(day, json.loads(items))]
    return history


def publish(result, report_path):
    from .history_page import render
    data = collect(result, report_path.parent)
    if not data:
        return None
    target = report_path.with_name("comparison.html")
    target.write_text(add_footer(render(result, data)), encoding="utf-8")
    return target


def link(document):
    button = """<a id="history-open" class="btn" href="comparison.html">经营改善对比</a>"""
    marker = re.search(r"<a id='rectification-open'|<button\b[^>]*>\s*导出报告|</header>", document)
    if not marker:
        return document
    style = """<style>#history-open{display:inline-flex;align-items:center;justify-content:center;text-decoration:none;white-space:nowrap;margin-inline-end:.5rem}
    @media print{#history-open{display:none}}</style>"""
    return (document[:marker.start()] + button + document[marker.start():]).replace("</head>", style + "</head>", 1)
