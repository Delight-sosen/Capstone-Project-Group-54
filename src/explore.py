#!/usr/bin/env python3
"""
Data Exploration Script for Supabase 'shop' schema
Profiles all 7 tables: customers, orders, products, categories, order_items, payments, addresses
"""

from src.db import get_db_connection


def print_section(title):
    """Print a formatted section header."""
    print(f"\n{'=' * 60}")
    print(f" {title}")
    print('=' * 60)


def profile_table(cursor, table_name, primary_key):
    """
    Profile a single table with comprehensive data quality checks.
    """
    print(f"\n--- Table: {table_name} ---")

    # 1. Row count
    cursor.execute(f"SELECT COUNT(*) FROM shop.{table_name}")
    row_count = cursor.fetchone()[0]
    print(f"\n[+] Row count: {row_count:,}")

    if row_count == 0:
        print("  [WARNING] Table is empty!")
        return

    # 2. Get column names for null checks
    cursor.execute(f"""
        SELECT column_name
        FROM information_schema.columns
        WHERE table_schema = 'shop' AND table_name = '{table_name}'
        ORDER BY ordinal_position
    """)
    columns = [row[0] for row in cursor.fetchall()]

    # 3. Null counts per column
    print("\n[+] Null counts by column:")
    null_issues = []
    for col in columns:
        cursor.execute(f"""
            SELECT COUNT(*) FROM shop.{table_name} WHERE {col} IS NULL
        """)
        null_count = cursor.fetchone()[0]
        if null_count > 0:
            null_issues.append((col, null_count))
            percentage = (null_count / row_count) * 100
            print(f"  {col}: {null_count:,} ({percentage:.1f}%)")

    if not null_issues:
        print("  [+] No nulls found")

    # 4. Duplicate primary key check
    print(f"\n[+] Duplicate {primary_key} check:")
    cursor.execute(f"""
        SELECT COUNT(*) as cnt, {primary_key}
        FROM shop.{table_name}
        GROUP BY {primary_key}
        HAVING COUNT(*) > 1
        LIMIT 5
    """)
    duplicates = cursor.fetchall()
    if duplicates:
        print(f"  [WARNING] Found {len(duplicates)} duplicate key(s):")
        for cnt, pk_val in duplicates:
            print(f"    {primary_key}={pk_val} appears {cnt} times")
    else:
        print("  [+] No duplicates found")

    # 5. Sample values (first 3 rows)
    print(f"\n[+] Sample rows (first 3):")
    cursor.execute(f"SELECT * FROM shop.{table_name} LIMIT 3")
    sample_rows = cursor.fetchall()
    if sample_rows:
        col_names = [desc[0] for desc in cursor.description]
        for i, row in enumerate(sample_rows, 1):
            print(f"  Row {i}: {row}")


def check_inconsistent_text(cursor, table_name, text_columns):
    """Check for inconsistent text values: casing variations and whitespace."""
    issues = []
    for col in text_columns:
        cursor.execute(f"""
            SELECT COUNT(DISTINCT LOWER(TRIM({col}))) as distinct_normalized,
                   COUNT(DISTINCT {col}) as distinct_raw
            FROM shop.{table_name}
            WHERE {col} IS NOT NULL AND TRIM({col}) != ''
        """)
        result = cursor.fetchone()
        if result:
            distinct_normalized, distinct_raw = result

            if distinct_normalized < distinct_raw:
                issues.append({
                    'table': table_name,
                    'column': col,
                    'raw_distinct': distinct_raw,
                    'normalized_distinct': distinct_normalized,
                    'variations': distinct_raw - distinct_normalized
                })

    return issues


