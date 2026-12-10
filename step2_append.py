"""Step 2: two appends, i.e. two commits."""

from datetime import datetime

import show
from catalog import get_catalog
from events_table import TABLE, make_events


def main() -> None:
    table = get_catalog().load_table(TABLE)

    show.header("Step 2a: first append (commit #1)")
    table.append(
        make_events(
            [
                (1, datetime(2026, 12, 1, 9, 0), "alice", "login"),
                (2, datetime(2026, 12, 1, 9, 5), "bob", "login"),
                (3, datetime(2026, 12, 2, 14, 0), "alice", "purchase"),
            ]
        )
    )
    show.state(table)
    print("-> Two data files: one per day partition (Dec 1 and Dec 2).")

    show.header("Step 2b: second append (commit #2)")
    table.append(make_events([(4, datetime(2026, 12, 3, 10, 0), "carol", "login")]))
    show.state(table)
    print("-> The old metadata.json is still there; the catalog simply points at a new one.")


if __name__ == "__main__":
    main()
