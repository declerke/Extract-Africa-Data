"""
Water and agriculture indicators via World Bank WDI.
Source data originates from FAO AQUASTAT and WHO/UNICEF JMP —
the same underlying datasets, accessed through the stable WDI API.
"""
import logging
from constants import AFRICAN_ISO3
from config import START_YEAR, END_YEAR
from clean_transform import build_records
from validate import validate_and_load
from utils import wbgapi_to_rows

logger = logging.getLogger(__name__)

SECTOR = "aquastat"

INDICATORS = {
    "AG.LND.IRIG.AG.ZS": ("irrigation",   "share_of_agri_land",   "Irrigated agricultural land",             "% of agricultural land"),
    "SH.H2O.SMDW.ZS":    ("water_access", "safe_drinking_water",  "Access to safely managed drinking water", "% of population"),
    "ER.H2O.FWTL.ZS":    ("freshwater",   "annual_withdrawals",   "Annual freshwater withdrawals",           "% of internal resources"),
    "AG.LND.AGRI.ZS":    ("land",         "agricultural_share",   "Agricultural land",                       "% of land area"),
    "AG.LND.ARBL.ZS":    ("land",         "arable_share",         "Arable land",                             "% of land area"),
    "SH.STA.BASS.ZS":    ("sanitation",   "basic_access",         "Access to basic sanitation services",     "% of population"),
    "ER.H2O.INTR.PC":    ("freshwater",   "per_capita_resources", "Renewable internal freshwater per capita","cubic meters per capita"),
    "AG.YLD.CREL.KG":    ("agriculture",  "cereal_yield",         "Cereal yield",                            "kg per hectare"),
    "SH.H2O.BASW.ZS":    ("water_access", "basic_water",          "Access to basic drinking water services", "% of population"),
}


def extract() -> list[dict]:
    logger.info("[%s] fetching %d WDI water/agriculture indicators", SECTOR, len(INDICATORS))
    try:
        rows = wbgapi_to_rows(
            INDICATORS, AFRICAN_ISO3, START_YEAR, END_YEAR,
            ["World Bank WDI", "FAO AQUASTAT", "WHO/UNICEF JMP"],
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
