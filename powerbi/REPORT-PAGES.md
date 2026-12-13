# Report pages

What each page of the Power BI report shows, and why. The report has five pages: a Home page for
navigation, then one page per stakeholder in [requirements](../docs/requirements.md). How to open
and refresh the report is in [Power BI setup](../docs/powerbi-setup.md).

## Shared across every data page

- **Navigation bar.** A tab bar at the top links the four data pages. Home doesn't have one,
  because its four large buttons already do that job.
- **Currency toggle.** Switches every money figure between GBP, the currency Maple keeps its
  books in, and USD, the currency its parent reports in. Ratios and counts don't change.
- **Filter panel.** One button opens a panel with Year (drillable to quarter and month), Country,
  Segment, and Category. Selections carry across pages, and one button clears them all.
- **KPI cards.** Every card shows its change against the same period last year, with an arrow
  and a green or red label. For measures where lower is better, such as Return Rate % or
  Slow-Moving Stock Value, the colors are reversed. Where a measure has no meaningful prior year,
  the card compares against a fixed target instead.

## Home

The landing page. It shows the company name, four buttons that open the data pages, the data
source, and the time of the last refresh. It's styled as a cover page (a full-page image with a dark overlay)
rather than a data page, because it's the first thing a visitor sees.

## Overview

**For:** the Managing Director. How are revenue and profit trending? Which countries and
segments contribute most?

| Visual | Shows |
|---|---|
| KPI cards | Net Revenue, Gross Profit, Gross Margin %, Average Order Value, Total Active Customers |
| Line chart | Revenue trend by month |
| Map | Net revenue by country, with gross margin and active customers in the tooltip |
| Donut | Net revenue by customer segment (Wholesale and Retail) |
| Bar chart | Top 7 product categories by net revenue |

## Sales

**For:** the Sales Manager. How large are orders? How often do customers come back? Which
products sell best?

Customers in the source data are anonymized IDs with no names, so a "top customers" list
wouldn't be readable. This page answers the customer questions by grouping customers into
loyalty tiers instead.

| Visual | Shows |
|---|---|
| KPI cards | Total Orders, Average Order Value, Repeat Purchase Rate, Return Rate %, Total Active Customers, Total Units Sold |
| Line chart | Units sold by month |
| Column chart | Orders by amount spent: Under 100, 100–500, 500–1,000, and over 1,000. The thresholds follow the currency toggle |
| Treemap | Units sold by category |
| Table | Sales by customer loyalty tier: One-Time (1 order), Occasional (2–4), Regular (5–10), and VIP (11+), each with customers, orders, average order value, and return rate |

## Inventory

**For:** the Inventory Manager. Which products are close to running out? Which aren't selling
and are tying up stock? How does demand change by season?

Stock movements relate only to date and product, so the Country and Segment filters don't
change this page's figures. Year and Category do.

| Visual | Shows |
|---|---|
| KPI cards | Stock Value On Hand, Stock On Hand, Avg Days of Stock Cover, Slow-Moving Stock Value, Total Units Sold, Seasonal Index |
| Line chart | Seasonal demand index by month: each month's units sold against the average month, across all years |
| Bar chart | Stock value and product count by stock cover tier: Healthy (under 180 days of cover), Elevated (180–365), Overstocked (over 365), and Slow-Moving (no sales in 90 days) |
| Donut | Top 5 categories by stock value on hand |
| Table | Inventory health by ABC class: products, stock value, share of stock, and slow-moving share for classes A, B, C, and No Sales. The classes are computed in dbt (ADR 28) |

## Financial Report

**For:** the Finance Manager. What is the gross margin by category? How much do customers owe,
and how much is overdue?

| Visual | Shows |
|---|---|
| KPI cards | Net Revenue, Gross Profit, Gross Margin %, Accounts Receivable, Overdue %, Days Sales Outstanding. Overdue % is compared against a 25% target and Days Sales Outstanding against 45 days |
| Line chart | Gross margin % by month, with the period's overall margin as a reference line |
| Donut | Top 5 categories by gross profit |
| Bar chart | Accounts receivable by order size tier |
| Table | Top 5 countries by accounts receivable, with each country's share of the total and its overdue % |

## KPI coverage

Every KPI in [requirements](../docs/requirements.md) has a DAX measure. Twelve of the fourteen
appear on a page:

| KPI | Page |
|---|---|
| Net revenue (GBP and USD) | Overview, Financial Report |
| Gross profit, gross margin % | Overview, Financial Report |
| Year-over-year growth % | Every KPI card's comparison label |
| Average order value | Overview, Sales |
| Repeat purchase rate | Sales |
| Return rate % | Sales |
| Days of stock cover | Inventory |
| Slow-moving stock value | Inventory |
| Seasonal index | Inventory |
| Accounts receivable and overdue % | Financial Report |

Two measures are in the model but not on a page. `Customer Revenue Change %` needs readable
customer names to be useful, and the loyalty tier table answers the "who is buying less"
question at the group level instead. `Product Pair Frequency` was left off to keep the Sales
page to cards and charts.

## Formatting

Every KPI shows one decimal place: money (`£#,0.0` or `$#,0.0`, following the currency
toggle), percentages (`0.0%`), and counts and indices (`#,0.0`).
