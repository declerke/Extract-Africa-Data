import logging
from constants import AFRICAN_ISO3
from config import START_YEAR, END_YEAR
from clean_transform import build_records
from validate import validate_and_load
from utils import wbgapi_to_rows

logger = logging.getLogger(__name__)

SECTOR = "infrastructure"

INDICATORS = {
    "SP.URB.TOTL.IN.ZS": ("urbanization", "urban_population_pct",  "Urban population",                          "% of total population"),
    "SP.URB.GROW":        ("urbanization", "urban_growth_rate",     "Urban population growth rate",              "annual %"),
    "IT.NET.USER.ZS":     ("digital",      "internet_users_pct",    "Individuals using the Internet",            "% of population"),
    "IT.CEL.SETS.P2":     ("digital",      "mobile_subscriptions",  "Mobile cellular subscriptions",             "per 100 people"),
    "IS.ROD.PAVE.ZS":     ("transport",    "paved_roads_pct",       "Roads paved",                               "% of total roads"),
    "IS.AIR.PSGR":        ("transport",    "air_passengers",        "Air transport passengers carried",          "count"),
    "EG.ELC.ACCS.RU.ZS":  ("energy",       "rural_electricity_pct", "Access to electricity in rural areas",      "% of rural population"),
    "SH.STA.HYGN.ZS":     ("health",       "basic_hygiene_pct",     "Access to basic hygiene services",          "% of population"),
    "FB.BNK.CAPA.ZS":     ("finance",      "bank_account_pct",      "Account ownership at financial institution","% of population age 15+"),
}


def extract() -> list[dict]:
    logger.info("[%s] fetching %d WDI infrastructure/urbanization indicators", SECTOR, len(INDICATORS))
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
