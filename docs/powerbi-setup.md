# Power BI setup

How to open the report, point it at your own Databricks workspace, check row-level security,
and (optionally) publish it with a daily refresh. The page-by-page visual spec is in
[`powerbi/REPORT-PAGES.md`](../powerbi/REPORT-PAGES.md). The reasoning behind the semantic model
is in ADR 12 and ADR 28 in [design decisions](design-decisions.md).

## 1. What's in `powerbi/`

The report is saved in Power BI's project format (PBIP), which stores the report as plain text
files instead of one binary `.pbix`. That's what makes every measure and visual reviewable in git.

```
powerbi/
  erp-analytics.pbip               Open this file in Power BI Desktop
  erp-analytics.SemanticModel/     Tables, relationships, measures, and roles (TMDL files)
    definition/tables/             One file per table; _Measures.tmdl holds most DAX measures
    definition/roles/              The two row-level security roles
  erp-analytics.Report/            Pages, visuals, bookmarks, and images
  REPORT-PAGES.md                  What each page shows and why
```

The data itself is not in the repo. Power BI's local data cache (`.pbi/cache.abf`) is
gitignored, so a fresh clone opens with the model's structure but no rows until you refresh it
(step 3).

Every table loads in **Import** mode: Power BI copies the gold tables into its own in-memory
model on refresh, so slicing and filtering stay fast and never hit the SQL warehouse. Most tables
come from the `gold` schema. A few small ones (`Currency`, `ABC Classes`, `Order Tiers`, and
similar) are calculated tables built inside the model to drive slicers and groupings, so they need
no source at all.

## 2. Before you open it

- [Power BI Desktop](https://www.microsoft.com/power-platform/products/power-bi/desktop)
  (Windows only).
- A Databricks workspace with the gold layer built. Run the pipeline once, or run
  `dbt build` by hand as described in [dbt setup](dbt-setup.md).
- Your workspace's **server hostname** and **HTTP path**. In Databricks, go to SQL Warehouses,
  pick the warehouse, then open the Connection details tab. These are the same values as
  `DATABRICKS_HOST` and `DATABRICKS_HTTP_PATH` in your `.env`.

## 3. Point the report at your workspace

Every Databricks query in the model holds this project's own server hostname and HTTP path,
so on a different workspace you have to swap them once.

1. Open `powerbi/erp-analytics.pbip`. If a refresh starts and fails right away, cancel it.
2. Go to **Home > Transform data > Data source settings**.
3. Select the Databricks source (it starts with `dbc-8b7757af-2651.cloud.databricks.com`),
   click **Change Source**, and enter your own server hostname and HTTP path. All the
   Databricks queries share this one source, so this single change updates every one of them.
4. Still in Data source settings, click **Edit Permissions > Edit** and sign in. A Databricks
   personal access token is the simplest option for local use.
5. Close the dialog and click **Home > Refresh**. The first load takes a minute or two.

The queries also look for a catalog named `erp_analytics`. If yours has a different name,
open **Transform data**, and in each Databricks query's **Advanced Editor** change
`Name="erp_analytics"` to your catalog's name.

## 4. Check row-level security

The model has two roles that limit the report to one sales territory, each filtering
`dim_customer[country]`:

| Role | Sees customers in |
|---|---|
| Sales Manager - UK | United Kingdom |
| Sales Manager - France | France |

To test them in Desktop, go to **Modeling > View as**, tick a role, and click OK. Customer-based
figures (revenue, orders, receivables) shrink to that country. Inventory figures don't change,
because stock isn't tied to a customer. Click **Stop viewing** to go back.

Roles only restrict viewers once the report is published (step 5). In Desktop, you always see
everything unless you use View as.

## 5. Publish and refresh daily (optional)

Desktop never refreshes on its own. To keep the numbers current without opening Desktop,
publish the report to the Power BI Service and give it a schedule.

1. **Home > Publish**, then choose a workspace. This needs a Power BI account. Sharing the
   report with other people also needs a Pro or Premium Per User licence.
2. In the Service, open the workspace, find the **semantic model** (not the report), and go
   to **Settings**.
3. Under **Data source credentials**, click **Edit credentials** and sign in to Databricks.
   Databricks is a cloud source, so no on-premises gateway is needed.
4. Under **Refresh**, turn on scheduled refresh and pick a time after the pipeline finishes.
   The Airflow DAG is scheduled for 06:00 UTC, and because it uses `catchup=False` a missed run
   happens as soon as the containers start. If you start Docker in the morning, a refresh around
   an hour later gives the pipeline time to finish.
5. To use row-level security, open the semantic model's **Security** page and add people to
   each role.

If the credentials were set with OAuth, the sign-in can expire after a long gap without use,
and scheduled refreshes then fail until you sign in again (step 3). A Databricks personal access
token lasts until its own expiry date, which you choose when you create it.

The `Last Refreshed` label on the report shows when the model last loaded data. It's converted
with a fixed UTC−6 offset (US Central Standard Time), so it reads one hour off during daylight
saving time.

## 6. Editing the model by hand

TMDL files can be edited in any text editor, which is how some changes in this project were made.
Two rules keep that safe:

- **Close Power BI Desktop first.** Desktop keeps the model in memory and writes it back over
  your edits when it saves.
- **Expect noise in `git diff`.** Desktop rewrites files with Windows line endings and adds or
  removes trailing newlines even when nothing changed. To see only real edits, use
  `git diff --ignore-cr-at-eol`, and restore files that only have line-ending changes before you
  commit.

## Troubleshooting

- **The report opens with empty visuals.** Expected on a fresh clone, because the data cache isn't
  committed. Refresh (step 3).
- **Refresh fails with a credentials or "couldn't authenticate" error.** The sign-in is missing or
  expired. Go back to Data source settings (Desktop) or Data source credentials (Service) and sign
  in again.
- **Refresh fails with "table not found" or a missing column.** The gold layer is incomplete or
  out of date. Run `dbt build` and refresh again.
- **Refresh is slow or times out at the start.** Databricks Free Edition stops the SQL warehouse
  when it's idle. The first query waits for it to start. Retry after a minute.
