"""Printing helpers. Nothing here changes the table; it only reads.

Works the same with any catalog: everything comes from the table object that the catalog returned.
"""

import s3fs
from pyiceberg.table import Table


def header(title: str) -> None:
    print(f"\n{'=' * 78}\n{title}\n{'=' * 78}")


def state(table: Table) -> None:
    """What to look at after every commit: the catalog's pointer to the current metadata.json."""
    table.refresh()  # ask the catalog again for the table's current state
    print(f"Catalog points at: {table.metadata_location}")


def storage(table: Table) -> None:
    """Every object stored in RustFS under the table's location.

    Uses the S3 settings the table was loaded with: the keys from .pyiceberg.yaml for the sql
    catalog, or the temporary credentials Polaris vended for this table.
    """
    io = table.io.properties
    fs = s3fs.S3FileSystem(
        key=io.get("s3.access-key-id"),
        secret=io.get("s3.secret-access-key"),
        token=io.get("s3.session-token"),
        client_kwargs={"endpoint_url": io.get("s3.endpoint"), "region_name": io.get("s3.region", "us-east-1")},
    )
    root = table.location().removeprefix("s3://")
    for path in sorted(fs.find(root)):
        print(f"  {path.removeprefix(root + '/')}")
