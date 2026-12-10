"""Printing helpers: look at the catalog (Postgres), the table metadata and the files (RustFS).

Nothing here changes the table; it only reads.
"""

import s3fs
from pyiceberg.table import Table
from sqlalchemy import create_engine, text

from catalog import POSTGRES_URI, S3_PROPERTIES
from readings_table import NAMESPACE, TABLE_NAME

_pg = create_engine(POSTGRES_URI)


def header(title: str) -> None:
    print(f"\n{'=' * 78}\n{title}\n{'=' * 78}")


def catalog_row() -> None:
    """The table's whole catalog entry: a pointer to its current metadata.json."""
    with _pg.connect() as conn:
        row = conn.execute(
            text(
                "SELECT metadata_location, previous_metadata_location FROM iceberg_tables "
                "WHERE catalog_name = 'demo' AND table_namespace = :ns AND table_name = :name"
            ),
            {"ns": NAMESPACE, "name": TABLE_NAME},
        ).one()
    print("Postgres row in iceberg_tables:")
    print(f"  metadata_location          = {row.metadata_location}")
    print(f"  previous_metadata_location = {row.previous_metadata_location}")


def state(table: Table) -> None:
    """What to look at after every commit: the catalog pointer has moved."""
    table.refresh()
    catalog_row()


def storage(table: Table) -> None:
    """Every object stored in RustFS under the table's location."""
    fs = s3fs.S3FileSystem(
        key=S3_PROPERTIES["s3.access-key-id"],
        secret=S3_PROPERTIES["s3.secret-access-key"],
        client_kwargs={"endpoint_url": S3_PROPERTIES["s3.endpoint"]},
    )
    root = table.location().removeprefix("s3://")
    for path in sorted(fs.find(root)):
        print(f"  {path.removeprefix(root + '/')}")
