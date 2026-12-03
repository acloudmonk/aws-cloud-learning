"""Run a local backup and restore drill using disposable inventory data."""

from contextlib import closing
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
from time import monotonic


RTO_SECONDS = 30
RPO_SECONDS = 60


def read_inventory(database):
    with closing(sqlite3.connect(f"{database.as_uri()}?mode=ro", uri=True)) as connection:
        return dict(connection.execute("SELECT item_id, quantity FROM items"))


def backup_database(source, destination):
    with (
        closing(sqlite3.connect(f"{source.as_uri()}?mode=ro", uri=True)) as original,
        closing(sqlite3.connect(destination)) as copy,
    ):
        original.backup(copy)


def main():
    with TemporaryDirectory(prefix="aws-learning-lab-17-") as directory:
        workdir = Path(directory).resolve()
        primary = workdir / "primary.db"
        backup = workdir / "backup.db"
        restored = workdir / "restored.db"

        with closing(sqlite3.connect(primary)) as connection, connection:
            connection.execute(
                "CREATE TABLE items (item_id TEXT PRIMARY KEY, quantity INTEGER NOT NULL)"
            )
            connection.execute("INSERT INTO items VALUES (?, ?)", ("notebook", 8))

        baseline = read_inventory(primary)
        backup_point = monotonic()
        backup_database(primary, backup)

        with closing(sqlite3.connect(primary)) as connection, connection:
            connection.execute("UPDATE items SET quantity = ? WHERE item_id = ?", (12, "notebook"))
            connection.execute("INSERT INTO items VALUES (?, ?)", ("pen", 5))

        before_incident = read_inventory(primary)
        if before_incident != {"notebook": 12, "pen": 5}:
            raise RuntimeError("The post-backup writes did not reach the primary.")

        outage_started = monotonic()
        primary.rename(workdir / "unavailable-primary.db")
        backup_database(backup, restored)
        recovered = read_inventory(restored)
        if recovered != baseline:
            raise RuntimeError("The restored inventory differs from the backup baseline.")
        if recovered == before_incident:
            raise RuntimeError("The drill did not observe the expected post-backup data loss.")
        elapsed_recovery = monotonic() - outage_started
        recovery_point_gap = outage_started - backup_point

        print(f"Before incident: {before_incident}")
        print(f"After restore:   {recovered}")
        for item_id, previous_quantity in sorted(before_incident.items()):
            if item_id not in recovered:
                print(f"Missing row: {item_id} (pre-incident quantity {previous_quantity})")
            elif recovered[item_id] != previous_quantity:
                print(
                    f"Reverted quantity: {item_id} "
                    f"(pre-incident {previous_quantity}, restored {recovered[item_id]})"
                )

        rto_result = "met" if elapsed_recovery <= RTO_SECONDS else "missed"
        rpo_result = "met" if recovery_point_gap <= RPO_SECONDS else "missed"
        print(f"Database recovery time: {elapsed_recovery * 1000:.2f} ms (RTO {RTO_SECONDS}s, {rto_result})")
        print(f"Recovery-point gap: {recovery_point_gap * 1000:.2f} ms (RPO {RPO_SECONDS}s, {rpo_result})")


if __name__ == "__main__":
    main()
