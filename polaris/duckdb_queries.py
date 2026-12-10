"""Query the Polaris table with SQL, using DuckDB as the query engine. Read-only.

Run after the steps have been run with `default-catalog: polaris` in .pyiceberg.yaml:
    python polaris/duckdb_queries.py

DuckDB is a different engine from PyIceberg, but it finds the same table through the same REST catalog:
  1. it gets an OAuth2 token from Polaris (client id + secret),
  2. asks Polaris for the table: Polaris answers with the metadata.json location + temporary S3 credentials,
  3. reads metadata and Parquet files straight from RustFS, and runs the SQL itself.
"""

import duckdb

from settings import POLARIS_CATALOG, POLARIS_CLIENT_ID, POLARIS_CLIENT_SECRET, POLARIS_URL


def connect() -> duckdb.DuckDBPyConnection:
    """An in-memory DuckDB with the Polaris catalog attached as the database `polaris`."""
    con = duckdb.connect()  # nothing is stored locally
    con.execute("INSTALL iceberg; LOAD iceberg;")  # downloaded once, then cached in ~/.duckdb

    con.execute(f"""
        CREATE SECRET polaris_secret (
            TYPE iceberg,
            CLIENT_ID '{POLARIS_CLIENT_ID}',
            CLIENT_SECRET '{POLARIS_CLIENT_SECRET}',
            OAUTH2_SERVER_URI '{POLARIS_URL}/api/catalog/v1/oauth/tokens',
            OAUTH2_SCOPE 'PRINCIPAL_ROLE:ALL'
        )
    """)

    # Polaris catalog `lab` becomes a DuckDB database called `polaris`: tables are polaris.<namespace>.<table>
    con.execute(f"""
        ATTACH '{POLARIS_CATALOG}' AS polaris (
            TYPE iceberg,
            ENDPOINT '{POLARIS_URL}/api/catalog',
            SECRET polaris_secret,
            ACCESS_DELEGATION_MODE 'vended_credentials'
        )
    """)
    return con


def run(con: duckdb.DuckDBPyConnection, title: str, sql: str) -> None:
    print(f"\n-- {title}\n{sql.strip()}\n")
    print(con.sql(sql))


def main() -> None:
    con = connect()

    run(
        con,
        "Tables in the Polaris catalog",
        "SELECT database_name, schema_name, table_name FROM duckdb_tables() WHERE database_name = 'polaris'",
    )

    run(con, "All readings", "SELECT * FROM polaris.iot.sensor_readings ORDER BY ts, sensor_id")

    run(
        con,
        "Daily average temperature per sensor",
        """
        SELECT sensor_id, ts::DATE AS day, round(avg(temperature), 1) AS avg_temp_c
        FROM polaris.iot.sensor_readings
        GROUP BY ALL
        ORDER BY sensor_id, day
        """,
    )

    run(
        con,
        "Coldest reading since Dec 3",
        """
        SELECT sensor_id, ts, temperature
        FROM polaris.iot.sensor_readings
        WHERE ts >= TIMESTAMP '2026-12-03'
        ORDER BY temperature
        LIMIT 1
        """,
    )


if __name__ == "__main__":
    main()
