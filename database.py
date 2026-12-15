import sqlite3
import json
import shutil
from pathlib import Path
from datetime import datetime


class DatabaseManager:
    """
    Nova CBC Analyzer Database v2
    Single-table architecture.
    """

    def __init__(self, db_name="cbc_records.db"):
        self.db_path = Path(db_name)
        self.backup_dir = Path("backup")
        self.backup_dir.mkdir(exist_ok=True)
        self.init_db()

    def connect(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def init_db(self):
        with self.connect() as conn:
            cur = conn.cursor()

            cur.execute("""
            CREATE TABLE IF NOT EXISTS doctors(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL
            )
            """)

            cur.execute("""
            CREATE TABLE IF NOT EXISTS records(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                patient_name TEXT,
                patient_pid TEXT,
                gender TEXT,
                age TEXT,
                ref_by TEXT,
                reg_date TEXT,
                sample_date TEXT,
                report_date TEXT,
                sample_type TEXT,
                report_json TEXT NOT NULL,
                raw_data TEXT,
                lims_patient_id TEXT DEFAULT '',
                lims_order_no TEXT DEFAULT '',
                sync_status TEXT DEFAULT 'PENDING_ID',
                synced_at TEXT DEFAULT '',
                sync_error TEXT DEFAULT '',
                lims_response_json TEXT DEFAULT ''
            )
            """)

            existing_cols = {
                r[1] for r in cur.execute("PRAGMA table_info(records)").fetchall()
            }
            migrations = {
                "lims_patient_id": "TEXT DEFAULT ''",
                "lims_order_no": "TEXT DEFAULT ''",
                "sync_status": "TEXT DEFAULT 'PENDING_ID'",
                "synced_at": "TEXT DEFAULT ''",
                "sync_error": "TEXT DEFAULT ''",
                "lims_response_json": "TEXT DEFAULT ''",
            }
            for col_name, col_def in migrations.items():
                if col_name not in existing_cols:
                    cur.execute(f"ALTER TABLE records ADD COLUMN {col_name} {col_def}")

            cur.execute("SELECT COUNT(*) FROM doctors")
            if cur.fetchone()[0] == 0:
                cur.execute("INSERT INTO doctors(name) VALUES('SELF')")

    # ---------------- Doctors ---------------- #

    def get_all_doctors(self):
        with self.connect() as conn:
            cur = conn.cursor()
            cur.execute("SELECT name FROM doctors ORDER BY name")
            return [r[0] for r in cur.fetchall()]

    def add_doctor(self, name):
        name = name.strip().upper()
        if not name:
            return False
        try:
            with self.connect() as conn:
                conn.execute(
                    "INSERT INTO doctors(name) VALUES(?)",
                    (name,)
                )
            return True
        except sqlite3.IntegrityError:
            return False

    # ---------------- Records ---------------- #

    def add_record(self, data, raw_data=""):
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        lims_pid = str(data.get("LIMS_PATIENT_ID", "") or "").strip()
        sync_status = str(data.get("SYNC_STATUS") or ("READY_TO_SYNC" if lims_pid else "PENDING_ID"))

        with self.connect() as conn:
            cur = conn.cursor()

            cur.execute("""
            INSERT INTO records(
                patient_name,
                patient_pid,
                gender,
                age,
                ref_by,
                reg_date,
                sample_date,
                report_date,
                sample_type,
                report_json,
                raw_data,
                lims_patient_id,
                sync_status
            )
            VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)
            """, (
                data.get("PATIENT", ""),
                data.get("PATIENT_ID", ""),
                data.get("GENDER", ""),
                data.get("AGE", ""),
                data.get("REF_BY", "SELF"),
                data.get("REG_DATE", now),
                data.get("SAMPLE_DATE", ""),
                data.get("REPORT_DATE", ""),
                data.get("SAMPLE_TYPE", ""),
                json.dumps(data),
                raw_data,
                lims_pid,
                sync_status,
            ))

            return cur.lastrowid, now

    def update_record(self, record_id, data):
        lims_pid = str(data.get("LIMS_PATIENT_ID", "") or "").strip()
        with self.connect() as conn:
            conn.execute("""
            UPDATE records
            SET patient_name=?,
                patient_pid=?,
                gender=?,
                age=?,
                ref_by=?,
                reg_date=?,
                sample_date=?,
                report_date=?,
                sample_type=?,
                report_json=?,
                lims_patient_id=?
            WHERE id=?
            """, (
                data.get("PATIENT", ""),
                data.get("PATIENT_ID", ""),
                data.get("GENDER", ""),
                data.get("AGE", ""),
                data.get("REF_BY", "SELF"),
                data.get("REG_DATE", ""),
                data.get("SAMPLE_DATE", ""),
                data.get("REPORT_DATE", ""),
                data.get("SAMPLE_TYPE", ""),
                json.dumps(data),
                lims_pid,
                record_id
            ))

    def delete_record(self, record_id):
        # The UI wrap this in a try/except, so we can just let sqlite3 raise any issues naturally.
        with self.connect() as conn:
            conn.execute("DELETE FROM records WHERE id=?", (record_id,))

    def get_record(self, record_id):
        with self.connect() as conn:
            cur = conn.cursor()
            cur.execute("SELECT report_json, reg_date FROM records WHERE id=?", (record_id,))
            row = cur.fetchone()
            if not row:
                return None, None
            return json.loads(row["report_json"]), row["reg_date"]

    def get_record_full(self, record_id):
        with self.connect() as conn:
            cur = conn.cursor()
            cur.execute("SELECT * FROM records WHERE id=?", (record_id,))
            row = cur.fetchone()
            if not row:
                return None
            data = json.loads(row["report_json"])
            if row["lims_patient_id"] and not data.get("LIMS_PATIENT_ID"):
                data["LIMS_PATIENT_ID"] = row["lims_patient_id"]
            return {
                "id": row["id"],
                "data": data,
                "reg_date": row["reg_date"],
                "raw_data": row["raw_data"] or "",
                "lims_patient_id": row["lims_patient_id"] or "",
                "lims_order_no": row["lims_order_no"] or "",
                "sync_status": row["sync_status"] or "PENDING_ID",
                "synced_at": row["synced_at"] or "",
                "sync_error": row["sync_error"] or "",
                "lims_response_json": row["lims_response_json"] or "",
            }

    def queue_for_lims_sync(self, record_id, lims_patient_id):
        with self.connect() as conn:
            conn.execute(
                """
                UPDATE records
                SET lims_patient_id=?,
                    sync_status='READY_TO_SYNC',
                    sync_error=''
                WHERE id=?
                """,
                (str(lims_patient_id or "").strip(), record_id),
            )

    def update_sync_result(self, record_id, sync_status, lims_order_no="", sync_error="", lims_response=None):
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        synced_at = now if sync_status == "SYNCED" else ""
        resp_str = json.dumps(lims_response) if lims_response is not None else ""
        with self.connect() as conn:
            conn.execute(
                """
                UPDATE records
                SET sync_status=?,
                    lims_order_no=CASE WHEN ? != '' THEN ? ELSE lims_order_no END,
                    synced_at=CASE WHEN ? != '' THEN ? ELSE synced_at END,
                    sync_error=?,
                    lims_response_json=CASE WHEN ? != '' THEN ? ELSE lims_response_json END
                WHERE id=?
                """,
                (
                    sync_status,
                    lims_order_no, lims_order_no,
                    synced_at, synced_at,
                    sync_error,
                    resp_str, resp_str,
                    record_id,
                ),
            )

    def get_pending_sync_records(self, limit=20):
        with self.connect() as conn:
            cur = conn.cursor()
            cur.execute(
                """
                SELECT * FROM records
                WHERE sync_status IN ('READY_TO_SYNC', 'FAILED')
                  AND TRIM(COALESCE(lims_patient_id, '')) != ''
                ORDER BY id ASC
                LIMIT ?
                """,
                (limit,),
            )
            return cur.fetchall()

    def get_last_record(self):
        with self.connect() as conn:
            cur = conn.cursor()
            cur.execute("SELECT id FROM records ORDER BY id DESC LIMIT 1")
            row = cur.fetchone()
            return row["id"] if row else None

    def get_prev_id(self, current_id):
        with self.connect() as conn:
            cur = conn.cursor()
            cur.execute(
                "SELECT id FROM records WHERE id < ? ORDER BY id DESC LIMIT 1",
                (current_id,)
            )
            row = cur.fetchone()
            return row["id"] if row else None

    def get_next_id(self, current_id):
        with self.connect() as conn:
            cur = conn.cursor()
            cur.execute(
                "SELECT id FROM records WHERE id > ? ORDER BY id ASC LIMIT 1",
                (current_id,)
            )
            row = cur.fetchone()
            return row["id"] if row else None

    def search_records(self,
                       patient_name="",
                       patient_pid="",
                       ref_by="",
                       date_from="",
                       date_to=""):
        sql = "SELECT * FROM records WHERE 1=1"
        params = []

        if patient_name:
            sql += " AND patient_name LIKE ?"
            params.append(f"%{patient_name}%")

        if patient_pid:
            sql += " AND patient_pid LIKE ?"
            params.append(f"%{patient_pid}%")

        if ref_by:
            sql += " AND ref_by LIKE ?"
            params.append(f"%{ref_by}%")

        if date_from:
            sql += " AND reg_date >= ?"
            params.append(date_from)

        if date_to:
            sql += " AND reg_date <= ?"
            params.append(date_to)

        sql += " ORDER BY id DESC"

        with self.connect() as conn:
            cur = conn.cursor()
            cur.execute(sql, params)
            return cur.fetchall()

    # ---------------- Maintenance ---------------- #

    def create_backup(self):
        if not self.db_path.exists():
            return None

        ts = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        dest = self.backup_dir / f"cbc_records_{ts}.db"
        shutil.copy2(self.db_path, dest)
        return dest

    def restore_backup(self, backup_file):
        shutil.copy2(backup_file, self.db_path)

    def get_backups(self):
        return sorted(self.backup_dir.glob("*.db"), reverse=True)

    def optimize_database(self):
        with self.connect() as conn:
            conn.execute("VACUUM")