def check_invalid_numbers(cursor, table_name, checks):
    """Check for invalid numeric values."""
    issues = []
    for col, check_type in checks:
        if check_type == 'negative':
            cursor.execute(f"""
                SELECT {col}, {primary_key if 'primary_key' in dir() else 'id'}
                FROM shop.{table_name} WHERE {col} < 0
            """)
            for row in cursor.fetchall():
                issues.append(row)
        elif check_type == 'discount':
            cursor.execute(f"""
                SELECT {col} FROM shop.{table_name}
                WHERE {col} < 0 OR {col} > 100
            """)
            for row in cursor.fetchall():
                issues.append(row)

    return issues


def check_duplicate_business_keys(cursor):
    """Check for duplicate business keys."""
    print_section("DUPLICATE BUSINESS KEY CHECKS")

    # Customers: email (normalized)
    cursor.execute("""
        SELECT LOWER(TRIM(email)) as norm_email, COUNT(*)
        FROM shop.customers
        WHERE email IS NOT NULL AND TRIM(email) != ''
        GROUP BY LOWER(TRIM(email))
        HAVING COUNT(*) > 1
    """)
    email_dups = cursor.fetchall()
    if email_dups:
        print(f"\n[WARNING] Duplicate emails found: {len(email_dups)} sets")
        for email, cnt in email_dups:
            print(f"  {email}: {cnt} occurrences")
    else:
        print("\n[+] No duplicate emails found")

    # Products: sku
    cursor.execute("""
        SELECT sku, COUNT(*)
        FROM shop.products
        WHERE sku IS NOT NULL AND TRIM(sku) != ''
        GROUP BY sku
        HAVING COUNT(*) > 1
    """)
    sku_dups = cursor.fetchall()
    if sku_dups:
        print(f"\n[WARNING] Duplicate SKUs found: {len(sku_dups)} sets")
        for sku, cnt in sku_dups:
            print(f"  {sku}: {cnt} occurrences")
    else:
        print("[+] No duplicate SKUs found")

    # Payments: transaction_ref
    cursor.execute("""
        SELECT transaction_ref, COUNT(*)
        FROM shop.payments
        WHERE transaction_ref IS NOT NULL AND TRIM(transaction_ref) != ''
        GROUP BY transaction_ref
        HAVING COUNT(*) > 1
    """)
    txn_dups = cursor.fetchall()
    if txn_dups:
        print(f"\n[WARNING] Duplicate transaction_refs found: {len(txn_dups)} sets")
        for txn, cnt in txn_dups:
            print(f"  {txn}: {cnt} occurrences")
    else:
        print("[+] No duplicate transaction_refs found")

    return {
        'email_dups': len(email_dups),
        'sku_dups': len(sku_dups),
        'txn_dups': len(txn_dups)
    }


def check_distinct_values(cursor):
    """Check distinct values and counts for categorical columns."""
    print_section("DISTINCT VALUES & COUNTS")

    checks = [
        ('shop.orders', 'status', 'orders.status'),
        ('shop.payments', 'payment_method', 'payments.payment_method'),
        ('shop.payments', 'payment_status', 'payments.payment_status'),
        ('shop.addresses', 'country', 'addresses.country'),
        ('shop.addresses', 'state', 'addresses.state')
    ]

    for table, col, label in checks:
        cursor.execute(f"""
            SELECT {col}, COUNT(*) as cnt
            FROM {table}
            WHERE {col} IS NOT NULL
            GROUP BY {col}
            ORDER BY cnt DESC
        """)
        print(f"\n[+] {label}:")
        for val, cnt in cursor.fetchall():
            print(f"  {val}: {cnt}")


