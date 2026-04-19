# 🌍 ExtractAfricaData: Multi-Sector Climate & Development Pipeline for Africa

**ExtractAfricaData** is a production-grade data ingestion pipeline designed to bridge the gap between fragmented public data sources and a clean, queryable PostgreSQL database covering climate, energy, water, biodiversity, and development indicators across all 54 African countries.

---

## 🎯 Project Goal

Africa's climate and development data is scattered across dozens of APIs, each with different country names, column formats, and coverage gaps. This pipeline solves that problem by extracting data from the World Bank World Development Indicators (WDI) across seven thematic sectors, standardizing every record into a canonical schema, validating data quality, and loading clean records into PostgreSQL — with a generated validation report per sector documenting what was accepted, what was dropped, and why.

The result is a unified, analysis-ready dataset spanning 54 African countries, 63 indicators, and 24 years (2000–2023).

---

## 🧬 System Architecture

1. **Extraction** — `extractors/` — Seven sector-specific modules fetch data from the World Bank WDI API via `wbgapi`. Each extractor targets 9 indicators, 53+ African economies, and the 2000–2023 time range in a single API call.
2. **Transformation** — `clean_transform.py` — Raw wide-format DataFrames are melted to long format, grouped by (country, indicator), and collapsed into standardized record documents with `data_points` keyed by year.
3. **Validation** — `validate.py` — Each record is checked for required fields, valid African ISO3 codes, and non-empty data. Invalid records are logged to a sector validation report. Valid records are upserted into PostgreSQL with `ON CONFLICT DO UPDATE` for idempotency.
4. **Orchestration** — `main.py` — Click CLI supports single-sector runs (`run-sector`) or parallel multi-sector execution (`run-all --workers N`).

---

## 🛠️ Technical Stack

| Layer | Tool | Version |
|---|---|---|
| **Language** | Python | 3.11 |
| **API Client** | wbgapi | 1.0.14 |
| **Data Processing** | pandas | 2.1.4 |
| **Database Driver** | psycopg2-binary | 2.9.11 |
| **CLI Framework** | Click | 8.3.2 |
| **Database** | PostgreSQL | 15 |
| **Environment** | Docker | postgres:15-alpine |
| **Dependency Management** | uv | 0.11.6 |
| **Data Source** | World Bank WDI | — |

---

## 📊 Performance & Results

- **68,688** raw API rows processed across 7 sectors
- **2,862** standardized records built from raw rows
- **2,729** records accepted and loaded into PostgreSQL (95.4% acceptance rate)
- **133** records correctly dropped — fragile/conflict states with no WB data coverage, landlocked countries missing marine indicators
- **7** validation reports generated (one per sector, timestamped)
- **7** PostgreSQL tables created under the `scrapper` schema
- **24 years** of time-series data per indicator (2000–2023)
- **54** African countries targeted; 53 with World Bank data coverage

| Sector | Table | Accepted | Dropped |
|---|---|---|---|
| Energy | `scrapper.energy_data` | 468 | 9 |
| Water & Agriculture | `scrapper.aquastat_data` | 422 | 55 |
| Nature & Biodiversity | `scrapper.nature_data` | 461 | 16 |
| Adaptation & Resilience | `scrapper.adaptation_data` | 416 | 8 |
| Climate Finance & Carbon | `scrapper.cfcm_data` | 106 | 0 |
| Mining & Resources | `scrapper.mining_data` | 465 | 12 |
| Infrastructure | `scrapper.infrastructure_data` | 391 | 33 |
| **Total** | | **2,729** | **133** |

---

## 📸 Database Output

![DBeaver — scrapper schema with adaptation_data table](assets/dbeaver_screenshot.png)
*DBeaver connected to the `africadata` PostgreSQL database. Left panel shows all 7 tables loaded under the `scrapper` schema. Main panel shows `adaptation_data` open — 416 rows with the full canonical schema: id, country, iso3, serial, sector, sub_sector, sub_sub_sector, metric, unit, data_points (JSONB), source_link, sources, created_at, updated_at.*

---

## 🌍 Sector & Indicator Coverage

| Sector | Sub-sectors | Sample Indicators |
|---|---|---|
| **Energy** | electricity, renewables, consumption | Access to electricity, Renewable electricity output, Energy use per capita |
| **Water & Agriculture** | irrigation, water access, freshwater, sanitation | Irrigated agricultural land, Safe drinking water access, Cereal yield |
| **Nature & Biodiversity** | forest, biodiversity, protected areas | Forest area (% of land), Threatened mammal species, Marine protected areas |
| **Adaptation & Resilience** | climate, health, poverty, economic | Mean annual temperature, Life expectancy, Poverty headcount at $2.15/day |
| **Climate Finance & Carbon** | carbon, emissions, finance | CO2 per capita, Total GHG emissions, Net ODA received |
| **Mining & Resources** | trade, industry, resource rents | Ores & metals exports, Mineral rents, Oil rents |
| **Infrastructure** | urbanization, digital, transport | Internet users, Mobile subscriptions, Urban population growth |

