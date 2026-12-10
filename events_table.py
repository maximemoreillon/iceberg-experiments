"""Definition of the example table `learn.events`: its name, schema and partitioning.

Imported by every step script so they all agree on what the table looks like.
"""

from datetime import datetime

import pyarrow as pa
from pyiceberg.partitioning import PartitionField, PartitionSpec
from pyiceberg.schema import Schema
from pyiceberg.transforms import DayTransform
from pyiceberg.types import LongType, NestedField, StringType, TimestampType

NAMESPACE = "learn"
TABLE_NAME = "events"
TABLE = f"{NAMESPACE}.{TABLE_NAME}"

# Iceberg tracks columns by ID (the first number), not by name.
# That is what makes renaming or reordering columns safe.
SCHEMA = Schema(
    NestedField(1, "id", LongType(), required=True),
    NestedField(2, "ts", TimestampType()),
    NestedField(3, "user", StringType()),
    NestedField(4, "action", StringType()),
)

# Hidden partitioning: files are grouped by day(ts), but queries only ever filter on ts.
PARTITION_SPEC = PartitionSpec(
    PartitionField(source_id=2, field_id=1000, transform=DayTransform(), name="ts_day")
)


def make_events(rows: list[tuple[int, datetime, str, str]]) -> pa.Table:
    """Build a PyArrow table matching SCHEMA from (id, ts, user, action) tuples."""
    return pa.Table.from_pylist(
        [{"id": i, "ts": ts, "user": u, "action": a} for i, ts, u, a in rows],
        schema=pa.schema(
            [
                pa.field("id", pa.int64(), nullable=False),
                pa.field("ts", pa.timestamp("us")),
                pa.field("user", pa.string()),
                pa.field("action", pa.string()),
            ]
        ),
    )
