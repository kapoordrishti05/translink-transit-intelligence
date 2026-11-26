
from backend.gtfs_processor import download_latest_gtfs
from backend.gtfs_importer import import_latest_gtfs


def run_update():
    print("Starting weekly GTFS update...")

    result = download_latest_gtfs()

    if result["status"] == "updated":
        print("New GTFS feed detected. Importing into PostgreSQL...")
        import_latest_gtfs()
        print("Weekly GTFS update completed successfully.")

    elif result["status"] == "unchanged":
        print("GTFS feed has not changed. Database import skipped.")

    else:
        raise RuntimeError(f"Unexpected download result: {result}")


if __name__ == "__main__":
    run_update()
