import logging
from constants import AFRICAN_ISO3
from config import START_YEAR, END_YEAR
from clean_transform import build_records
from validate import validate_and_load
from utils import wbgapi_to_rows

logger = logging.getLogger(__name__)

SECTOR = "adaptation"

INDICATORS = {
    "EN.CLC.MDAT.ZS":   ("climate",    "mean_temperature",  "Mean annual temperature",                 "degrees Celsius"),
    "EN.CLC.PRCP.IN":   ("climate",    "precipitation",     "Average annual precipitation",            "mm"),
    "SP.DYN.LE00.IN":   ("health",     "life_expectancy",   "Life expectancy at birth",                "years"),
    "SH.DYN.MORT":      ("health",     "child_mortality",   "Mortality rate under-5",                  "per 1,000 live births"),
    "SI.POV.DDAY":      ("poverty",    "extreme_poverty",   "Poverty headcount ratio at $2.15/day",    "% of population"),
    "DT.ODA.ODAT.GN.ZS":("finance",   "oda_pct_gni",       "Net ODA received as % of GNI",            "%"),
    "NY.GDP.MKTP.KD.ZG":("economic",  "gdp_growth",        "GDP growth",                              "annual %"),
    "SP.POP.TOTL":      ("population", "total",             "Total population",                        "count"),
    "SM.POP.NETM":      ("population", "net_migration",     "Net migration",                           "count"),
}


def extract() -> list[dict]:
    logger.info("[%s] fetching %d WDI adaptation/resilience indicators", SECTOR, len(INDICATORS))
    try:
        rows = wbgapi_to_rows(INDICATORS, AFRICAN_ISO3, START_YEAR, END_YEAR, ["World Bank WDI"])
        logger.info("[%s] raw rows fetched: %d", SECTOR, len(rows))
        return rows
    except Exception as exc:
        logger.error("[%s] extraction failed: %s", SECTOR, exc)
        return []


def run():
    rows = extract()
    records = build_records(rows, SECTOR)
    return validate_and_load(records, SECTOR)
