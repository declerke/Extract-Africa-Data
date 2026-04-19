import logging
from constants import AFRICAN_ISO3
from config import START_YEAR, END_YEAR
from clean_transform import build_records
from validate import validate_and_load
from utils import wbgapi_to_rows

logger = logging.getLogger(__name__)

SECTOR = "energy"

INDICATORS = {
    "EG.ELC.ACCS.ZS":   ("electricity",  "access",             "Access to electricity",                  "% of population"),
    "EG.FEC.RNEW.ZS":   ("renewables",   "final_consumption",  "Renewable energy consumption",           "% of total final energy"),
    "EG.ELC.RNEW.ZS":   ("renewables",   "electricity_output", "Renewable electricity output",           "% of total electricity"),
    "EG.USE.PCAP.KG.OE":("consumption",  "per_capita",         "Energy use per capita",                  "kg oil equivalent"),
    "EG.ELC.COAL.ZS":   ("electricity",  "coal_share",         "Electricity from coal",                  "% of total"),
    "EG.ELC.HYRO.ZS":   ("electricity",  "hydro_share",        "Electricity from hydropower",            "% of total"),
    "EG.ELC.NGAS.ZS":   ("electricity",  "gas_share",          "Electricity from natural gas",           "% of total"),
    "EG.ELC.RNWX.ZS":   ("electricity",  "renewables_ex_hydro","Electricity from renewables excl. hydro","% of total"),
    "EG.ELC.FOSL.ZS":   ("electricity",  "fossil_share",       "Electricity from fossil fuels",          "% of total"),
}


def extract() -> list[dict]:
    logger.info("[%s] fetching %d WDI indicators for %d countries", SECTOR, len(INDICATORS), len(AFRICAN_ISO3))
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
