import logging
from utils import parse_numeric, parse_year, slugify, utc_now
from constants import ISO3_TO_NAME

logger = logging.getLogger(__name__)


def build_records(rows: list[dict], sector: str) -> list[dict]:
    """
    Convert a list of flat row dicts into standardized record documents.

    Expected keys per row:
        iso3, indicator_code, indicator_name, sub_sector, sub_sub_sector,
        unit, year, value, source_link, sources

    Returns one record per (iso3, indicator_code) pair with all years
    collapsed into data_points.
    """
    if not rows:
        logger.warning("[%s] build_records received empty row list", sector)
        return []

    grouped: dict[tuple, dict] = {}

    for row in rows:
        iso3 = str(row.get("iso3", "")).strip().upper()
        indicator_code = str(row.get("indicator_code", "")).strip()

        if not iso3 or not indicator_code:
            continue

        key = (iso3, indicator_code)

        if key not in grouped:
            country_name = ISO3_TO_NAME.get(iso3, iso3)
            code_slug = indicator_code.replace(".", "_").lower()
            record_id = f"{sector}_{iso3}_{code_slug}"

            grouped[key] = {
                "id": record_id,
                "country": country_name,
                "iso3": iso3,
                "serial": indicator_code,
                "sector": sector,
                "sub_sector": str(row.get("sub_sector", "")).strip(),
                "sub_sub_sector": str(row.get("sub_sub_sector", "")).strip(),
                "metric": str(row.get("indicator_name", "")).strip(),
                "unit": str(row.get("unit", "")).strip(),
                "data_points": {},
                "source_link": str(row.get("source_link", "")).strip(),
                "sources": row.get("sources", []),
                "created_at": utc_now(),
                "updated_at": utc_now(),
            }

        year = parse_year(row.get("year"))
        value = parse_numeric(row.get("value"))

        if year is not None and value is not None:
            grouped[key]["data_points"][year] = value

    records = list(grouped.values())
    logger.info("[%s] build_records → %d records from %d input rows", sector, len(records), len(rows))
    return records
