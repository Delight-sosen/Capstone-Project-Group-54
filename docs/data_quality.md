# Data Quality Report

## Overview
This document tracks data quality issues found during exploration of the Supabase `shop` schema (`customers`, `orders`, `products`, `categories`, `order_items`, `payments`, `addresses`).

**Last Updated:** 2026-12-11

---

## Issue Tracking Table

| Table | Column | Issue Type | Severity | Description | Impact |
|-------|--------|------------|----------|-------------|--------|
| customers | email | Missing data | Low | 15 records have NULL email | Customer communication issues (warn-level test) |
| orders | status | Text inconsistency | Low | Values include 'COMPLETE', 'Completed', 'completed' | Normalized in stg_orders via lower(trim()) and 'complete' -> 'completed' |
| order_items | updated_at | Timestamp | Low | 15 rows have future-dated timestamps | Watermark capped at run_start |
| order_items | quantity | Missing data | Medium | not_null test added; investigate NULLs before production | Revenue calculations require valid quantity |
| order_items | unit_price | Missing data | Medium | not_null test added; investigate NULLs before production | Revenue calculations require valid price |
| order_items | geography_key | Foreign key | Low | Uses 'Unknown' region for non-US addresses; not_null test enforced | All addresses mapped to geography dimension |
| order_items | date_key | Foreign key | Low | Generated from order_date; 19700101 fallback; relationships test validates dim_date mapping | All orders have a date_key |
| payments | paid_at | Missing data | Medium | NULL paid_at on failed payments (expected) | Revenue timing analysis |

---

## Data Transformation Rules for ETL Pipeline

### 1. Text Standardization
- Convert all text to lowercase and apply `TRIM()` for deduplication and matching.
- Standardize order statuses in stg_orders via `lower(trim(status))` with 'complete' mapped to 'completed'.
- Valid status values after normalization: `['completed', 'shipped', 'cancelled', 'refunded', 'pending', 'processing']`.

### 2. Handle Missing Values
- `email`: NULL allowed for customers without email; `not_null` test marked as `severity: warn`.
- `paid_at`: NULL is valid for failed/pending payments - this is expected behavior.
- `quantity`: NULL values require investigation; not_null test enforced.
- `unit_price`: NULL values require investigation; not_null test enforced.

### 3. Dimension Join Handling
- `geography_key`: Uses LEFT JOIN with 'Unknown' region for addresses outside known states.
- `date_key`: Uses generated date key from date dimension.

### 4. Future-Dated Timestamps
- Watermark for incremental loads is capped at `run_start` time to prevent future-dated timestamps.
- 15 order_items have future-dated `updated_at` values.

---

## dbt Test Configuration

### Stg Customers Email Test
```yaml
- name: email
  tests:
    - unique
    - not_null:
        severity: warn
```

### Stg Orders Status Test
```yaml
- name: status
  tests:
    - accepted_values:
        arguments:
          values: ['completed', 'shipped', 'cancelled', 'refunded', 'pending', 'processing']
```

### Dim Geography Key Tests
```yaml
- name: dim_geography
  columns:
    - name: geography_key
      tests:
        - unique
        - not_null
    - name: address_id
      tests:
        - not_null
```

### Fact Order Items Key Tests
```yaml
- name: fact_order_items
  columns:
    - name: quantity
      tests:
        - not_null
    - name: unit_price
      tests:
        - not_null
    - name: geography_key
      tests:
        - not_null
        - relationships:
            to: ref('dim_geography')
            field: geography_key
    - name: date_key
      tests:
        - not_null
        - relationships:
            to: ref('dim_date')
            field: date_key
```

Note: Status values are normalized in the staging model using:
```sql
case
    when lower(trim(status)) = 'complete' then 'completed'
    else lower(trim(status))
end as status
```
