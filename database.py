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
                raw_data TEXT
            )
            """)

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
                raw_data
            )
            VALUES(?,?,?,?,?,?,?,?,?,?,?)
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
                raw_data
            ))

            return cur.lastrowid, now

    def update_record(self, record_id, data):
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
                report_json=?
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