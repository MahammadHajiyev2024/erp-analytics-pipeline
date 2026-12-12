# Gold data model

The gold layer is a constellation schema: four fact tables sharing conformed dimensions.

```mermaid
erDiagram
    dim_date ||--o{ fact_sales : "posting date"
    dim_customer ||--o{ fact_sales : "bought by"
    dim_product ||--o{ fact_sales : "sold"
    dim_date ||--o{ fact_purchases : "posting date"
    dim_supplier ||--o{ fact_purchases : "supplied by"
    dim_product ||--o{ fact_purchases : "purchased"
    dim_date ||--o{ fact_stock_movements : "posting date"
    dim_product ||--o{ fact_stock_movements : "moved"
    dim_date ||--o{ fact_receivables : "due date"
    dim_customer ||--o{ fact_receivables : "owed by"
    dim_product ||--|| dim_product_abc : "classified as"

    fact_sales {
        int date_key FK
        int customer_key FK
        int product_key FK
        string invoice_id
        boolean is_return
        decimal quantity
        decimal net_amount_gbp
        decimal net_amount_usd
        decimal cost_amount_gbp
        decimal cost_amount_usd
    }
    fact_purchases {
        int date_key FK
        int supplier_key FK
        int product_key FK
        string invoice_id
        decimal quantity
        decimal amount_gbp
        decimal amount_usd
    }
    fact_stock_movements {
        int date_key FK
        int product_key FK
        string voucher_type
        decimal quantity_change
        decimal balance_quantity
        decimal value_change_gbp
        decimal value_change_usd
    }
    fact_receivables {
        int due_date_key FK
        int customer_key FK
        string invoice_id
        decimal invoice_amount_gbp
        decimal invoice_amount_usd
        decimal outstanding_amount_gbp
        decimal outstanding_amount_usd
        boolean is_overdue
    }
    dim_date {
        int date_key PK
        date date
        int month
        int quarter
        int year
        boolean is_weekend
    }
    dim_customer {
        int customer_key PK
        string customer_id
        string customer_name
        string country
        string segment
        date valid_from
        date valid_to
        boolean is_current
    }
    dim_product {
        int product_key PK
        string product_id
        string product_name
        string category
        boolean is_stock_item
    }
    dim_product_abc {
        int product_key PK
        decimal revenue_12m_gbp
        decimal cumulative_share
        int abc_sort
        string abc_class
    }
    dim_supplier {
        int supplier_key PK
        string supplier_id
        string supplier_name
    }
```

## Tables and grain

| Table | Grain (one row per...) | Supports |
|---|---|---|
| `fact_sales` | Sales invoice line, including return lines | Revenue, margin, order value, returns, product pairs |
| `fact_purchases` | Purchase Invoice line | Purchasing and restocking |
| `fact_stock_movements` | Stock ledger entry | Stock levels, days of cover, slow-moving stock |
| `fact_receivables` | Sales invoice (current state) | Amounts owed and overdue |
| `dim_date` | Calendar day | All time-based analysis |
| `dim_customer` | Customer version (SCD Type 2) | Customer, country, and segment analysis |
| `dim_product` | Product (SCD Type 1) | Product and category analysis |
| `dim_product_abc` | Product (rebuilt in full each run) | ABC class on trailing-12-month net revenue (ADR 28) |
| `dim_supplier` | Supplier | Supplier analysis |

## Key decisions

- **History:** `dim_customer` tracks changes over time (SCD Type 2), so each sale keeps the
  customer's territory and segment at the time of sale. `dim_product` keeps only current values.
- **Revenue versus receivables:** revenue uses net amounts (excluding VAT); receivables use
  invoice totals, because customers owe the full amount.
- **Exchange rates:** amounts are converted to USD at the FRED rate on the posting date; on
  weekends and holidays, the most recent earlier rate is used.
- **Product pairs** are derived from `fact_sales`, using `invoice_id` to find products sold together.
- **ABC class** lives in its own table, `dim_product_abc`, one row per `dim_product` row.
  It ranks products company-wide on net revenue over the 12 months before the latest sale:
  A up to 80% cumulative share, B up to 95%, C after that, and No Sales for products with no
  net revenue. It's a separate full-refresh table because `dim_product` is incremental and
  would never re-classify existing products.

## Source-to-target mapping (key columns)

| Target column | Source (ERPNext doctype and field) | Rule |
|---|---|---|
| `fact_sales.quantity` | Sales Invoice Item: `qty` | Submitted invoices only (`docstatus = 1`) |
| `fact_sales.net_amount_gbp` | Sales Invoice Item: `net_amount` | Excludes VAT |
| `fact_sales.is_return` | Sales Invoice: `is_return` | Return lines carry negative amounts |
| `fact_sales.cost_amount_gbp` | Sales Invoice Item: `qty` × `incoming_rate` | Cost at the time of sale |
| `fact_sales.net_amount_usd` | `net_amount` × FRED rate | Rate on the posting date, or the most recent earlier rate |
| `fact_stock_movements.quantity_change` | Stock Ledger Entry: `actual_qty` | Positive in, negative out |
| `fact_stock_movements.balance_quantity` | Stock Ledger Entry: `qty_after_transaction` | Stock after the movement |
| `fact_stock_movements.value_change_usd` | `stock_value_difference` × FRED rate | Rate on the posting date, or the most recent earlier rate |
| `fact_receivables.outstanding_amount_gbp` | Sales Invoice: `outstanding_amount` | Includes VAT |
| `fact_receivables.invoice_amount_usd` | `grand_total` × FRED rate | Rate on the due date, or the most recent earlier rate |
| `fact_receivables.outstanding_amount_usd` | `outstanding_amount` × FRED rate | Rate on the due date, or the most recent earlier rate |
| `fact_receivables.due_date_key` | Sales Invoice: `due_date` | |
| `dim_customer.country` | Customer: `territory` | |
| `dim_customer.segment` | Customer: `customer_group` | Set by the bootstrap's segment rule and kept current by the simulator's monthly reviews; gold copies it directly |
| `dim_product.category` | Item: `item_group` | Already an ERPNext Item Group, assigned by the bootstrap's category keyword rules; gold copies it directly |
| `dim_date` | Generated by dbt | Not from the source |
