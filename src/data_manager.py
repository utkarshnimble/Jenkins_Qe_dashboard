import pandas as pd
import sqlite3
import time
from src.config import DashboardConfig

DB_FILE = DashboardConfig.DB_FILE


def init_db():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS jenkins_items
        (name TEXT, url TEXT, description TEXT, type TEXT, last_build_status TEXT, 
         last_build_url TEXT, folder TEXT, timestamp REAL,
         is_disabled INTEGER, last_build_date TEXT, last_successful_date TEXT,
         last_failed_date TEXT, days_since_last_build INTEGER, total_builds INTEGER,
         success_count INTEGER, failure_count INTEGER, success_rate REAL,
         is_test_job INTEGER, last_build_duration INTEGER, last_successful_duration INTEGER,
         last_failed_duration INTEGER, avg_build_duration REAL, avg_successful_duration REAL,
         avg_failed_duration REAL, min_build_duration INTEGER, max_build_duration INTEGER,
         total_build_duration INTEGER, build_test_results TEXT)
    """)
    # Ensure we have a uniqueness constraint for upsert logic
    c.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_jenkins_items_url ON jenkins_items(url)")
    
    # Lightweight migration: add description column if missing
    try:
        cols = c.execute("PRAGMA table_info('jenkins_items')").fetchall()
        col_names = {row[1] for row in cols}
        if "description" not in col_names:
            c.execute("ALTER TABLE jenkins_items ADD COLUMN description TEXT")
    except sqlite3.OperationalError:
        pass
    conn.commit()
    conn.close()


def get_cached_data():
    conn = sqlite3.connect(DB_FILE)
    try:
        # Get the data
        df = pd.read_sql_query(
            "SELECT name, url, description, type, last_build_status, last_build_url, folder, "
            "is_disabled, last_build_date, last_successful_date, last_failed_date, "
            "days_since_last_build, total_builds, success_count, failure_count, "
            "success_rate, is_test_job, last_build_duration, last_successful_duration, "
            "last_failed_duration, avg_build_duration, avg_successful_duration, "
            "avg_failed_duration, min_build_duration, max_build_duration, "
            "total_build_duration, build_test_results FROM jenkins_items",
            conn,
        )
        
        # Get the latest sync timestamp across rows
        timestamp_result = conn.execute("SELECT MAX(timestamp) FROM jenkins_items").fetchone()
        last_sync_timestamp = timestamp_result[0] if timestamp_result else None
        
        df["last_build_status"] = df["last_build_status"].fillna("Unknown")
        # Convert boolean columns
        df["is_disabled"] = df["is_disabled"].fillna(False).astype(bool)
        df["is_test_job"] = df["is_test_job"].fillna(False).astype(bool)
        # Fill NaN values for numeric columns
        df["success_rate"] = df["success_rate"].fillna(0.0)
        df["success_count"] = df["success_count"].fillna(0)
        df["failure_count"] = df["failure_count"].fillna(0)
        # Fill NaN values for duration columns
        duration_columns = ["last_build_duration", "last_successful_duration", "last_failed_duration",
                          "avg_build_duration", "avg_successful_duration", "avg_failed_duration",
                          "min_build_duration", "max_build_duration", "total_build_duration"]
        for col in duration_columns:
            df[col] = df[col].fillna(0)
        
        # Handle build_test_results JSON conversion
        if "build_test_results" in df.columns:
            import json
            df["build_test_results"] = df["build_test_results"].apply(
                lambda x: json.loads(x) if x and x != "[]" else []
            )
        
        return df, last_sync_timestamp
    except (pd.io.sql.DatabaseError, sqlite3.OperationalError):
        return None, None
    finally:
        conn.close()


def cache_data(df):
    conn = sqlite3.connect(DB_FILE)
    df["timestamp"] = time.time()
    
    # Handle the build_test_results column by converting it to JSON string
    if "build_test_results" in df.columns:
        import json
        df["build_test_results"] = df["build_test_results"].apply(
            lambda x: json.dumps(x) if x else "[]"
        )
        
        # Ensure description column exists in df if missing
        if "description" not in df.columns:
            df["description"] = None
    
    try:
        # Ensure table and unique index exist
        init_db()

        # Prepare UPSERT statement based on unique url
        columns = [
            "name", "url", "description", "type", "last_build_status", "last_build_url", "folder",
            "timestamp", "is_disabled", "last_build_date", "last_successful_date",
            "last_failed_date", "days_since_last_build", "total_builds", "success_count",
            "failure_count", "success_rate", "is_test_job", "last_build_duration",
            "last_successful_duration", "last_failed_duration", "avg_build_duration",
            "avg_successful_duration", "avg_failed_duration", "min_build_duration",
            "max_build_duration", "total_build_duration", "build_test_results"
        ]

        # Ensure all expected columns exist in DataFrame; add missing with None
        for col in columns:
            if col not in df.columns:
                df[col] = None

        placeholders = ", ".join(["?"] * len(columns))
        update_assignments = ", ".join([
            f"{col}=excluded.{col}" for col in columns if col != "url"
        ])

        upsert_sql = (
            f"INSERT INTO jenkins_items ({', '.join(columns)}) VALUES ({placeholders}) "
            f"ON CONFLICT(url) DO UPDATE SET {update_assignments}"
        )

        def to_iso_or_none(value):
            try:
                if value is None:
                    return None
                # Handle pandas Timestamp
                if hasattr(value, 'to_pydatetime'):
                    return value.to_pydatetime().isoformat()
                # Handle datetime
                if hasattr(value, 'isoformat'):
                    return value.isoformat()
                # Convert NaT string to None
                if isinstance(value, str) and value.lower() == 'nat':
                    return None
                return value
            except Exception:
                return value

        # Normalize types before insertion
        bool_cols = ["is_disabled", "is_test_job"]
        date_cols = ["last_build_date", "last_successful_date", "last_failed_date"]

        cursor = conn.cursor()
        for _, row in df[columns].iterrows():
            values = []
            for col in columns:
                v = row[col]
                if col in bool_cols:
                    v = int(bool(v)) if v is not None else 0
                elif col in date_cols:
                    v = to_iso_or_none(v)
                values.append(v)
            cursor.execute(upsert_sql, values)

        conn.commit()
    except Exception as e:
        print(f"Error caching data: {e}")
        conn.rollback()
        raise
    finally:
        conn.close()
