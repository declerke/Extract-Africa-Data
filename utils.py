import re
import logging
import wbgapi as wb
from datetime import datetime, timezone

logger = logging.getLogger(__name__)


def parse_numeric(value):
    """Return float or None — never raises."""
    if value is None:
        return None
    try:
        f = float(value)
        return None if (f != f) else f  # NaN check
    except (TypeError, ValueError):
        return None


def normalize_header(header: str) -> str:
    """Lowercase, replace spaces/hyphens with underscores, strip non-alphanumeric."""
    h = header.strip().lower()
    h = re.sub(r"[\s\-]+", "_", h)
    h = re.sub(r"[^\w]", "", h)
    return h


def parse_year(value) -> int | None:
    """Accept int, float, or string year. Returns None on failure."""
    try:
        return int(float(str(value)))
    except (TypeError, ValueError):
        return None


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def slugify(text: str) -> str:
    """Convert indicator name to a URL/ID-safe slug."""
    t = text.lower().strip()
    t = re.sub(r"[^\w\s]", "", t)
    t = re.sub(r"\s+", "_", t)
    return t[:64]


def wbgapi_to_rows(
    indicators: dict,
    economies: list[str],
    start_year: int,
    end_year: int,
    sources: list[str],
    source_base: str = "https://data.worldbank.org/indicator/",
) -> list[dict]:
    """
    Fetch WDI indicators via wbgapi and return a flat list of row dicts
    ready for clean_transform.build_records().

    wbgapi returns a DataFrame with MultiIndex (economy, series) and integer
    year columns. This helper melts that to long format and maps indicator
    metadata from the caller's INDICATORS dict.

    indicators format:
        { "INDICATOR.CODE": (sub_sector, sub_sub_sector, label, unit), ... }
    """
    df = wb.data.DataFrame(
        list(indicators.keys()),
        economy=economies,
        time=range(start_year, end_year + 1),
        labels=False,
        numericTimeKeys=True,
    )
    df = df.reset_index()

    year_cols = [c for c in df.columns if isinstance(c, int)]
    df_long = df.melt(
        id_vars=["economy", "series"],
        value_vars=year_cols,
        var_name="year",
        value_name="value",
    )

    rows = []
    for _, row in df_long.iterrows():
        code = row["series"]
        if code not in indicators:
            continue
        sub, sub2, label, unit = indicators[code]
        rows.append({
            "iso3": str(row["economy"]).strip(),
            "indicator_code": code,
            "indicator_name": label,
            "sub_sector": sub,
            "sub_sub_sector": sub2,
            "unit": unit,
            "year": row["year"],
            "value": row["value"],
            "source_link": source_base + code,
            "sources": sources,
        })

    return rows
