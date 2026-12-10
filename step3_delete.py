"""Step 3: delete rows with a filter."""

from pyiceberg.expressions import GreaterThan

import show
from catalog import get_catalog
from readings_table import TABLE


def main() -> None:
    table = get_catalog().load_table(TABLE)

    show.header("Step 3: delete impossible readings (temperature > 100)")
    table.delete(GreaterThan("temperature", 100.0))
    show.state(table)
    print("-> The Dec 1 data file holding the 999.0 glitch was rewritten without it.")
    print("   The old file is not deleted: older versions of the table still reference it.")

    print("\nRemaining readings:")
    for r in table.scan().to_arrow().sort_by([("ts", "ascending"), ("sensor_id", "ascending")]).to_pylist():
        print(f"  {r['ts']}  {r['sensor_id']:<8} {r['temperature']:>5.1f} °C")


if __name__ == "__main__":
    main()
