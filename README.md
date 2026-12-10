# Iceberg experiments

Learning Apache Iceberg with PyIceberg, a PostgreSQL catalog and RustFS (S3-compatible) storage.

## Setup

```bash
docker compose up -d                       # Postgres (catalog) + RustFS (warehouse bucket)
python3.13 -m venv .venv
.venv/bin/pip install -r requirements.txt
source .venv/bin/activate
```

## Files

| File | Role |
|---|---|
| `docker-compose.yml` | Postgres on :5432, RustFS on :9000 (S3 API) and :9001 (console), creates the `warehouse` bucket |
| `catalog.py` | How to connect: Postgres URI + S3 settings, `get_catalog()` |
| `readings_table.py` | What the example table `learn.readings` (sensor temperatures) looks like: schema, partitioning, `make_readings()` |
| `show.py` | Read-only printing helpers: catalog row in Postgres, files in RustFS |
| `step1_create_table.py` | Create (or re-create) the empty table |
| `step2_append.py` | Two appends → two commits |
| `step3_delete.py` | Delete rows with a filter |
| `step4_partition_pruning.py` | Which files a filtered scan reads (read-only) |
| `step5_storage.py` | Everything stored in RustFS for the table (read-only) |
| `run_all.py` | Steps 1–5 in order |

Run the steps in order (`python step1_create_table.py`, then step 2, …). Step 1 resets the table,
so you can always start over. Between steps, look at:

- the catalog: `docker exec -it iceberg-postgres psql -U iceberg -c "SELECT * FROM iceberg_tables;"`
- the files: RustFS console at http://localhost:9001 (`rustfsadmin` / `rustfsadmin`)
