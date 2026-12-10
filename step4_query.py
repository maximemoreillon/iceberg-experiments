"""Step 4: read rows from the table. Read-only.

PyIceberg is not a query engine, and this step shows where the line is:
- table.scan() does the Iceberg part: it finds the right Parquet files through the metadata,
  reads only the requested columns, and keeps only the rows matching the filter.
- Anything beyond that (sorting, grouping, averages) is done on the result, here with PyArrow.
  A query engine such as DuckDB or Spark does both parts for you, from one SQL statement.
"""

from pyiceberg.catalog import load_catalog
from pyiceberg.expressions import And, EqualTo, GreaterThanOrEqual

from utils import show
from utils.sensor_readings import TABLE


def main() -> None:
    table = load_catalog().load_table(TABLE)

    show.header("Step 4a: all rows")
    rows = table.scan().to_arrow()  # a PyArrow table
    for r in rows.sort_by([("ts", "ascending"), ("sensor_id", "ascending")]).to_pylist():
        print(f"  {r['ts']}  {r['sensor_id']:<8} {r['temperature']:>5.1f} °C")

    show.header("Step 4b: filter rows and select columns")
    kitchen = table.scan(
        row_filter=And(EqualTo("sensor_id", "kitchen"), GreaterThanOrEqual("ts", "2026-12-02T00:00:00")),
        selected_fields=("ts", "temperature"),
    ).to_arrow()
    print("Kitchen readings since Dec 2 (only the ts and temperature columns are read):")
    for r in kitchen.sort_by("ts").to_pylist():
        print(f"  {r['ts']}  {r['temperature']:>5.1f} °C")

    show.header("Step 4c: aggregate (done by PyArrow, not by Iceberg)")
    averages = rows.group_by("sensor_id").aggregate([("temperature", "mean"), ("temperature", "count")])
    print("Average temperature per sensor:")
    for r in averages.sort_by("sensor_id").to_pylist():
        print(f"  {r['sensor_id']:<8} {r['temperature_mean']:>5.1f} °C  ({r['temperature_count']} readings)")


if __name__ == "__main__":
    main()
