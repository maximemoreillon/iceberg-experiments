"""Shared connection settings for the local stack in docker-compose.yml.

- Catalog: PostgreSQL (PyIceberg's SQL catalog; same table layout as the JDBC catalog)
- Warehouse: RustFS bucket s3://warehouse (S3-compatible)
"""

from pyiceberg.catalog.sql import SqlCatalog

POSTGRES_URI = "postgresql+psycopg2://iceberg:iceberg@localhost:5432/iceberg"

S3_PROPERTIES = {
    "s3.endpoint": "http://localhost:9000",
    "s3.access-key-id": "rustfsadmin",
    "s3.secret-access-key": "rustfsadmin",
    "s3.region": "us-east-1",
    "s3.path-style-access": "true",  # RustFS serves buckets as paths, not subdomains
}


def get_catalog() -> SqlCatalog:
    return SqlCatalog(
        "demo",  # stored in the catalog_name column, so several catalogs can share one database
        uri=POSTGRES_URI,
        warehouse="s3://warehouse",
        **S3_PROPERTIES,
    )
