"""Definition of the example table `learn.readings`: temperature readings from sensors.

Imported by every step script so they all agree on what the table looks like.
"""

from datetime import datetime

import pyarrow as pa
from pyiceberg.partitioning import PartitionField, PartitionSpec
from pyiceberg.schema import Schema
from pyiceberg.transforms import DayTransform
from pyiceberg.types import DoubleType, NestedField, StringType, TimestampType

NAMESPACE = "learn"
TABLE_NAME = "readings"
TABLE = f"{NAMESPACE}.{TABLE_NAME}"

# Iceberg tracks columns by ID (the first number), not by name.
# That is what makes renaming or reordering columns safe.
SCHEMA = Schema(
    NestedField(1, "sensor_id", StringType(), required=True),
    NestedField(2, "ts", TimestampType(), required=True),
    NestedField(3, "temperature", DoubleType()),  # degrees Celsius
)

# Hidden partitioning: files are grouped by day(ts), but queries only ever filter on ts.
PARTITION_SPEC = PartitionSpec(
    PartitionField(source_id=2, field_id=1000, transform=DayTransform(), name="ts_day")
)


def make_readings(rows: list[tuple[str, datetime, float]]) -> pa.Table:
    """Build a PyArrow table matching SCHEMA from (sensor_id, ts, temperature) tuples."""
    return pa.Table.from_pylist(
        [{"sensor_id": s, "ts": ts, "temperature": t} for s, ts, t in rows],
        schema=pa.schema(
            [
                pa.field("sensor_id", pa.string(), nullable=False),
                pa.field("ts", pa.timestamp("us"), nullable=False),
                pa.field("temperature", pa.float64()),
            ]
        ),
    )
