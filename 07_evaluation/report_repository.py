import os
import json
import sqlite3

from pathlib import Path
from contextlib import closing
from datetime import datetime, timezone
from uuid import uuid4


# 1. Configure persistent storage
PROJECT_ROOT = Path(__file__).resolve().parents[1]

DB_PATH = Path(
    os.getenv(
        "REPORT_DB_PATH",
        str(PROJECT_ROOT / "data" / "reports.sqlite3"),
    )
)


# 2. Define the report repository
class ReportRepository:

    def __init__(self, db_path=DB_PATH):

        self.db_path = Path(db_path)

        self.db_path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        self.initialize()


    # 3. Open a database connection
    def connect(self):

        connection = sqlite3.connect(
            self.db_path,
            timeout=10,
        )

        connection.row_factory = sqlite3.Row

        return connection


    # 4. Initialize the database schema
    def initialize(self):

        with closing(self.connect()) as connection:

            with connection:

                connection.execute("""
                    CREATE TABLE IF NOT EXISTS reports (
                        report_id TEXT PRIMARY KEY,
                        result_json TEXT NOT NULL,
                        status TEXT NOT NULL
                            CHECK (
                                status IN (
                                    'pending',
                                    'approved',
                                    'rejected'
                                )
                            ),
                        created_at TEXT NOT NULL,
                        decided_at TEXT
                    )
                """)


    # 5. Create a pending report
    def create_report(self, result):

        if result.get("status") != "success":

            raise ValueError(
                "Successful calculations are required."
            )

        report_id = str(uuid4())

        created_at = datetime.now(
            timezone.utc
        ).isoformat()

        with closing(self.connect()) as connection:

            with connection:

                connection.execute(
                    """
                    INSERT INTO reports (
                        report_id,
                        result_json,
                        status,
                        created_at
                    )
                    VALUES (?, ?, ?, ?)
                    """,
                    (
                        report_id,
                        json.dumps(
                            result,
                            allow_nan=False,
                        ),
                        "pending",
                        created_at,
                    ),
                )

        return report_id


    # 6. Retrieve an existing report
    def get_report(self, report_id):

        with closing(self.connect()) as connection:

            row = connection.execute(
                """
                SELECT *
                FROM reports
                WHERE report_id = ?
                """,
                (report_id,),
            ).fetchone()

        if row is None:

            return None

        report = dict(row)

        report["result"] = json.loads(
            report.pop("result_json")
        )

        return report


    # 7. Approve or reject a pending report
    def decide(self, report_id, approved):

        if type(approved) is not bool:

            raise ValueError(
                "Approval must be a boolean."
            )

        status = (
            "approved"
            if approved
            else "rejected"
        )

        decided_at = datetime.now(
            timezone.utc
        ).isoformat()

        with closing(self.connect()) as connection:

            with connection:

                cursor = connection.execute(
                    """
                    UPDATE reports
                    SET status = ?,
                        decided_at = ?
                    WHERE report_id = ?
                    AND status = 'pending'
                    """,
                    (
                        status,
                        decided_at,
                        report_id,
                    ),
                )

                if cursor.rowcount != 1:

                    raise ValueError(
                        "Report not found or already decided."
                    )

        return status


    # 8. List pending reports
    def list_pending(self):

        with closing(self.connect()) as connection:

            rows = connection.execute("""
                SELECT report_id, created_at
                FROM reports
                WHERE status = 'pending'
                ORDER BY created_at DESC
            """).fetchall()

        return [
            dict(row)
            for row in rows
        ]