---

## 🧠 Key Design Decisions

- **wbgapi over raw HTTP requests:** `wbgapi` handles WDI pagination, country code resolution, and rate limiting internally. A single `wb.data.DataFrame()` call replaces hundreds of paginated API requests — no manual retry logic required.
- **JSONB data_points column:** Storing time-series values as `{year: value}` JSONB rather than one row per year-value pair reduces table row counts by ~24× and keeps each record self-contained. Trade-off: requires view creation for BI tools that expect flat rows.
- **Indicator-code-based record IDs:** Record IDs use the WDI indicator code (`sector_ISO3_eg_elc_accs_zs`) rather than a slugified name. This guarantees uniqueness even when two indicators share the same human-readable label.
- **Melt before transform:** wbgapi returns a wide DataFrame (economy × series index, integer year columns). A `pd.melt()` step normalizes this to long format before `build_records()` — keeping the transform layer source-agnostic.
- **Workers=1 for initial load:** Concurrent table creation (`CREATE TABLE IF NOT EXISTS` across parallel threads) can cause race conditions in PostgreSQL. Initial run uses `--workers 1`; subsequent runs with any `--workers` value are safe because upserts are idempotent.

---

## 📂 Project Structure

```text
extractafricadata/
├── main.py               # CLI entry point: run-sector / run-all
├── config.py             # Environment variables and year range config
├── constants.py          # 54 African ISO3 codes and country normalization map
├── clean_transform.py    # build_records() — raw rows → standardized record dicts
├── validate.py           # Validation, PostgreSQL upsert, validation report writer
├── utils.py              # wbgapi_to_rows() helper + type/date parsers
├── requirements.txt
├── .env.example
├── .gitignore
├── extractors/
│   ├── energy_data.py    # WDI EG.* — electricity access, renewables, fossil fuels
│   ├── aquastat.py       # WDI AG.*, SH.H2O.*, ER.H2O.* — water and agriculture
│   ├── nature_faostat.py # WDI AG.LND.FRST.*, EN.*THRD.* — forest, biodiversity
│   ├── wdi_adaptation.py # WDI EN.CLC.*, SP.DYN.* — climate adaptation, resilience
│   ├── cfcm_oecd.py      # WDI EN.ATM.* — emissions, climate finance
│   ├── mining.py         # WDI TX.VAL.MMTL.*, NY.GDP.*RT.* — mining, resource rents
│   └── infra_data.py     # WDI SP.URB.*, IT.NET.* — infrastructure, urbanization
├── reports/              # Generated validation reports (gitignored)
└── assets/
    └── dbeaver_screenshot.png
```

---

## ⚙️ Installation & Setup

**Prerequisites:** Python 3.10+, Docker, PostgreSQL (or use the Docker setup below)

**1. Clone and enter the project**
```bash
git clone https://github.com/declerke/Extract-Africa-Data.git
cd Extract-Africa-Data
```

**2. Create virtual environment and install dependencies**
```bash
uv venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
uv pip install -r requirements.txt
```

**3. Start PostgreSQL with Docker**
```bash
docker run -d \
  --name extractafricadata_pg \
  -e POSTGRES_USER=africa \
  -e POSTGRES_PASSWORD=africa123 \
  -e POSTGRES_DB=africadata \
  -p 5433:5432 \
  postgres:15-alpine
```

**4. Configure environment**
```bash
cp .env.example .env
# .env is pre-configured for the Docker setup above — no edits needed
```

**5. Run the pipeline**
```bash
# Single sector
python main.py run-sector --sector energy

# All sectors (recommended: workers=1 on first run)
python main.py run-all --workers 1
```

**Service endpoints**

| Service | Host | Port | Credentials |
|---|---|---|---|
| PostgreSQL | localhost | 5433 | africa / africa123 |

**Available sector keys:** `energy`, `aquastat`, `nature`, `adaptation`, `cfcm`, `mining`, `infrastructure`

---

## 🎓 Skills Demonstrated

- **Multi-source API ingestion** — `wbgapi` client fetching 63 WDI indicators across 54 countries and 24 years in a single batch call per sector
- **ETL pipeline design** — clean separation of extraction, transformation, validation, and load layers across modular Python files
- **Data standardization** — canonical country normalization, ISO3 validation, and consistent record schema across heterogeneous source indicators
- **PostgreSQL upsert pattern** — `INSERT ... ON CONFLICT DO UPDATE` for fully idempotent loads; safe to re-run without creating duplicates
- **JSONB time-series storage** — storing multi-year indicator values as structured JSONB rather than EAV rows
- **Data quality reporting** — per-sector validation reports with accepted/dropped record counts and drop reasons
- **Parallel execution** — `concurrent.futures.ThreadPoolExecutor` for multi-sector parallel pipeline runs
- **CLI design with Click** — `run-sector` and `run-all` commands with options and formatted terminal summaries
- **Dockerized database** — PostgreSQL 15 on Docker with persistent named container
- **Environment management** — `uv` for dependency management, `.env` for credentials, `.gitignore` for secrets
