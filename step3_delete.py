"""Step 3: delete rows with a filter."""

from pyiceberg.expressions import EqualTo

import show
from catalog import get_catalog
from events_table import TABLE


def main() -> None:
    table = get_catalog().load_table(TABLE)

    show.header("Step 3: delete rows where user = 'bob'")
    table.delete(EqualTo("user", "bob"))
    show.state(table)
    print("-> The data file holding Bob's row was rewritten without it.")
    print("   The old file is not deleted: older versions of the table still reference it.")


if __name__ == "__main__":
    main()
