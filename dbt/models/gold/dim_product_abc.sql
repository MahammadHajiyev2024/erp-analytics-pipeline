{{
    config(
        materialized='table'
    )
}}

-- ABC classification: one row per product, ranked company-wide on
-- trailing-12-month net revenue (returns included). A full table, rebuilt
-- every run, so every product is re-classified as sales move; dim_product is
-- incremental and would never re-classify existing products.

with sales as (

    select
        f.product_key,
        f.net_amount_gbp,
        d.`date` as sale_date
    from {{ ref('fact_sales') }} as f
    inner join {{ ref('dim_date') }} as d
        on f.date_key = d.date_key
    where f.product_key is not null

),

as_of as (

    select max(sale_date) as as_of_date
    from sales

),

revenue as (

    select
        s.product_key,
        sum(s.net_amount_gbp) as revenue_12m_gbp
    from sales as s
    cross join as_of as a
    where
        s.sale_date > add_months(a.as_of_date, -12)
        and s.sale_date <= a.as_of_date
    group by s.product_key

),

ranked as (

    select
        product_key,
        revenue_12m_gbp,
        row_number() over (
            order by revenue_12m_gbp desc, product_key asc
        ) as revenue_rank,
        sum(revenue_12m_gbp) over (
            order by revenue_12m_gbp desc, product_key asc
            rows between unbounded preceding and current row
        ) / sum(revenue_12m_gbp) over () as cumulative_share
    from revenue
    where revenue_12m_gbp > 0

),

classified as (

    select
        p.product_key,
        r.cumulative_share,
        coalesce(r.revenue_12m_gbp, 0) as revenue_12m_gbp,
        case
            when r.product_key is null then 4
            when r.cumulative_share <= 0.80 or r.revenue_rank = 1 then 1
            when r.cumulative_share <= 0.95 then 2
            else 3
        end as abc_sort
    from {{ ref('dim_product') }} as p
    left join ranked as r
        on p.product_key = r.product_key

)

select
    product_key,
    revenue_12m_gbp,
    cumulative_share,
    abc_sort,
    case abc_sort
        when 1 then 'Class A (Top 80% Sales)'
        when 2 then 'Class B (Next 15% Sales)'
        when 3 then 'Class C (Bottom 5% Sales)'
        else 'No Sales'
    end as abc_class
from classified
