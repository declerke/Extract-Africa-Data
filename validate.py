import os
import json
import logging
import psycopg2
import psycopg2.extras
from datetime import datetime, timezone
from constants import COUNTRY_NORMALIZATION, AFRICAN_ISO3
from config import POSTGRES_DSN, REPORTS_DIR

logger = logging.getLogger(__name__)

REQUIRED_FIELDS = ("id", "country", "iso3", "sector", "metric", "data_points")


def _normalize_country(record: dict) -> dict:
    record["country"] = COUNTRY_NORMALIZATION.get(record["country"], record["country"])
    return record


def _is_valid(record: dict) -> tuple[bool, str]:
    for field in REQUIRED_FIELDS:
        if not record.get(field):
            return False, f"missing required field: {field}"
    if record["iso3"] not in AFRICAN_ISO3:
        return False, f"iso3 not in African country list: {record['iso3']}"
    if not isinstance(record.get("data_points"), dict) or not record["data_points"]:
        return False, "data_points empty or wrong type"
    return True, ""


def _table_name(sector: str) -> str:
    safe = sector.lower().replace("-", "_").replace(" ", "_")
    return f"scrapper.{safe}_data"


def _ensure_table(cursor, table: str) -> None:
    cursor.execute(f"""
        CREATE SCHEMA IF NOT EXISTS scrapper;
        CREATE TABLE IF NOT EXISTS {table} (
            id             TEXT PRIMARY KEY,
            country        TEXT NOT NULL,
            iso3           TEXT NOT NULL,
            serial         TEXT,
            sector         TEXT,
            sub_sector     TEXT,
            sub_sub_sector TEXT,
            metric         TEXT,
            unit           TEXT,
            data_points    JSONB,
            source_link    TEXT,
            sources        JSONB,
            created_at     TIMESTAMPTZ DEFAULT NOW(),
            updated_at     TIMESTAMPTZ DEFAULT NOW()
        );
    """)


def _upsert_batch(cursor, table: str, records: list[dict]) -> int:
    sql = f"""
        INSERT INTO {table}
            (id, country, iso3, serial, sector, sub_sector, sub_sub_sector,
             metric, unit, data_points, source_link, sources, created_at, updated_at)
        VALUES
            (%(id)s, %(country)s, %(iso3)s, %(serial)s, %(sector)s,
             %(sub_sector)s, %(sub_sub_sector)s, %(metric)s, %(unit)s,
             %(data_points)s, %(source_link)s, %(sources)s,
             %(created_at)s, %(updated_at)s)
        ON CONFLICT (id) DO UPDATE SET
            country        = EXCLUDED.country,
            data_points    = EXCLUDED.data_points,
            updated_at     = EXCLUDED.updated_at;
    """
    rows = []
    for r in records:
        row = dict(r)
        row["data_points"] = psycopg2.extras.Json(r["data_points"])
        row["sources"] = psycopg2.extras.Json(r.get("sources", []))
        rows.append(row)

    psycopg2.extras.execute_batch(cursor, sql, rows, page_size=200)
    return len(rows)


def _write_report(sector: str, accepted: list, dropped: list) -> str:
    os.makedirs(REPORTS_DIR, exist_ok=True)
    ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S")
    path = os.path.join(REPORTS_DIR, f"VALIDATION_REPORT_{sector}_{ts}.txt")

    with open(path, "w") as f:
        f.write(f"VALIDATION REPORT — {sector.upper()}\n")
        f.write(f"Generated: {ts}\n")
        f.write("=" * 60 + "\n\n")
        f.write(f"Accepted records : {len(accepted)}\n")
        f.write(f"Dropped  records : {len(dropped)}\n\n")

        if dropped:
            f.write("DROPPED RECORDS\n")
            f.write("-" * 40 + "\n")
            for rec, reason in dropped:
                f.write(f"  id={rec.get('id', 'unknown')}  reason={reason}\n")

        f.write("\nACCEPTED SAMPLE (first 10)\n")
        f.write("-" * 40 + "\n")
        for rec in accepted[:10]:
            years = sorted(rec["data_points"].keys()) if rec.get("data_points") else []
            f.write(
                f"  {rec['iso3']} | {rec['metric'][:50]:<50} | "
                f"years={years[0] if years else 'n/a'}–{years[-1] if years else 'n/a'} "
                f"({len(years)} pts)\n"
            )

    return path


def validate_and_load(records: list[dict], sector: str, collection_name: str | None = None) -> dict:
    table = _table_name(collection_name or sector)
    accepted, dropped = [], []

    for record in records:
        record = _normalize_country(record)
        ok, reason = _is_valid(record)
        if ok:
            accepted.append(record)
        else:
            dropped.append((record, reason))

    report_path = _write_report(sector, accepted, dropped)
    logger.info(
        "[%s] validation: %d accepted, %d dropped → report: %s",
        sector, len(accepted), len(dropped), report_path,
    )

    loaded = 0
    if accepted and POSTGRES_DSN:
        try:
            with psycopg2.connect(POSTGRES_DSN) as conn:
                with conn.cursor() as cur:
                    _ensure_table(cur, table)
                    loaded = _upsert_batch(cur, table, accepted)
                conn.commit()
            logger.info("[%s] upserted %d records into %s", sector, loaded, table)
        except Exception as exc:
            logger.error("[%s] PostgreSQL error: %s", sector, exc)
    elif not POSTGRES_DSN:
        logger.warning("[%s] POSTGRES_DSN not set — skipping DB load", sector)

    return {
        "sector": sector,
        "table": table,
        "accepted": len(accepted),
        "dropped": len(dropped),
        "loaded": loaded,
        "report": report_path,
    }
