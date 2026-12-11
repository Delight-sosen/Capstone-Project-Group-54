# Warehouse ERD - Star Schema

This design uses a true star schema with a fine grain for sales and a specific grain for payment attempts.

## Entity Relationship Diagram

```mermaid
erDiagram
    fact_order_items ||--|| dim_customers : "purchased_by"
    fact_order_items ||--|| dim_products : "contains"
    fact_order_items ||--|| dim_geography : "shipped_to"
    fact_order_items ||--|| dim_date : "ordered_on"
    
    fact_payments ||--|| dim_customers : "attempted_by"
    fact_payments ||--|| dim_date : "occurred_on"

    fact_order_items {
        int order_item_id PK
        int order_id
        int customer_key FK
        int product_key FK
        int geography_key FK
        int date_key FK
        int quantity
        numeric unit_price
        numeric discount_pct
        numeric line_total
        numeric gross_margin
    }

    fact_payments {
        int payment_id PK
        int order_id
        int customer_key FK
        int date_key FK
        string payment_method
        string payment_status
        numeric amount
    }

    dim_customers {
        int customer_key PK
        int customer_id
        string name
        string email
    }

    dim_products {
        int product_key PK
        int product_id
        string sku
        string product_name
        string category_name
        string category_description
        numeric unit_price
        numeric cost_price
    }

    dim_geography {
        int geography_key PK
        int address_id
        string city
        string state
        string region
        string country
    }

    dim_date {
        int date_key PK
        date date
        string year
        string month
    }
```

## Grain Notes
- `fact_order_items`: One row per item per order. Used for sales volume, revenue, and margin analysis.
- `fact_payments`: One row per payment attempt. Used for payment success rate, method preference, and reconciliation analysis.
