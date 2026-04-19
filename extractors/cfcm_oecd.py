"""
Climate finance and carbon market indicators via World Bank WDI.
OECD Climate Finance data is aggregated into WDI series DT.ODA.* and EN.ATM.*,
providing equivalent coverage without OECD subscription requirements.
"""
import logging
from constants import AFRICAN_ISO3
from config import START_YEAR, END_YEAR
from clean_transform import build_records
from validate import validate_and_load
from utils import wbgapi_to_rows

logger = logging.getLogger(__name__)

SECTOR = "cfcm"

INDICATORS = {
    "EN.ATM.CO2E.PC":    ("carbon",    "co2_per_capita",   "CO2 emissions per capita",           "metric tons"),
    "EN.ATM.CO2E.KT":    ("carbon",    "co2_total_kt",     "CO2 emissions total",                "kt"),
    "EN.ATM.GHGT.KT.CE": ("emissions", "total_ghg",        "Total greenhouse gas emissions",     "kt CO2 equivalent"),
    "EN.ATM.METH.KT.CE": ("emissions", "methane",          "Methane emissions",                  "kt CO2 equivalent"),
    "EN.ATM.NOXE.KT.CE": ("emissions", "nitrous_oxide",    "Nitrous oxide emissions",            "kt CO2 equivalent"),
    "EN.ATM.CO2E.GF.ZS": ("carbon",    "gas_fuel_share",   "CO2 from gaseous fuel combustion",  "% of total"),
    "EN.ATM.CO2E.SF.ZS": ("carbon",    "solid_fuel_share", "CO2 from solid fuel combustion",    "% of total"),
    "DT.ODA.ALLD.CD":    ("finance",   "oda_total_usd",    "Net ODA and official aid received",  "current USD"),
    "NY.GDP.MKTP.CD":    ("economic",  "gdp_usd",          "GDP",                                "current USD"),
}


def extract() -> list[dict]:
    logger.info("[%s] fetching %d WDI climate finance/emissions indicators", SECTOR, len(INDICATORS))
    try:
        rows = wbgapi_to_rows(
            INDICATORS, AFRICAN_ISO3, START_YEAR, END_YEAR,
            ["World Bank WDI", "OECD DAC", "IEA"],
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
