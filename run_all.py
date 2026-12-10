"""Run every step in order, from a fresh table. Same as running step1 ... step5 one by one.

Run from the project root: python run_all.py (uses default-catalog from .pyiceberg.yaml)"""

import step1_create_table
import step2_append
import step3_delete
import step4_query
import step5_storage

STEPS = [
    step1_create_table,
    step2_append,
    step3_delete,
    step4_query,
    step5_storage,
]

if __name__ == "__main__":
    for step in STEPS:
        step.main()
