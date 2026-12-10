"""Step 4: a filter on ts lets Iceberg skip whole files, using only metadata. Read-only."""

import show
from catalog import get_catalog
from readings_table import TABLE


def main() -> None:
    table = get_catalog().load_table(TABLE)

    show.header("Step 4: partition pruning")

    # plan_files() is the planning phase of a query: it reads only metadata (manifests),
    # and returns the data files that may contain matching rows.
    scan = table.scan(row_filter="ts >= '2026-12-03T00:00:00'")
    tasks = list(scan.plan_files())

    print(f"Data files in the table:   {len(table.inspect.files())}")
    print(f"Data files the scan reads: {len(tasks)}")
    for t in tasks:
        print(f"  {t.file.file_path}")
    print("-> The filter never mentions ts_day, yet files from Dec 1 and Dec 2 are skipped.")


if __name__ == "__main__":
    main()