def check_order_integrity(cursor):
    """Check order data integrity issues."""
    print_section("ORDER INTEGRITY CHECKS")

    # Orders with negative total_amount
    cursor.execute("""
        SELECT order_id, total_amount
        FROM shop.orders
        WHERE total_amount < 0
    """)
    neg_amounts = cursor.fetchall()
    if neg_amounts:
        print(f"\n[WARNING] Orders with NEGATIVE total_amount: {len(neg_amounts)}")
        for order_id, amount in neg_amounts:
            print(f"  Order {order_id}: {amount}")
    else:
        print("\n[+] No orders with negative total_amount")

    # Orders where total doesn't match calculated sum from order_items
    cursor.execute("""
        SELECT o.order_id, o.total_amount,
               SUM(oi.quantity * oi.unit_price * (1 - COALESCE(oi.discount_pct, 0)/100.0)) as calculated
        FROM shop.orders o
        LEFT JOIN shop.order_items oi ON o.order_id = oi.order_id
        GROUP BY o.order_id, o.total_amount
        HAVING o.total_amount != COALESCE(SUM(oi.quantity * oi.unit_price * (1 - COALESCE(oi.discount_pct, 0)/100.0)), 0)
    """)
    mismatched = cursor.fetchall()
    if mismatched:
        print(f"\n[WARNING] Orders with mismatched total_amount: {len(mismatched)}")
        for o_id, total, calc in mismatched:
            print(f"  Order {o_id}: stored={total}, calculated={calc:.2f}")
    else:
        print("[+] All order totals match calculated sums")

    # Orders with 0 items
    cursor.execute("""
        SELECT o.order_id, o.total_amount
        FROM shop.orders o
        LEFT JOIN shop.order_items oi ON o.order_id = oi.order_id
        WHERE oi.order_id IS NULL
    """)
    zero_items = cursor.fetchall()
    if zero_items:
        print(f"\n[WARNING] Orders with 0 items: {len(zero_items)}")
        for o_id, amount in zero_items:
            print(f"  Order {o_id}: total_amount={amount}")
    else:
        print("[+] All orders have items")

    # Orders with 0 payments
    cursor.execute("""
        SELECT o.order_id, o.total_amount
        FROM shop.orders o
        LEFT JOIN shop.payments p ON o.order_id = p.order_id
        WHERE p.order_id IS NULL
    """)
    zero_payments = cursor.fetchall()
    if zero_payments:
        print(f"\n[WARNING] Orders with 0 payments: {len(zero_payments)}")
        for o_id, amount in zero_payments:
            print(f"  Order {o_id}: total_amount={amount}")

    return {
        'neg_amounts': neg_amounts,
        'mismatched': mismatched,
        'zero_items': zero_items,
        'zero_payments': zero_payments
    }


def check_product_integrity(cursor):
    """Check product data integrity."""
    print_section("PRODUCT INTEGRITY CHECKS")

    # Products where unit_price < cost_price
    cursor.execute("""
        SELECT product_id, product_name, unit_price, cost_price
        FROM shop.products
        WHERE cost_price IS NOT NULL AND unit_price < cost_price
    """)
    below_cost = cursor.fetchall()
    if below_cost:
        print(f"\n[WARNING] Products where unit_price < cost_price: {len(below_cost)}")
        for prod_id, name, up, cp in below_cost:
            print(f"  Product {prod_id} ({name}): unit_price={up}, cost_price={cp}")
    else:
        print("[+] No products with unit_price < cost_price")

    return {'below_cost': below_cost}


def check_timestamps(cursor, tables):
    """Check for timestamp anomalies - updated_at < created_at."""
    print_section("TIMESTAMP CHECKS")

    ts_issues = []
    for table_name, pk_col in tables.items():
        cursor.execute(f"""
            SELECT {pk_col}, created_at, updated_at
            FROM shop.{table_name}
            WHERE updated_at < created_at
        """)
        issues = cursor.fetchall()
        if issues:
            ts_issues.extend([(table_name, pk_val, created, updated) for pk_val, created, updated in issues])

    if ts_issues:
        print(f"\n[WARNING] Timestamp issues (updated_at < created_at): {len(ts_issues)} rows")
        for table_name, pk_val, created, updated in ts_issues:
            print(f"  {table_name}.{pk_val}: created={created}, updated={updated}")
    else:
        print("[+] No timestamp issues found (updated_at >= created_at)")


