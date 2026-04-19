import logging
from constants import AFRICAN_ISO3
from config import START_YEAR, END_YEAR
from clean_transform import build_records
from validate import validate_and_load
from utils import wbgapi_to_rows

logger = logging.getLogger(__name__)

SECTOR = "mining"

INDICATORS = {
    "TX.VAL.MMTL.ZS.UN": ("trade",     "ores_metals_exports", "Ores and metals exports",           "% of merchandise exports"),
    "TX.VAL.FUEL.ZS.UN":  ("trade",     "fuel_exports",        "Fuel exports",                      "% of merchandise exports"),
    "NV.IND.MANF.ZS":     ("industry",  "manufacturing_va",    "Manufacturing value added",          "% of GDP"),
    "NV.IND.TOTL.ZS":     ("industry",  "industry_va",         "Industry value added",               "% of GDP"),
    "NY.GDP.MINR.RT.ZS":  ("resources", "mineral_rents",       "Mineral rents",                     "% of GDP"),
    "NY.GDP.COAL.RT.ZS":  ("resources", "coal_rents",          "Coal rents",                        "% of GDP"),
    "NY.GDP.NGAS.RT.ZS":  ("resources", "natural_gas_rents",   "Natural gas rents",                 "% of GDP"),
    "NY.GDP.PETR.RT.ZS":  ("resources", "oil_rents",           "Oil rents",                         "% of GDP"),
    "NY.GDP.TOTL.RT.ZS":  ("resources", "total_natural_rents", "Total natural resources rents",     "% of GDP"),
}


def extract() -> list[dict]:
    logger.info("[%s] fetching %d WDI mining/resources indicators", SECTOR, len(INDICATORS))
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
