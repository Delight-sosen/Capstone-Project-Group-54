import sys
from datetime import datetime, timezone
from src.logger import setup_logger
from src.extract import extract_table, extract_chunks_incremental, update_watermark
from src.load import load_full_truncate, load_upsert_chunk

def main():
    logger = setup_logger("ETL_Incremental")
    run_start = datetime.now(timezone.utc)
    results = []
    run_failed = False

    full_tables = [('categories', 'category_id'), ('products', 'product_id')]
    inc_tables = [('customers', 'customer_id', 'updated_at'),
                  ('addresses', 'address_id', 'updated_at'),
                  ('orders', 'order_id', 'updated_at'),
                  ('order_items', 'order_item_id', 'updated_at'),
                  ('payments', 'payment_id', 'updated_at')]

    logger.info(f"ETL Run started at {run_start.isoformat()}")

    for tbl, pk in full_tables:
        start = datetime.now(timezone.utc)
        logger.info(f"[START] {tbl} at {start.isoformat()}")
        try:
            df = extract_table(tbl)
            if 'updated_at' in df.columns: df['updated_at'] = __import__('pandas').to_datetime(df['updated_at'], utc=True)
            loaded = load_full_truncate(df, tbl, pk)
            end = datetime.now(timezone.utc)
            dur = (end - start).total_seconds()
            logger.info(f"[DONE] {tbl} at {end.isoformat()}, duration={dur:.2f}s, rows_read={len(df)}, rows_loaded={loaded}")
            results.append({'tbl': tbl, 'status': 'SUCCESS', 'read': len(df), 'loaded': loaded, 'dur': dur})
        except Exception as e:
            end = datetime.now(timezone.utc)
            dur = (end - start).total_seconds()
            logger.error(f"[FAILED] {tbl} at {end.isoformat()}, duration={dur:.2f}s, rows_read=0, rows_loaded=0, error={e}")
            results.append({'tbl': tbl, 'status': 'FAILED', 'read': 0, 'loaded': 0, 'dur': dur})
            run_failed = True

    for tbl, pk, ts_col in inc_tables:
        start = datetime.now(timezone.utc)
        logger.info(f"[START] {tbl} at {start.isoformat()}")
        total_read = 0
        total_loaded = 0
        max_updated = None
        future_count = 0
        try:
            for chunk in extract_chunks_incremental(tbl, ts_col):
                total_read += len(chunk)
                for val in chunk[ts_col]:
                    if max_updated is None or val > max_updated: max_updated = val
                if max_updated and max_updated > run_start: future_count += len(chunk[chunk[ts_col] > run_start])
                total_loaded += load_upsert_chunk(chunk, tbl, pk)
            if future_count > 0: logger.warning(f"WARNING: {tbl} has {future_count} rows with future-dated updated_at")
            if max_updated:
                # Cap watermark at run_start to prevent future-dated timestamps
                capped_watermark = min(max_updated, run_start)
                update_watermark(tbl, capped_watermark)
            end = datetime.now(timezone.utc)
            dur = (end - start).total_seconds()
            logger.info(f"[DONE] {tbl} at {end.isoformat()}, duration={dur:.2f}s, rows_read={total_read}, rows_loaded={total_loaded}")
            results.append({'tbl': tbl, 'status': 'SUCCESS', 'read': total_read, 'loaded': total_loaded, 'dur': dur})
        except Exception as e:
            end = datetime.now(timezone.utc)
            dur = (end - start).total_seconds()
            logger.error(f"[FAILED] {tbl} at {end.isoformat()}, duration={dur:.2f}s, rows_read={total_read}, rows_loaded={total_loaded}, error={e}")
            results.append({'tbl': tbl, 'status': 'FAILED', 'read': total_read, 'loaded': total_loaded, 'dur': dur, 'failed': True})
            run_failed = True

    # Summary
    lines = ["\nETL SUMMARY", "=" * 60, f"{'Table':<15} | {'Status':<10} | {'Read':<8} | {'Loaded':<8} | {'Dur(s)':<8}", "-" * 60]
    for r in results:
        lines.append(f"{r['tbl']:<15} | {r['status']:<10} | {r['read']:<8} | {r['loaded']:<8} | {r['dur']:<8.2f}")
    lines.append("=" * 60)
    for line in lines: logger.info(line)
    print("\n".join(lines))
    sys.exit(1 if run_failed else 0)

if __name__ == "__main__":
    sys.exit(main())