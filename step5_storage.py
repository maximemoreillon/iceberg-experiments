"""Step 5: list what is actually stored in RustFS for the table. Read-only."""

from pyiceberg.catalog import load_catalog

from utils import show
from utils.sensor_readings import TABLE


def main() -> None:
    table = load_catalog().load_table(TABLE)

    show.header("Step 5: files in RustFS")
    show.storage(table)
    print(
        "\n-> metadata/*.metadata.json   table metadata, one per commit (schema, history, ...)"
        "\n-> metadata/snap-*.avro       manifest lists, one per commit that changed data"
        "\n-> metadata/*-m*.avro         manifests: lists of data files with column stats"
        "\n-> data/*.parquet             the actual rows"
    )


if __name__ == "__main__":
    main()
