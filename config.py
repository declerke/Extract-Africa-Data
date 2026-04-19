import os
from dotenv import load_dotenv

load_dotenv()

POSTGRES_DSN = os.getenv("POSTGRES_DSN")
REPORTS_DIR = os.getenv("REPORTS_DIR", "reports")
HTTP_TIMEOUT = int(os.getenv("HTTP_TIMEOUT", "180"))

START_YEAR = 2000
END_YEAR = 2023

YEAR_RANGE = list(range(START_YEAR, END_YEAR + 1))
