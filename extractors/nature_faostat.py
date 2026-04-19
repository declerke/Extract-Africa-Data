"""
Nature and biodiversity indicators via World Bank WDI.
WDI sources these from FAO Global Forest Resources Assessment and IUCN Red List —
the same underlying data referenced by FAOSTAT domain RL (Land Use).
"""
import logging
from constants import AFRICAN_ISO3
from config import START_YEAR, END_YEAR
from clean_transform import build_records
from validate import validate_and_load
from utils import wbgapi_to_rows

logger = logging.getLogger(__name__)

SECTOR = "nature"

INDICATORS = {
    "AG.LND.FRST.ZS":  ("forest",          "area_pct",           "Forest area",                         "% of land area"),
    "AG.LND.FRST.K2":  ("forest",          "area_sqkm",          "Forest area",                         "sq km"),
    "EN.BIR.THRD.NO":  ("biodiversity",    "threatened_birds",   "Bird species threatened",             "count"),
    "EN.FSH.THRD.NO":  ("biodiversity",    "threatened_fish",    "Fish species threatened",             "count"),
    "EN.MAM.THRD.NO":  ("biodiversity",    "threatened_mammals", "Mammal species threatened",           "count"),
    "EN.HPT.THRD.NO":  ("biodiversity",    "threatened_plants",  "Plant species threatened",            "count"),
    "ER.LND.PTLD.ZS":  ("protected_areas", "terrestrial_pct",   "Terrestrial protected areas",         "% of total land area"),
    "ER.MRN.PTMR.ZS":  ("protected_areas", "marine_pct",        "Marine protected areas",              "% of territorial waters"),
    "AG.LND.TOTL.K2":  ("land",            "total_area",        "Land area",                           "sq km"),
}


def extract() -> list[dict]:
    logger.info("[%s] fetching %d WDI nature/biodiversity indicators", SECTOR, len(INDICATORS))
    try:
        rows = wbgapi_to_rows(
            INDICATORS, AFRICAN_ISO3, START_YEAR, END_YEAR,
            ["World Bank WDI", "FAO FRA", "IUCN Red List"],
        )
        logger.info("[%s] raw rows fetched: %d", SECTOR, len(rows))
        return rows
    except Exception as exc:
        logger.error("[%s] extraction failed: %s", SECTOR, exc)
        return []


def run():
    rows = extract()
    records = build_records(rows, SECTOR)
    return validate_and_load(records, SECTOR)
