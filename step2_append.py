"""Step 2: two appends, i.e. two commits."""

from datetime import datetime

import show
from catalog import get_catalog
from readings_table import TABLE, make_readings


def main() -> None:
    table = get_catalog().load_table(TABLE)

    show.header("Step 2a: first append (commit #1)")
    table.append(
        make_readings(
            [
                ("kitchen", datetime(2026, 12, 1, 9, 0), 21.5),
                ("garage", datetime(2026, 12, 1, 9, 0), 8.2),
                ("garage", datetime(2026, 12, 1, 9, 15), 999.0),  # sensor glitch
                ("kitchen", datetime(2026, 12, 2, 9, 0), 22.1),
                ("garage", datetime(2026, 12, 2, 9, 0), 7.9),
            ]
        )
    )
    show.state(table)
    print("-> Two data files: one per day partition (Dec 1 and Dec 2).")

    show.header("Step 2b: second append (commit #2)")
    table.append(
        make_readings(
            [
                ("kitchen", datetime(2026, 12, 3, 9, 0), 21.8),
                ("garage", datetime(2026, 12, 3, 9, 0), 6.5),
            ]
        )
    )
    show.state(table)
    print("-> The old metadata.json is still there; the catalog simply points at a new one.")


if __name__ == "__main__":
    main()
