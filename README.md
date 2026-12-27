# ERP Analytics Pipeline

[![CI](https://github.com/MahammadHajiyev2024/erp-analytics-pipeline/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/MahammadHajiyev2024/erp-analytics-pipeline/actions/workflows/ci.yml)

End-to-end analytics pipeline: ERPNext REST API → Airflow → Databricks medallion lakehouse → dbt → Power BI.

> **Status:** All phases (0 to 12) are complete. The pipeline runs end to end: ERPNext holds two years of verified history plus a daily business simulator, and Airflow extracts it into a Databricks bronze layer and runs dbt, which builds the silver layer (7 staging models) and a gold constellation schema (4 dimensions, 4 facts, plus a product ABC classification table). A Power BI report (5 pages, 87 DAX measures, row-level security for two sales territories) sits on top.

## Overview

Maple Home & Gift Ltd is a UK-based online wholesaler of home decor and giftware, a company I
built for this project from the real, anonymized transactions in the UCI Online Retail II
dataset. Its sales history runs through a self-hosted ERPNext instance as Maple's books, kept in
British pounds (GBP) and reported in US dollars (USD) to a US parent company using daily FRED
exchange rates. A custom ELT pipeline pulls that data through ERPNext's REST API, loads it into
a Databricks lakehouse, and transforms it through bronze, silver, and gold layers with dbt to
feed Power BI dashboards. ERPNext and Airflow each run as their own Docker stack, and Airflow
runs the whole pipeline once a day, from the simulated business activity to the dbt build.

<sub><i>Maple Home &amp; Gift and its parent company are fictional, and all activity after the
historical period is simulated. The sales history itself is real, anonymized data (UCI Online
Retail II), with dates shifted forward. Costs are simulated.</i></sub>

## About Maple

Maple sells home decor and giftware: candle holders, kitchenware, Christmas decorations,
party goods. It has no physical shops, just an online store. Most customers are small
retailers and gift shops buying in bulk to resell, with a smaller number of individual buyers
mixed in. Maple has over 5,900 customers in 43 countries, mostly in the UK and the rest of
Europe. Sales peak every November, ahead of the holidays.

## Stakeholders, KPIs, and Scope

The dashboards serve four stakeholders: the Managing Director, Sales Manager, Inventory Manager,
and Finance Manager. Key KPIs include net revenue (in GBP and USD), gross margin, year-over-year
growth, average order value, days of stock cover, return rate, and accounts receivable.

Data is refreshed in a daily batch. Real-time data, forecasting, and full tax compliance are out of scope.

Detailed questions, KPI definitions, assumptions, scope, and constraints are in
[requirements](docs/requirements.md).


## Architecture

The design follows **Separation of Concerns**: each layer and component has a single responsibility.

![Architecture of the ERP analytics pipeline](docs/architecture.drawio.svg)

How data moves through each layer, and the rules each layer follows, are in
[architecture](docs/architecture.md).

The reasoning behind each choice is in [design decisions](docs/design-decisions.md).

Naming rules for tables, columns, and code are in [conventions](docs/conventions.md).

The star schema, with the grain of each table, is in [data model](docs/data-model.md).

## Dashboards

The Power BI report reads from the gold layer and has five pages. Home is the landing page
with navigation. Overview gives the Managing Director company-wide KPIs. Sales,
Inventory, and Financial Report each serve one manager. KPI cards show the change against
last year, or against a target where there's no prior-year data.

https://github.com/user-attachments/assets/4cade25b-9a4d-4824-9e0b-8fac862ede8b

---

<details>
<summary><b>Page Interactions and Currency Toggle</b> (10-Second Demo)</summary>
<br>

Moving between pages from the navigation bar, then switching every figure between GBP, the
currency Maple keeps its books in, and USD, the currency its US parent reports in. The
conversion uses daily FRED exchange rates.

<br>

https://github.com/user-attachments/assets/f46e1148-2aea-4953-99cc-0bef442420bf

</details>

---

<details>
<summary><b>Filter Panel</b> (18-Second Demo)</summary>
<br>

One panel filters the whole report by year, customer segment, country, and product category.
Selections carry across pages, and one button clears them all.

<br>

https://github.com/user-attachments/assets/229a5c10-d44c-4eb8-8fd4-75c389f10c6b

</details>

---

The report is published to the Power BI Service with a daily scheduled refresh after the
pipeline runs. It's saved in Power BI's text-based project format (PBIP) under
[`powerbi/`](powerbi/), so every visual and DAX measure is reviewable in git.

## Project Structure

```
bootstrap/    One-time load of historical data into ERPNext
simulator/    Generates daily business activity in ERPNext
extractors/   Pull data from the ERPNext and FRED APIs
loaders/      Write raw data to the Databricks bronze layer
dags/         Airflow DAG that runs the daily pipeline, from extraction to dbt build
dbt/          dbt project: silver and gold models and their tests
powerbi/      Power BI semantic model and report (PBIP format)
docker/       Docker setup for ERPNext and the Airflow image
notebooks/    Exploration of the source dataset
tests/        Unit tests for the Python code
docs/         Architecture, design decisions, and setup guides
common/       Code shared by several parts, such as the ERPNext API client
```

## Getting Started

Requirements: [Git](https://git-scm.com/), [uv](https://docs.astral.sh/uv/),
[Docker Desktop](https://www.docker.com/products/docker-desktop/), a
[Databricks](https://www.databricks.com/learn/free-edition) workspace, and
[Power BI Desktop](https://www.microsoft.com/power-platform/products/power-bi/desktop) (Windows)
to open the report.

```bash
git clone https://github.com/MahammadHajiyev2024/erp-analytics-pipeline.git
cd erp-analytics-pipeline
uv sync
cp .env.example .env   # then fill in your own values (on Windows: Copy-Item .env.example .env)
```

To start ERPNext (the first start creates the site, which takes a few minutes):

```bash
docker compose -f docker/erpnext/compose.yaml --env-file .env up -d
```

ERPNext then runs at http://localhost:8080. Log in as `Administrator` with the
`ERPNEXT_ADMIN_PASSWORD` from your `.env`. To stop it:

```bash
docker compose -f docker/erpnext/compose.yaml --env-file .env stop
```
First-time setup (company, fiscal year, and the pipeline's read-only user)
is described in [ERPNext setup](docs/erpnext-setup.md).

To set up the rest of the pipeline, follow these guides in order:

1. [ERPNext setup](docs/erpnext-setup.md): the company, fiscal years, and the pipeline's users.
2. [Bootstrap rules](docs/bootstrap-rules.md#loading): load the historical data into ERPNext.
3. [Databricks setup](docs/databricks-setup.md): the catalog and the bronze, silver, and gold
   schemas.
4. [Extraction and bronze](docs/extraction-and-bronze.md): run the extractors and loaders by
   hand once.
5. [dbt setup](docs/dbt-setup.md): build the silver and gold layers.
6. [Airflow setup](docs/airflow-setup.md): run the whole pipeline daily.
7. [Power BI setup](docs/powerbi-setup.md): open the report against your own workspace.

## Notable Engineering Decisions

The full reasoning for every decision is in [`docs/design-decisions.md`](docs/design-decisions.md).
These five are the best place to start.

- **ADR 28. Moved a slow Power BI ranking into dbt and measured the result.** The ABC table's
  DAX ranked every product against every other product, separately in every cell, and spent
  11.1 s per render. Ranking once in a tested dbt model cut the DAX query to 0.1 s, about 100×
  faster. The ADR also records the trade-off, since classes no longer re-rank under report filters.
- **ADR 23. CI runs as a separate, narrowly scoped Databricks user.** A leaked CI secret could
  read raw bronze data and write to a throwaway `ci` schema, but it can't touch silver or gold.
  Getting a working token for that user took two false starts before the real cause turned up,
  a token setting that quietly converted it to a format the SQL connector couldn't use. The ADR
  keeps the dead ends alongside the fix.
- **ADR 17. Keyset pagination with a watermark overlap for incremental extraction.** Offset
  pagination can skip rows when a background job rewrites records between pages, and ERPNext
  does that every hour. Paging by the indexed `name` column took about 0.1 s per page on 1.5M
  rows, compared with about 11 s when paging by `modified`.
- **ADR 18. Investigated a data-correctness red flag and ruled it out with evidence.** ERPNext
  rewrites old stock records in the background, which could have thrown off cost of sales. A
  comparison of all 69,965 rewritten rows showed the fields cost of sales depends on never
  changed. A dbt test now catches it if that ever stops being true.
- **ADR 22. Resolved a dependency conflict without forcing a downgrade.** A failed `uv lock`
  showed that dbt-databricks pins older Databricks libraries than the loaders need. Moving dbt
  into its own `uv` project let both sides keep the versions they require.

## Roadmap

- [x] Phase 0: Requirements analysis
- [x] Phase 1: Architecture and design
- [x] Phase 2: Environment setup
- [x] Phase 3: Continuous integration
- [x] Phase 4: Source system (ERPNext)
- [x] Phase 5: Bootstrap historical data
- [x] Phase 6: Business activity simulator
- [x] Phase 7: Databricks lakehouse setup
- [x] Phase 8: Extraction and bronze layer
- [x] Phase 9: Airflow orchestration
- [x] Phase 10: dbt silver and gold layers
- [x] Phase 11: Power BI reporting
- [x] Phase 12: Documentation and demo

## Data Sources

- Historical sales data: [UCI Online Retail II](https://archive.ics.uci.edu/dataset/502/online+retail+ii) (CC BY 4.0)
- Exchange rates (GBP to USD): [FRED](https://fred.stlouisfed.org/), Federal Reserve Bank of St. Louis

## Credits

Dashboard background: [Image by rawpixel.com on Magnific](https://www.magnific.com/free-photo/light-blue-3d-abstract-wave-pattern_11309895.htm).
This image is not covered by this repository's MIT License.

## License

The code is released under the [MIT License](LICENSE). The UCI Online Retail II data keeps its own
CC BY 4.0 license.
