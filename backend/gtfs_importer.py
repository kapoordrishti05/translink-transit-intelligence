
from pathlib import Path
from io import StringIO

import pandas as pd

from .db import get_connection

PROJECT_ROOT = Path(__file__).resolve().parent.parent
GTFS_FOLDER = PROJECT_ROOT / "Tests_Run_on_Data" / "google_transit"


TABLE_COLUMNS = {
    "routes": [
        "route_id", "agency_id", "route_short_name", "route_long_name",
        "route_desc", "route_type", "route_url", "route_color",
        "route_text_color"
    ],
    "trips": [
        "route_id", "service_id", "trip_id", "trip_headsign",
        "trip_short_name", "direction_id", "block_id", "shape_id",
        "wheelchair_accessible", "bikes_allowed"
    ],
    "stop_times": [
        "trip_id", "arrival_time", "departure_time", "stop_id",
        "stop_sequence", "stop_headsign", "pickup_type",
        "drop_off_type", "shape_dist_traveled", "timepoint"
    ],
    "stops": [
        "stop_id", "stop_code", "stop_name", "stop_desc",
        "stop_lat", "stop_lon", "zone_id", "stop_url",
        "location_type", "parent_station", "wheelchair_boarding"
    ],
    "calendar": [
        "service_id", "monday", "tuesday", "wednesday", "thursday",
        "friday", "saturday", "sunday", "start_date", "end_date"
    ],
    "calendar_dates": [
        "service_id", "date", "exception_type"
    ]
}


REQUIRED_COLUMNS = {
    "routes": ["route_id", "route_short_name", "route_type"],
    "trips": ["route_id", "service_id", "trip_id"],
    "stop_times": [
        "trip_id", "arrival_time", "departure_time",
        "stop_id", "stop_sequence"
    ],
    "stops": ["stop_id", "stop_name"],
    "calendar": [
        "service_id", "monday", "tuesday", "wednesday",
        "thursday", "friday", "saturday", "sunday",
        "start_date", "end_date"
    ],
    "calendar_dates": ["service_id", "date", "exception_type"]
}


def read_gtfs_file(table_name):
    file_path = GTFS_FOLDER / f"{table_name}.txt"

    if not file_path.exists():
        raise FileNotFoundError(f"Missing GTFS file: {file_path}")

    dataframe = pd.read_csv(
        file_path,
        dtype=str,
        keep_default_na=False
    )

    missing = [
        column for column in REQUIRED_COLUMNS[table_name]
        if column not in dataframe.columns
    ]

    if missing:
        raise ValueError(
            f"{table_name}.txt is missing required columns: {missing}"
        )

    for column in TABLE_COLUMNS[table_name]:
        if column not in dataframe.columns:
            dataframe[column] = None

    dataframe = dataframe[TABLE_COLUMNS[table_name]].copy()
    dataframe = dataframe.replace("", None)

    if table_name == "calendar":
        for column in ["start_date", "end_date"]:
            dataframe[column] = pd.to_datetime(
                dataframe[column],
                format="%Y%m%d",
                errors="raise"
            ).dt.strftime("%Y-%m-%d")

    if table_name == "calendar_dates":
        dataframe["date"] = pd.to_datetime(
            dataframe["date"],
            format="%Y%m%d",
            errors="raise"
        ).dt.strftime("%Y-%m-%d")

    return dataframe


def copy_to_staging(cursor, table_name, dataframe):
    staging_table = f"stage_{table_name}"
    columns = TABLE_COLUMNS[table_name]

    cursor.execute(
        f"CREATE TEMP TABLE {staging_table} "
        f"(LIKE public.{table_name} INCLUDING DEFAULTS) "
        "ON COMMIT DROP"
    )

    buffer = StringIO()
    dataframe.to_csv(
        buffer,
        index=False,
        header=False,
        na_rep="\\N"
    )
    buffer.seek(0)

    column_list = ", ".join(columns)

    cursor.copy_expert(
        f"COPY {staging_table} ({column_list}) "
        "FROM STDIN WITH (FORMAT CSV, NULL '\\N')",
        buffer
    )


def import_latest_gtfs():
    print("Reading the latest GTFS files...")

    dataframes = {
        table: read_gtfs_file(table)
        for table in TABLE_COLUMNS
    }

    print("GTFS files loaded:")
    for table, dataframe in dataframes.items():
        print(f"  {table}: {len(dataframe)} rows")

    connection = get_connection()

    try:
        cursor = connection.cursor()

        print("\nCreating staging tables and loading data...")

        for table, dataframe in dataframes.items():
            copy_to_staging(cursor, table, dataframe)

        print("Staging completed. Replacing database tables...")

        table_order = [
            "calendar_dates",
            "calendar",
            "stop_times",
            "trips",
            "stops",
            "routes"
        ]

        for table in table_order:
            columns = TABLE_COLUMNS[table]
            column_list = ", ".join(columns)

            cursor.execute(f"DELETE FROM public.{table}")

            cursor.execute(
                f"INSERT INTO public.{table} ({column_list}) "
                f"SELECT {column_list} FROM stage_{table}"
            )

        print("\nChecking imported row counts...")

        for table, dataframe in dataframes.items():
            cursor.execute(f"SELECT COUNT(*) FROM public.{table}")
            actual_count = cursor.fetchone()[0]
            expected_count = len(dataframe)

            print(
                f"  {table}: expected {expected_count}, "
                f"imported {actual_count}"
            )

            if actual_count != expected_count:
                raise ValueError(
                    f"Row count mismatch in {table}"
                )

        connection.commit()
        print("\nSUCCESS: All six GTFS tables were imported.")

    except Exception:
        connection.rollback()
        print("\nIMPORT FAILED. Database changes were rolled back.")
        raise

    finally:
        connection.close()


if __name__ == "__main__":
    import_latest_gtfs()
