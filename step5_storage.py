"""Step 5: list what is actually stored in RustFS for the table. Read-only."""

import show
from catalog import get_catalog
from readings_table import TABLE


def main() -> None:
    table = get_catalog().load_table(TABLE)

    show.header("Step 5: files in RustFS")
    show.storage(table)
    print(
        "\n-> metadata/*.metadata.json   table metadata, one per commit (schema, partition spec, history)"
        "\n-> metadata/snap-*.avro       manifest lists, one per commit that changed data"
        "\n-> metadata/*-m*.avro         manifests: lists of data files with column stats"
        "\n-> data/ts_day=.../*.parquet  the actual rows"
    )


if __name__ == "__main__":
    main()