def analyze_all_tables():
    """Run comprehensive analysis on all 7 tables in shop schema."""

    print_section("SUPABASE SHOP SCHEMA DATA QUALITY REPORT")

    tables = {
        'customers': 'customer_id',
        'orders': 'order_id',
        'products': 'product_id',
        'categories': 'category_id',
        'order_items': 'order_item_id',
        'payments': 'payment_id',
        'addresses': 'address_id'
    }

    all_text_issues = []
    all_numeric_issues = []

    with get_db_connection("SOURCE_DB") as conn:
        with conn.cursor() as cur:
            print("\n" + "=" * 60)
            print("  TABLE-BY-TABLE PROFILE")
            print("=" * 60)

            for table_name, pk in tables.items():
                profile_table(cur, table_name, pk)

            # === TEXT CONSISTENCY CHECKS ===
            print_section("TEXT CONSISTENCY CHECKS")

            text_columns = {
                'customers': ['first_name', 'last_name', 'email'],
                'orders': ['status'],
                'products': ['product_name'],
                'categories': ['category_name'],
                'order_items': [],
                'payments': ['payment_method'],
                'addresses': ['address_line', 'city', 'state', 'country']
            }

            all_text_issues = []
            for table, cols in text_columns.items():
                if cols:
                    issues = check_inconsistent_text(cur, table, cols)
                    all_text_issues.extend(issues)

            if all_text_issues:
                print("\n[WARNING] Inconsistent text detected:")
                for issue in all_text_issues:
                    print(f"\n  Table: {issue['table']}, Column: {issue['column']}")
                    print(f"    Raw distinct values: {issue['raw_distinct']}")
                    print(f"    Normalized distinct: {issue['normalized_distinct']}")
                    print(f"    Variations found: {issue['variations']}")
            else:
                print("\n[+] No text consistency issues found")

            # === NUMERIC VALIDITY CHECKS ===
            print_section("NUMERIC VALIDITY CHECKS")

            # Check for negative values with actual rows
            negative_checks = []
            negative_checks.append(('products', 'unit_price', 'unit_price'))
            negative_checks.append(('products', 'cost_price', 'cost_price'))
            negative_checks.append(('order_items', 'quantity', 'quantity'))
            negative_checks.append(('order_items', 'unit_price', 'unit_price'))
            negative_checks.append(('orders', 'total_amount', 'total_amount'))
            negative_checks.append(('payments', 'amount', 'amount'))

            all_numeric_issues = []
            for table, col, pk_col in negative_checks:
                cur.execute(f"""
                    SELECT {pk_col}, {col}
                    FROM shop.{table}
                    WHERE {col} < 0
                """)
                bad_rows = cur.fetchall()
                if bad_rows:
                    print(f"\n[WARNING] Negative {col} in {table}:")
                    for pk_val, val in bad_rows:
                        print(f"  {pk_col}={pk_val}: {col}={val}")

            # Check discount columns specifically
            cur.execute("""
                SELECT discount_pct
                FROM shop.order_items
                WHERE discount_pct < 0 OR discount_pct > 100
            """)
            discount_issues = cur.fetchall()
            if discount_issues:
                print(f"\n[WARNING] Invalid discount_pct values:")
                for val in discount_issues:
                    print(f"  discount_pct={val[0]}")

            # === DUPLICATE BUSINESS KEYS ===
            dup_results = check_duplicate_business_keys(cur)

            # === DISTINCT VALUES ===
            check_distinct_values(cur)

            # === ORDER INTEGRITY ===
            order_results = check_order_integrity(cur)

            # === PRODUCT INTEGRITY ===
            product_results = check_product_integrity(cur)

            # === TIMESTAMP CHECKS ===
            check_timestamps(cur, tables)

    # === SUMMARY ===
    print_section("SUMMARY")
    print(f"\nTotal tables profiled: {len(tables)}")
    print(f"Text consistency issues: {len(all_text_issues)}")
    print(f"Negative numeric values found (see above)")
    print("See docs/data_quality.md for detailed issue tracking.")
    print("=" * 60)


if __name__ == "__main__":
    analyze_all_tables()