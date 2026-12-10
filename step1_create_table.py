"""Step 1: create the namespace and an empty table.

Deletes any previous version of the table first, so you can always restart from here.
"""

import show
from catalog import get_catalog
from readings_table import NAMESPACE, PARTITION_SPEC, SCHEMA, TABLE


def main() -> None:
    show.header("Step 1: create a namespace and a table partitioned by day(ts)")

    catalog = get_catalog()
    catalog.create_namespace_if_not_exists(NAMESPACE)

    if catalog.table_exists(TABLE):
        # purge = drop the catalog entry AND delete the files (drop_table would leave orphan files)
        catalog.purge_table(TABLE)

    table = catalog.create_table(TABLE, schema=SCHEMA, partition_spec=PARTITION_SPEC)

    print(f"Table location: {table.location()}")
    show.state(table)
    print("-> The table exists (one metadata.json file) but has no data yet.")


if __name__ == "__main__":
    main()
