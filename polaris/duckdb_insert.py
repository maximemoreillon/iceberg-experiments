"""Insert rows into the Polaris table with DuckDB.

Run after the steps have been run with `default-catalog: polaris` in .pyiceberg.yaml:
    python polaris/duckdb_insert.py

Writes to the table: each run adds the same readings again as one more commit
(re-run step 1 to reset the table).

DuckDB writes the Parquet files to RustFS with the temporary credentials Polaris vends,
then commits a new snapshot through Polaris. Polaris holds the table's only
"current metadata.json" pointer, so every engine using Polaris (PyIceberg included)
sees DuckDB's rows the next time it loads the table.
"""

from duckdb_queries import connect, run

TABLE = "polaris.iot.sensor_readings"


def main() -> None:
    con = connect()

    run(con, "Row count before", f"SELECT count(*) AS readings FROM {TABLE}")

    sql = f"""
        INSERT INTO {TABLE} (sensor_id, ts, temperature) VALUES
            ('kitchen', TIMESTAMP '2026-12-04 09:00', 21.9),
            ('garage',  TIMESTAMP '2026-12-04 09:00', 5.8)
    """
    print(f"\n-- Insert two readings (one commit, through Polaris)\n{sql.strip()}\n")
    con.execute(sql)

    run(con, "Row count after", f"SELECT count(*) AS readings FROM {TABLE}")

    run(
        con,
        "Snapshots, newest first: the top one is DuckDB's commit",
        f"""
        SELECT sequence_number, snapshot_id, timestamp_ms AS committed_at, operation
        FROM iceberg_snapshots({TABLE})
        ORDER BY sequence_number DESC
        """,
    )


if __name__ == "__main__":
    main()
