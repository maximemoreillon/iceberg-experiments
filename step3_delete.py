"""Step 3: delete rows with a filter."""

from pyiceberg.catalog import load_catalog
from pyiceberg.expressions import GreaterThan

from utils import show
from utils.sensor_readings import TABLE


def main() -> None:
    table = load_catalog().load_table(TABLE)

    show.header("Step 3: delete impossible readings (temperature > 100)")
    table.delete(GreaterThan("temperature", 100.0))
    show.state(table)
    print("-> The Parquet file holding the 999.0 glitch (from commit #1) was rewritten without it.")
    print("   The old file is not deleted: older versions of the table still reference it.")


if __name__ == "__main__":
    main()
