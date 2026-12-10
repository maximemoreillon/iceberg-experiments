"""Definition of the example table `iot.sensor_readings`: temperature readings from sensors.

Imported by every step script so they all agree on what the table looks like.
"""

from datetime import datetime

import pyarrow as pa
from pyiceberg.schema import Schema
from pyiceberg.types import DoubleType, NestedField, StringType, TimestampType

NAMESPACE = "iot"
TABLE_NAME = "sensor_readings"
TABLE = f"{NAMESPACE}.{TABLE_NAME}"

# Iceberg tracks columns by ID (the first number), not by name.
# That is what makes renaming or reordering columns safe.
SCHEMA = Schema(
    NestedField(1, "sensor_id", StringType(), required=True),
    NestedField(2, "ts", TimestampType(), required=True),
    NestedField(3, "temperature", DoubleType()),  # degrees Celsius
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
