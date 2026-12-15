import json
import threading
import urllib.error
import urllib.parse
import urllib.request
from PySide6.QtCore import QThread, Signal

import database


def build_cbc_sync_payload(record_id, cbc_data, lims_patient_id, raw_hl7="", config_data=None):
    """Build the complete CBC payload (all parameters, units, ref ranges, metadata, and config snapshot)."""
    cfg = config_data or {}
    config_snapshot = {
        "abs_unit": cfg.get("abs_unit", "10³/μL"),
        "ref_ranges_general": cfg.get("ref_ranges_general", {}),
        "ref_ranges_10_3": cfg.get("ref_ranges_10_3", {}),
        "ref_ranges_cells": cfg.get("ref_ranges_cells", {}),
    }
    return {
        "lims_patient_id": str(lims_patient_id or "").strip(),
        "machine_sample_id": str(cbc_data.get("PATIENT_ID", "") or "").strip(),
        "analyzer_model": "Erba H560",
        "erba_record_id": record_id,
        "abs_unit": config_snapshot["abs_unit"],
        "config_snapshot": config_snapshot,
        "cbc_data": cbc_data,
        "raw_hl7": raw_hl7 or "",
    }


class LimsClient:
    """Lightweight HTTP client for Labora+ LIMS LIS endpoints using Python stdlib."""

    def __init__(self, base_url, api_key="", timeout=12.0):
        self.base_url = (base_url or "").strip().rstrip("/")
        self.api_key = (api_key or "").strip()
        self.timeout = float(timeout)

    def _request(self, method, path, payload=None):
        if not self.base_url:
            return False, "LIMS Server URL is not configured."

        url = f"{self.base_url}{path}"
        headers = {"Accept": "application/json"}
        if self.api_key:
            headers["X-LIS-API-Key"] = self.api_key

        body = None
        if payload is not None:
            body = json.dumps(payload).encode("utf-8")
            headers["Content-Type"] = "application/json"

        req = urllib.request.Request(url, data=body, headers=headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                raw = resp.read().decode("utf-8", errors="replace")
                data = json.loads(raw) if raw.strip() else {}
                return True, data
        except urllib.error.HTTPError as exc:
            raw_err = exc.read().decode("utf-8", errors="replace")
            try:
                err_json = json.loads(raw_err)
                msg = err_json.get("error") or err_json.get("message") or f"HTTP {exc.code}"
            except Exception:
                msg = raw_err.strip() or f"HTTP {exc.code}"
            return False, msg
        except urllib.error.URLError as exc:
            return False, f"Connection failed: {exc.reason}"
        except Exception as exc:
            return False, str(exc)

    def ping(self):
        return self._request("GET", "/api/lis/ping")

    def lookup_patient(self, query):
        encoded = urllib.parse.quote(str(query or "").strip())
        return self._request("GET", f"/api/lis/lookup?query={encoded}")

    def push_cbc_record(self, payload):
        return self._request("POST", "/api/lis/cbc-results", payload=payload)


class LimsSyncWorker(QThread):
    """Background outbox worker that pushes queued CBC records to LIMS with automatic retries."""

    sync_result_signal = Signal(int, bool, str, str)

    def __init__(self, config_mgr, db_path="cbc_records.db", poll_interval=15.0):
        super().__init__()
        self.config_mgr = config_mgr
        self.db_path = db_path
        self.poll_interval = poll_interval
        self._running = True
        self._wake_event = threading.Event()

    def trigger_sync(self):
        self._wake_event.set()

    def stop(self):
        self._running = False
        self._wake_event.set()

    def run(self):
        db = database.DatabaseManager(self.db_path)
        while self._running:
            try:
                cfg = self.config_mgr.loadConfig()
                if cfg.get("lims_enabled", True) and (cfg.get("lims_url") or "").strip():
                    client = LimsClient(
                        cfg.get("lims_url", ""),
                        cfg.get("lims_api_key", ""),
                        timeout=15.0,
                    )
                    pending_rows = db.get_pending_sync_records(limit=20)
                    for row in pending_rows:
                        if not self._running:
                            break
                        rec_id = row["id"]
                        lims_pid = (row["lims_patient_id"] or "").strip()
                        if not lims_pid:
                            continue
                        try:
                            cbc_data = json.loads(row["report_json"])
                        except Exception as exc:
                            db.update_sync_result(rec_id, "FAILED", sync_error=f"Invalid JSON: {exc}")
                            self.sync_result_signal.emit(rec_id, False, f"Invalid record JSON: {exc}", "")
                            continue

                        payload = build_cbc_sync_payload(
                            record_id=rec_id,
                            cbc_data=cbc_data,
                            lims_patient_id=lims_pid,
                            raw_hl7=row["raw_data"] or "",
                            config_data=cfg,
                        )
                        ok, resp = client.push_cbc_record(payload)
                        if ok:
                            res_obj = resp.get("result", {}) if isinstance(resp, dict) else {}
                            order_no = str(res_obj.get("order_no") or "")
                            msg = resp.get("message") if isinstance(resp, dict) else "Synced to LIMS."
                            db.update_sync_result(
                                rec_id,
                                "SYNCED",
                                lims_order_no=order_no,
                                sync_error="",
                                lims_response=resp,
                            )
                            self.sync_result_signal.emit(rec_id, True, msg, order_no)
                        else:
                            err_msg = str(resp)
                            db.update_sync_result(rec_id, "FAILED", sync_error=err_msg)
                            self.sync_result_signal.emit(rec_id, False, err_msg, "")
            except Exception as exc:
                print(f"[LimsSyncWorker] Cycle error: {exc}")

            self._wake_event.wait(timeout=self.poll_interval)
            self._wake_event.clear()
