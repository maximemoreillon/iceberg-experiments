# Iceberg experiments

Learning Apache Iceberg with PyIceberg and RustFS (S3-compatible) storage, with two catalogs to choose from:

| | `sql` (start here) | `polaris` |
|---|---|---|
| Catalog | PostgreSQL, accessed directly by PyIceberg | Polaris, an Iceberg REST catalog (HTTP), storing its state in Postgres |
| S3 credentials | RustFS admin keys, in `.pyiceberg.yaml` | none in the config: Polaris vends temporary ones per table |
| Tables stored under | `s3://warehouse/iot/...` | `s3://warehouse/polaris/iot/...` |
| Extras | | DuckDB queries and inserts into the same table with SQL |

The scripts contain no catalog logic: they call `load_catalog()`, and **`.pyiceberg.yaml`** decides
which catalog that is. Switch by editing one line:

```yaml
default-catalog: sql        # sql | polaris
```

## Setup

```bash
docker compose up -d                       # Postgres :5432 + RustFS :9000 (S3) / :9001 (console)
python3.13 -m venv .venv
.venv/bin/pip install -r requirements.txt
source .venv/bin/activate
```

For the `polaris` catalog as well:

```bash
docker compose --profile polaris up -d     # also starts Polaris on :8181
python polaris/setup_catalog.py            # once: creates the Polaris catalog `lab`
```

Run every script from this folder, by its path (e.g. `python step1_create_table.py`):
PyIceberg looks for `.pyiceberg.yaml` in the current directory.
(A `.pyiceberg.yaml` in your home directory, or in `$PYICEBERG_HOME`, would take precedence.)

## Files

```
.pyiceberg.yaml              the two catalogs (sql, polaris) and which one is the default
docker-compose.yml           Postgres, RustFS, the `warehouse` bucket; profile `polaris`: Polaris
requirements.txt

step1_create_table.py        create (or re-create) the empty table
step2_append.py              two appends -> two commits
step3_delete.py              delete rows with a filter
step4_query.py               read rows: filter, select columns, aggregate (read-only)
step5_storage.py             everything stored in RustFS for the table (read-only)
run_all.py                   steps 1-5 in order

utils/                       helpers for the steps
  sensor_readings.py         the example table iot.sensor_readings: schema, make_readings()
  show.py                    read-only printing helpers: the catalog's pointer, files in RustFS

polaris/                     Polaris-only extras: always use the polaris catalog
  settings.py                Polaris URL and credentials, read from .pyiceberg.yaml
  setup_catalog.py           creates the catalog `lab` and its grants (Polaris management API); safe to re-run
  duckdb_queries.py          SQL queries on the table with DuckDB, through Polaris (read-only)
  duckdb_insert.py           INSERT rows with DuckDB, through Polaris (writes)
```

Run the steps in order (`python step1_create_table.py`, then step 2, …) or all at once with
`python run_all.py`. Step 1 resets the table, so you can always start over.

Why `polaris/` has its own `settings.py` instead of using `utils/`: a script run by its path can only
import from its own folder. The steps are in the project root, so they see `utils/`; the Polaris
scripts are in `polaris/`, so they don't.

## Looking behind the scenes

Each step prints where the catalog points (`table.metadata_location`). To see where that pointer
is actually stored:

- `sql`: `docker exec -it iceberg-postgres psql -U iceberg -c "SELECT * FROM iceberg_tables;"`
- `polaris`: `docker exec -it iceberg-postgres psql -U iceberg -c "SELECT name, internal_properties ->> 'metadata-location' FROM polaris_schema.entities;"`
- the files: RustFS console at http://localhost:9001 (`rustfsadmin` / `rustfsadmin`)
