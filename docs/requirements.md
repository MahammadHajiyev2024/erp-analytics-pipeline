# Requirements

Business requirements for the Maple Home & Gift analytics platform: who the dashboards serve,
what they need to know, how each answer is measured, and the project's scope.

## Stakeholders and key questions

| Stakeholder | Key questions |
|---|---|
| **Managing Director** | How are revenue and profit trending, in GBP and USD? How does performance compare with last year? Which countries and customer segments contribute most? |
| **Sales Manager** | Who are the top customers, and who is buying less? Which products sell best, and which are bought together? How large are orders, and how often do customers reorder? |
| **Inventory Manager** | Which products are close to running out? Which aren't selling and are tying up stock? How does demand change by season? |
| **Finance Manager** | What is the gross margin by category? How much do returns cost? How much do customers owe, and how much is overdue? |

## KPIs

| KPI | Definition | Data basis |
|---|---|---|
| Net revenue | Sum of invoice line net amounts, with returns subtracted | Real |
| Net revenue (USD) | Net amount × the GBP-to-USD rate on each posting date | Real, plus FRED rates |
| Gross profit | Net revenue − cost of goods sold | Assumed item costs |
| Gross margin % | Gross profit ÷ net revenue | Assumed costs and categories |
| Year-over-year growth % | Change in net revenue versus the same period last year | Real, once the full history is loaded |
| Customer revenue change % | A customer's revenue in the last 3 months versus the 3 months before | Mostly simulated |
| Product pair frequency | Number of invoices containing both products of a pair | Real |
| Average order value | Net revenue ÷ number of sales invoices | Real |
| Repeat purchase rate | Share of customers with more than one order in a period | Real, with longer history |
| Days of stock cover | Stock on hand ÷ average daily units sold (last 30 days) | Simulated stock |
| Slow-moving stock value | Value of stock with no sales in the last 90 days | Simulated stock |
| Seasonal index | A month's units sold ÷ the average month's units sold | Real, with 12+ months |
| Return rate % | Value of returns ÷ value of sales before returns | Real |
| Accounts receivable | Unpaid invoice amounts, minus refunds not yet paid out | Simulated payments |
| Overdue % | Unpaid invoices due before the last sale date ÷ all unpaid invoices. Refunds are left out of both | Simulated payments |

All KPIs follow the same rules: revenue excludes tax, only submitted documents count, dates are
posting dates, and returns are subtracted from revenue.

**Assumptions.** The source data has no costs, product categories, customer segments, stock
levels, or payments. Item costs and categories are derived by stated rules, customers are
segmented into Wholesale and Retail by order size, and stock and payments are simulated. Every
KPI that depends on an assumption is labeled as such.

## Objectives

**Data engineering:** build an automated ELT pipeline that extracts ERP data through a REST API,
loads it into a Databricks lakehouse, and transforms it through bronze, silver, and gold layers
into a tested, documented star schema.

**Business intelligence:** deliver Power BI dashboards that answer the key questions of four
stakeholders, using clearly defined KPIs reported in GBP and USD.

## Data engineering specifications

- **Data sources:** extract from ERPNext through its REST API, plus daily exchange rates from FRED.
- **Incremental loading:** each run extracts only records created or changed since the last run.
- **Data quality:** resolve data quality issues in the silver layer (duplicates, cancellations,
  non-product codes, missing customers), enforced by automated tests at each layer.
- **Integration:** combine ERP transactions and exchange rates into a single star schema designed
  for analysis.
- **History:** keep raw data unchanged in bronze, and track changes to key customer attributes
  (territory and segment) over time in gold.
- **Automation:** run the full pipeline daily, with retries and a status summary after each run.
- **Security:** read-only API access, with no credentials stored in the repository.
- **Documentation:** document the data model, KPI definitions, and design decisions for both
  business users and engineers.

## Scope and constraints

| Area | Decision |
|---|---|
| Data freshness | Daily batch updates |
| History | One month loaded and verified first, then the full two-year history (28 November 2023 to 5 December 2025, after the date shift) |
| Currency | Books in GBP; reporting in GBP and USD |
| Access | Sales views can be restricted by territory (row-level security) |
| Infrastructure | Runs on a 16 GB laptop with free services (Databricks Free Edition, Power BI Desktop) |

**Out of scope:** real-time data, manufacturing, HR and payroll, forecasting and machine learning,
full VAT and international tax compliance, and multiple companies or warehouses.

## Data assessment

Each question was checked against the available data before the KPIs were defined.

| Verdict | Questions |
|---|---|
| Answerable from real data | Best-selling products and product pairs; average order size; cost of returns |
| Answerable with assumptions | Revenue and profit trends; gross margin by category; customer segments |
| Answerable with simulated data | Customers buying less; stock running low; slow-moving stock; amounts owed and overdue |
| Requires the full history | Year-over-year comparison; seasonal demand; reorder frequency |

The full exploration is in [the exploration notebook](../notebooks/01_explore_online_retail.ipynb).
