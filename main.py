import sys
import os
import json
import base64
import socket
import ctypes
from datetime import datetime
from enum import Enum, auto

from PySide6.QtWidgets import (QApplication, QMainWindow, QMessageBox, QDialog, 
                               QVBoxLayout, QHBoxLayout, QGridLayout, QFormLayout, 
                               QGroupBox, QFrame, QSplitter, QDateEdit, 
                               QDateTimeEdit, QComboBox, QPlainTextEdit, 
                               QCheckBox, QProgressBar, QLineEdit, QPushButton, 
                               QLabel, QWidget, QGraphicsDropShadowEffect, QSizePolicy,
                               QFileDialog, QGraphicsOpacityEffect, QScrollArea, QTabWidget)
from PySide6.QtCore import QThread, Signal, Slot, QDate, QDateTime, Qt, QObject, QTimer, QPropertyAnimation, QEasingCurve
from PySide6.QtGui import QIcon, QFont, QPixmap, QColor

import parserModule
import database
import excel_manager
import licenseManager
import lims_sync

GLOBAL_STYLE = """
QMainWindow, QDialog { background-color: #f0f4f8; }
QLabel { font-weight: 600; color: #34495e; font-size: 10pt; }
QGroupBox { font-size: 11pt; font-weight: bold; color: #2980b9; border: 1px solid #dcdde1; border-radius: 8px; margin-top: 22px; background-color: #ffffff; }
QGroupBox::title { subcontrol-origin: margin; subcontrol-position: top left; left: 15px; top: 0px; padding: 0 5px; background-color: transparent; }
QLineEdit, QComboBox, QDateTimeEdit, QPlainTextEdit { border: 1px solid #bdc3c7; border-radius: 5px; padding: 6px 8px; background-color: #ffffff; color: #2c3e50; selection-background-color: #3498db; font-size: 10pt; min-height: 20px; }
QDateTimeEdit::drop-down { border-left: 1px solid #bdc3c7; width: 20px; }
QComboBox QAbstractItemView { background-color: #ffffff; color: #2c3e50; selection-background-color: #3498db; selection-color: #ffffff; border: 1px solid #bdc3c7; outline: none; }
QLineEdit:focus, QComboBox:focus, QDateTimeEdit:focus, QPlainTextEdit:focus { border: 1px solid #3498db; background-color: #fbfcff; }
QPushButton { background-color: #ffffff; color: #34495e; border: 1px solid #bdc3c7; border-bottom: 2px solid #95a5a6; border-radius: 5px; padding: 6px 14px; font-weight: bold; font-size: 9pt; }
QPushButton:hover { background-color: #ecf0f1; border-bottom: 1px solid #95a5a6; margin-top: 1px; }
QPushButton:disabled { background-color: #ecf0f1; color: #95a5a6; border: 1px solid #bdc3c7; }
QPushButton#primary_btn { background-color: #2980b9; color: #ffffff; border: 1px solid #2980b9; border-bottom: 2px solid #1c5980; }
QPushButton#primary_btn:hover { background-color: #3498db; border-bottom: 1px solid #1c5980; }
QPushButton#danger_btn { color: #c0392b; }
QPushButton#danger_btn:hover { background-color: #fce4e4; }
QProgressBar { border: 1px solid #bdc3c7; border-radius: 4px; text-align: center; color: #2c3e50; font-weight: bold; background-color: #ffffff; }
QProgressBar::chunk { background-color: #27ae60; border-radius: 3px; }
QCheckBox { font-size: 9pt; font-weight: bold; color: #34495e; }
QTabWidget::pane { border: 1px solid #bdc3c7; border-radius: 4px; background: white; }
QTabBar::tab { background: #ecf0f1; border: 1px solid #bdc3c7; padding: 6px 12px; margin-right: 2px; border-top-left-radius: 4px; border-top-right-radius: 4px; color: #34495e; font-weight: bold; }
QTabBar::tab:selected { background: #ffffff; border-bottom-color: #ffffff; color: #2980b9; }
"""

APP_ID = "CETEC.CBCAnalyzer.1.0"
if sys.platform == "win32": ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(APP_ID)

def resource_path(relative_path):
    if hasattr(sys, "_MEIPASS"): return os.path.join(sys._MEIPASS, relative_path)
    return os.path.join(os.path.abspath("."), relative_path)

class ConfigManager:
    def __init__(self, filepath="config.json"):
        self.filepath = filepath
        self.defaultConfig = {
    "ip": "192.168.62.79",
    "port": "8080",
    "abs_unit": "10³/μL",
    "sign_path": "",
    "lims_enabled": True,
    "lims_url": os.environ.get("LIMS_URL", "http://127.0.0.1:5000"),
    "lims_api_key": os.environ.get("LIS_API_KEY", ""),
    "lims_auto_sync_on_save": True,

    "ref_ranges_general": {
        "WBC": "4.5 - 10.0",
        "NEU%": "40.0 - 75.0",
        "LYM%": "20.0 - 50.0",
        "MON%": "3.0 - 10.0",
        "EOS%": "0.4 - 8.0",
        "BAS%": "0.0 - 1.0",

        "RBC": "3.80 - 5.10",
        "HGB": "11.5 - 15.0",
        "HCT": "35.0 - 45.0",

        "MCV": "82.0 - 100.0",
        "MCH": "27.0 - 34.0",
        "MCHC": "31.6 - 35.4",

        "RDW-CV": "11.0 - 16.0",
        "RDW-SD": "35.0 - 56.0",

        "PLT": "150 - 450",
        "MPV": "6.5 - 12.0",
        "PDW-CV": "9.0 - 17.0",
        "PDW-SD": "10.0 - 17.9",

        "PCT": "0.108 - 0.282",
        "P-LCR": "11.0 - 45.0",
        "P-LCC": "30 - 90"
    },

    "ref_ranges_10_3": {
        "NEU#": "1.80 - 6.30",
        "LYM#": "0.10 - 3.20",
        "MON#": "0.10 - 0.60",
        "EOS#": "0.02 - 0.52",
        "BAS#": "0.00 - 0.06"
    },

    "ref_ranges_cells": {
        "NEU#": "1800 - 6300",
        "LYM#": "100 - 3200",
        "MON#": "100 - 600",
        "EOS#": "20 - 520",
        "BAS#": "0 - 60"
    }
}

    def loadConfig(self):
        if not os.path.exists(self.filepath):
            self.saveConfig(self.defaultConfig)
            return self.defaultConfig
        try:
            with open(self.filepath, "r") as f: return json.load(f)
        except: return self.defaultConfig
        
    def saveConfig(self, configData):
        with open(self.filepath, "w") as f: json.dump(configData, f, indent=4)

class ConfigDialog(QDialog):
    def __init__(self, configMgr, db_manager, parent=None):
        super().__init__(parent)
        icon_path = resource_path("assets/icons/logo.ico")
        self.setWindowIcon(QIcon(icon_path))
        self.setWindowTitle("Machine Configuration")
        self.resize(450, 500) 
        self.setStyleSheet(GLOBAL_STYLE)
        self.configMgr = configMgr
        self.db = db_manager 

        layout = QVBoxLayout(self)

        header = QLabel("MACHINE CONFIGURATION")
        header.setStyleSheet("font-size: 12pt; font-weight: bold; margin-bottom: 5px;")
        layout.addWidget(header, alignment=Qt.AlignmentFlag.AlignCenter)
        
        self.tabs = QTabWidget()
        layout.addWidget(self.tabs)
        
        currentCfg = self.configMgr.loadConfig()
        
        # --- TAB 1: SYSTEM SETTINGS ---
        self.tab_system = QWidget()
        sys_layout = QVBoxLayout(self.tab_system)
        form_layout = QFormLayout()
        
        self.ip_addr_box = QLineEdit(currentCfg.get("ip", ""))
        self.port_no_box = QLineEdit(currentCfg.get("port", ""))
        self.abs_unit_box = QComboBox()
        self.abs_unit_box.addItems(["10³/μL", "cells/μL"])
        self.abs_unit_box.setCurrentText(currentCfg.get("abs_unit", "10³/μL"))
        
        self.sign_path_box = QLineEdit(currentCfg.get("sign_path", ""))
        self.sign_browse_btn = QPushButton("...")
        self.sign_browse_btn.setFixedWidth(40)
        self.sign_browse_btn.clicked.connect(self.browse_sign)
        sign_lay = QHBoxLayout()
        sign_lay.addWidget(self.sign_path_box)
        sign_lay.addWidget(self.sign_browse_btn)
        sign_lay.setContentsMargins(0, 0, 0, 0)
        
        form_layout.addRow(QLabel("IP ADDRESS:"), self.ip_addr_box)
        form_layout.addRow(QLabel("PORT NO:"), self.port_no_box)
        form_layout.addRow(QLabel("ABS UNIT:"), self.abs_unit_box)
        form_layout.addRow(QLabel("SIGNATURE:"), sign_lay)
        
        sys_layout.addLayout(form_layout)
        
        self.backup_btn = QPushButton("💾 BACKUP DATABASE")
        self.backup_btn.setStyleSheet("margin-top: 15px;") 
        self.backup_btn.clicked.connect(self.manual_backup)
        sys_layout.addWidget(self.backup_btn)
        sys_layout.addStretch()

        # --- TAB 2: GENERAL REF RANGES ---
        self.tab_gen_ref = QWidget()
        gen_ref_layout = QVBoxLayout(self.tab_gen_ref)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll_content = QWidget()
        scroll_layout = QVBoxLayout(scroll_content)
        
        self.boxes_gen = {}
        cfg_gen = currentCfg.get("ref_ranges_general", self.configMgr.defaultConfig["ref_ranges_general"])
        
        groups = {
            "WBC Parameters": ["WBC", "NEU%", "LYM%", "MON%", "EOS%", "BAS%"],
            "RBC Parameters": ["RBC", "HGB", "HCT", "MCV", "MCH", "MCHC", "RDW-CV", "RDW-SD"],
            "Platelet Parameters": ["PLT", "MPV", "PDW-CV", "PDW-SD", "PCT", "P-LCR", "P-LCC"]
        }
        
        for g_name, keys in groups.items():
            grp = QGroupBox(g_name)
            grp.setStyleSheet("margin-top: 10px; font-size: 10pt;")
            grp_lay = QFormLayout(grp)
            for key in keys:
                box = QLineEdit(cfg_gen.get(key, ""))
                self.boxes_gen[key] = box
                grp_lay.addRow(QLabel(f"{key}:"), box)
            scroll_layout.addWidget(grp)
            
        scroll.setWidget(scroll_content)
        gen_ref_layout.addWidget(scroll)

        # --- TAB 3: REF RANGES (10³/μL) ---
        self.tab_10_3 = QWidget()
        lay_10_3 = QFormLayout(self.tab_10_3)
        self.boxes_10_3 = {}
        cfg_10_3 = currentCfg.get("ref_ranges_10_3", self.configMgr.defaultConfig["ref_ranges_10_3"])
        for key in ["NEU#", "LYM#", "MON#", "EOS#", "BAS#"]:
            box = QLineEdit(cfg_10_3.get(key, ""))
            self.boxes_10_3[key] = box
            lay_10_3.addRow(QLabel(f"{key} Ref:"), box)
            
        # --- TAB 4: REF RANGES (cells/μL) ---
        self.tab_cells = QWidget()
        lay_cells = QFormLayout(self.tab_cells)
        self.boxes_cells = {}
        cfg_cells = currentCfg.get("ref_ranges_cells", self.configMgr.defaultConfig["ref_ranges_cells"])
        for key in ["NEU#", "LYM#", "MON#", "EOS#", "BAS#"]:
            box = QLineEdit(cfg_cells.get(key, ""))
            self.boxes_cells[key] = box
            lay_cells.addRow(QLabel(f"{key} Ref:"), box)

        # --- TAB 5: LIMS BRIDGE ---
        self.tab_lims = QWidget()
        lay_lims = QFormLayout(self.tab_lims)
        self.lims_enabled_chk = QCheckBox("Enable LIMS Bridge Sync")
        self.lims_enabled_chk.setChecked(bool(currentCfg.get("lims_enabled", True)))
        self.lims_auto_sync_chk = QCheckBox("Auto-Sync to LIMS on Save")
        self.lims_auto_sync_chk.setChecked(bool(currentCfg.get("lims_auto_sync_on_save", True)))
        self.lims_url_box = QLineEdit(currentCfg.get("lims_url", "http://127.0.0.1:5000"))
        self.lims_url_box.setPlaceholderText("http://127.0.0.1:5000 or https://laboralims.onrender.com")
        self.lims_api_key_box = QLineEdit(currentCfg.get("lims_api_key", ""))
        self.lims_api_key_box.setEchoMode(QLineEdit.EchoMode.PasswordEchoOnEdit)
        self.lims_test_btn = QPushButton("🔌 Test LIMS Connection")
        self.lims_test_btn.clicked.connect(self.test_lims_connection)

        lay_lims.addRow(self.lims_enabled_chk)
        lay_lims.addRow(self.lims_auto_sync_chk)
        lay_lims.addRow(QLabel("LIMS API URL:"), self.lims_url_box)
        lay_lims.addRow(QLabel("LIS API Key:"), self.lims_api_key_box)
        lay_lims.addRow(self.lims_test_btn)

        self.tabs.addTab(self.tab_system, "System")
        self.tabs.addTab(self.tab_gen_ref, "General Refs")
        self.tabs.addTab(self.tab_10_3, "Abs Refs (10³/μL)")
        self.tabs.addTab(self.tab_cells, "Abs Refs (cells/μL)")
        self.tabs.addTab(self.tab_lims, "LIMS Bridge")

        # --- FOOTER BUTTONS ---
        btn_layout = QHBoxLayout()
        self.confirm_btn = QPushButton("CONFIRM")
        self.confirm_btn.setObjectName("primary_btn")
        self.cance_btn = QPushButton("CANCEL")
        btn_layout.addWidget(self.confirm_btn)
        btn_layout.addWidget(self.cance_btn)
        layout.addLayout(btn_layout)

        footer = QLabel("Operon Solutions | Contact: 9878519609")
        footer.setStyleSheet("color: #7f8c8d; font-size: 8pt; margin-top: 5px;")
        layout.addWidget(footer, alignment=Qt.AlignmentFlag.AlignCenter)

        self.confirm_btn.clicked.connect(self.saveSettings)
        self.cance_btn.clicked.connect(self.reject)

    def browse_sign(self):
        path, _ = QFileDialog.getOpenFileName(self, "Select Signature Image", "", "Images (*.png *.jpg *.jpeg *.bmp)")
        if path: self.sign_path_box.setText(path)

    def manual_backup(self):
        try:
            dest = self.db.create_backup()
            if dest: QMessageBox.information(self, "Success", f"Database backed up successfully to:\n{dest}")
            else: QMessageBox.warning(self, "Warning", "Could not create backup. Database file might be missing.")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Backup Failed:\n{e}")

    def test_lims_connection(self):
        url = self.lims_url_box.text().strip()
        key = self.lims_api_key_box.text().strip()
        client = lims_sync.LimsClient(url, key, timeout=8.0)
        ok, res = client.ping()
        if ok:
            QMessageBox.information(self, "LIMS Connected", f"Connected successfully to LIMS Bridge:\n{url}")
        else:
            QMessageBox.warning(self, "LIMS Connection Failed", f"Could not connect to {url}:\n{res}")

    def saveSettings(self):
         IP = self.ip_addr_box.text().strip()
         PORT = self.port_no_box.text().strip()
         
         if not IP or not PORT:
             QMessageBox.warning(self, "ERROR", "IP and PORT cannot be empty")
             return
             
         newConfig = {
             "ip": IP, 
             "port": PORT, 
             "abs_unit": self.abs_unit_box.currentText(), 
             "sign_path": self.sign_path_box.text().strip(),
             "lims_enabled": self.lims_enabled_chk.isChecked(),
             "lims_url": self.lims_url_box.text().strip(),
             "lims_api_key": self.lims_api_key_box.text().strip(),
             "lims_auto_sync_on_save": self.lims_auto_sync_chk.isChecked(),
             "ref_ranges_general": {k: box.text().strip() for k, box in self.boxes_gen.items()},
             "ref_ranges_10_3": {k: box.text().strip() for k, box in self.boxes_10_3.items()},
             "ref_ranges_cells": {k: box.text().strip() for k, box in self.boxes_cells.items()}
         }
         
         self.configMgr.saveConfig(newConfig)
         QMessageBox.information(self, "Success", "Configuration Saved. \nServer will restart with new settings.")
         self.accept()

class LoginDialog(QDialog):
    def __init__(self):
        super().__init__()
        self.licMngr = licenseManager.LicenseManager()
        self.setWindowTitle("LOGIN WINDOW")
        self.resize(380, 260)
        self.setStyleSheet(GLOBAL_STYLE)
        icon_path = resource_path("assets/icons/logo.ico")
        self.setWindowIcon(QIcon(icon_path))

        layout = QVBoxLayout(self)
        header = QLabel("CBC ANALYZER SOFTWARE")
        header.setStyleSheet("font-size: 14pt; font-weight: bold; margin-bottom: 15px;")
        layout.addWidget(header, alignment=Qt.AlignmentFlag.AlignCenter)
        
        form_layout = QFormLayout()
        self.usernameBox = QLineEdit()
        self.usernameBox.setPlaceholderText("admin")
        self.passwordBox = QLineEdit()
        self.passwordBox.setEchoMode(QLineEdit.EchoMode.Password)
        
        form_layout.addRow(QLabel("USERNAME :"), self.usernameBox)
        form_layout.addRow(QLabel("PASSWORD :"), self.passwordBox)
        layout.addLayout(form_layout)
        
        btn_layout = QHBoxLayout()
        self.okBtn = QPushButton("OK")
        self.okBtn.setObjectName("primary_btn")
        self.cancelBtn = QPushButton("CANCEL")
        btn_layout.addWidget(self.okBtn)
        btn_layout.addWidget(self.cancelBtn)
        layout.addLayout(btn_layout)
        
        footer = QLabel("Operon Solutions | operonsolutions@gmail.com")
        footer.setStyleSheet("color: #7f8c8d; font-size: 8pt; margin-top: 10px;")
        layout.addWidget(footer, alignment=Qt.AlignmentFlag.AlignCenter)

        self.okBtn.clicked.connect(self.checkLogin)
        self.cancelBtn.clicked.connect(self.reject)

        expiryStr = self.licMngr.getExpiryDate()
        if expiryStr and "_" in str(expiryStr):
            try:
                start_d, end_d = str(expiryStr).split("_")
                status_text = f"License valid from {start_d} to {end_d}"
            except:
                status_text = f"License valid until: {expiryStr}"
        else:
            status_text = f"License valid until: {expiryStr}"

        self.statusLabel = QLabel(status_text)
        self.statusLabel.setStyleSheet("color: #7f8c8d; font-weight: bold;")
        self.statusLabel.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.statusLabel)

    def mouseDoubleClickEvent(self, event):
        self.usernameBox.setText("admin")
        self.passwordBox.setText("admin")

    def checkLogin(self):
        username = self.usernameBox.text()
        password = self.passwordBox.text()

        if username == "admin" and password.startswith("UPDATE_LICENSE_"):
            try:
                date_part = password.replace("UPDATE_LICENSE_", "")
                if "_" in date_part:
                    start_date, end_date = date_part.split("_")
                    datetime.strptime(start_date, "%Y-%m-%d") 
                    datetime.strptime(end_date, "%Y-%m-%d")   
                    self.licMngr.updateLicense(date_part)
                    QMessageBox.information(self, "Success", f"License updated.\nFrom: {start_date}\nTo: {end_date}\nPlease restart app.")
                else:
                    newDate = date_part
                    datetime.strptime(newDate, "%Y-%m-%d")
                    self.licMngr.updateLicense(newDate)
                    QMessageBox.information(self, "Success", f"License extended to {newDate}.\nPlease restart app.")
                sys.exit()
            except ValueError:
                QMessageBox.warning(self, "Error", "Invalid Date Format.\nUse: YYYY-MM-DD or YYYY-MM-DD_YYYY-MM-DD")
                return
            
        if username == "admin" and password == "admin":
            status = self.licMngr.validate()
            if status == "VALID": self.accept()
            elif status == "MISSING":
                QMessageBox.critical(self, "License Error", "License File is MISSING.\nPlease contact administrator.")
                sys.exit()
            elif status == "CLOCK_ERROR":
                QMessageBox.critical(self, "System Error", "System Date/Time is invalid (Backdated).")
                sys.exit()
            elif status == "EXPIRED":
                QMessageBox.critical(self, "License Expired", "Software License has EXPIRED.")
                sys.exit()
            else:
                QMessageBox.critical(self, "License Error", "License file is CORRUPT.")
                sys.exit()
        else:
            QMessageBox.warning(self, "Error", "Invalid Username or Password")

class UIMode(Enum):
    VIEW = auto()
    EDIT = auto()

class UIContainer: pass

class Toast(QFrame):
    """Custom Animated Toast Notification for Non-Blocking Alerts"""
    def __init__(self, parent, message, type="success", duration=3000):
        super().__init__(parent)
        self.parent_widget = parent
        self.duration = duration
        
        colors = {
            "success": ("#d4edda", "#155724", "#c3e6cb", "✅"),
            "error": ("#f8d7da", "#721c24", "#f5c6cb", "❌"),
            "warning": ("#fff3cd", "#856404", "#ffeeba", "⚠️"),
            "info": ("#d1ecf1", "#0c5460", "#bee5eb", "ℹ️")
        }
        bg, color, border, icon = colors.get(type, colors["info"])
        
        self.setObjectName("Toast")
        self.setStyleSheet(f"""
            QFrame#Toast {{ background-color: {bg}; border: 1px solid {border}; border-radius: 8px; }}
            QLabel {{ color: {color}; font-size: 10pt; font-weight: bold; background: transparent; border: none; }}
        """)
        
        layout = QHBoxLayout(self)
        layout.setContentsMargins(15, 10, 15, 10)
        
        icon_lbl = QLabel(icon)
        text_lbl = QLabel(message)
        text_lbl.setWordWrap(True)
        layout.addWidget(icon_lbl)
        layout.addWidget(text_lbl)
        
        self.opacity_effect = QGraphicsOpacityEffect(self)
        self.setGraphicsEffect(self.opacity_effect)
        self.opacity_effect.setOpacity(0.0)
        
        self.fade_in = QPropertyAnimation(self.opacity_effect, b"opacity")
        self.fade_in.setDuration(300)
        self.fade_in.setStartValue(0.0)
        self.fade_in.setEndValue(1.0)
        self.fade_in.setEasingCurve(QEasingCurve.Type.OutCubic)
        
        self.fade_out = QPropertyAnimation(self.opacity_effect, b"opacity")
        self.fade_out.setDuration(500)
        self.fade_out.setStartValue(1.0)
        self.fade_out.setEndValue(0.0)
        self.fade_out.setEasingCurve(QEasingCurve.Type.InCubic)
        self.fade_out.finished.connect(self.deleteLater)
        
        self.timer = QTimer(self)
        self.timer.setSingleShot(True)
        self.timer.setInterval(self.duration)
        self.timer.timeout.connect(self.fade_out.start)
        
    def show_toast(self):
        self.adjustSize()
        padding = 25
        x = self.parent_widget.width() - self.width() - padding
        y = self.parent_widget.height() - self.height() - padding
        self.move(x, y)
        self.show()
        self.fade_in.start()
        self.timer.start()

class serverStart(QThread):
    log_signal = Signal(str)
    data_signal = Signal(dict)
    status_signal = Signal(bool)

    def __init__(self, IP, PORT):
        super().__init__()
        self.running = True
        self.ip = IP
        self.port = int(PORT)

    def stop(self): self.running = False

    def generate_ack(self, msg_control_id="1"):
        now = datetime.now().strftime("%Y%m%d%H%M%S")
        ack_hl7 = (f"MSH|^~\\&|LIS|NOVA|||{now}||ACK|{now}|P|2.3.1\r" f"MSA|AA|{msg_control_id}\r")
        return b'\x0b' + ack_hl7.encode('utf-8') + b'\x1c\r'

    def run(self):
        server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.settimeout(1.0)

        try:
            server.bind((self.ip, self.port))
            server.listen(5)
            print(f"Server listening on {self.ip}:{self.port}")
        except OSError as e:
            print(f"Could not start server: {e}")
            self.status_signal.emit(False)
            return

        while self.running:
            try:
                client, addr = server.accept()
                self.status_signal.emit(True)
                client.settimeout(2.0)
                buffer = b""

                while self.running:
                    try:
                        data = client.recv(4096)
                        if not data: break
                        buffer += data

                        while b'\x0b' in buffer and b'\x1c' in buffer:
                            start_idx = buffer.find(b'\x0b')
                            end_idx = buffer.find(b'\x1c', start_idx)
                            if end_idx == -1: break

                            raw_bytes = buffer[start_idx + 1 : end_idx]
                            advance_idx = end_idx + 1
                            while advance_idx < len(buffer) and buffer[advance_idx] in (13, 10): advance_idx += 1
                            buffer = buffer[advance_idx:]

                            raw = raw_bytes.decode(errors="ignore").strip()
                            if not raw: continue
                            self.log_signal.emit(raw)

                            msg_id = "1"
                            for line in raw.splitlines():
                                if line.startswith("MSH"):
                                    fields = line.split("|")
                                    if len(fields) > 9 and fields[9]: msg_id = fields[9]
                                    break

                            try:
                                ack_packet = self.generate_ack(msg_id)
                                client.sendall(ack_packet)
                            except Exception as e: print(f"Failed to send ACK: {e}")

                            parsed = parserModule.parse_hl7_data(raw)
                            parsed["_RAW_HL7"] = raw
                            self.data_signal.emit(parsed)

                    except socket.timeout: continue
                client.close()
                self.status_signal.emit(False)
            except socket.timeout: continue
        server.close()
        self.status_signal.emit(False)

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setup_beautiful_ui()
        self.uiMode = UIMode.VIEW
        
        self.configMgr = ConfigManager()
        self.db = database.DatabaseManager()
        self.excel_gen = excel_manager.ExcelReport()
        
        self.ui.regDateBox.setDisplayFormat("dd-MM-yyyy hh:mm AP")
        self.ui.smplTestD_Box.setDisplayFormat("dd-MM-yyyy hh:mm AP")
        self.ui.reptPrintD_box.setDisplayFormat("dd-MM-yyyy hh:mm AP")
        
        self.current_record_id = None 
        self.current_data = {}
        self.last_loaded_record_id = None
        self._current_toast = None 

        self.ui.regDateBox.setDate(QDate.currentDate())
        self.ui.reptPrintD_box.setDateTime(QDateTime.currentDateTime())
        self.ui.smplTestD_Box.setDateTime(QDateTime.currentDateTime())
    
        self.ui.ref_by_box.setEditable(True)
        self.ui.ref_by_box.setInsertPolicy(QComboBox.InsertPolicy.NoInsert)
        self.refreshDoctorList()
        self.ui.ref_by_box.setCurrentText("SELF")

        self.ui_mappings = [
            (self.ui.RBC_val, self.ui.RBC_unit, 'RBC', 'RBC'),
            (self.ui.HGB_val, self.ui.HGB_unit, 'RBC', 'HGB'),
            (self.ui.HCT_val, self.ui.HCT_unit, 'RBC', 'HCT'),
            (self.ui.MCV_val, self.ui.MCV_unit, 'RBC', 'MCV'),
            (self.ui.MCH_val, self.ui.MCH_unit, 'RBC', 'MCH'),
            (self.ui.MCHC_val, self.ui.MCHC_unit, 'RBC', 'MCHC'),
            (self.ui.RDW_CV_val, self.ui.RDW_CV_unit, 'RBC', 'RDW-CV'),
            (self.ui.RDW_SD_val, self.ui.RDW_SD_unit, 'RBC', 'RDW-SD'),

            (self.ui.WBC_val, self.ui.WBC_unit, 'WBC', 'WBC'),
            (self.ui.NEU_per_val, self.ui.NEU_per_unit, 'WBC', 'NEU%'),
            (self.ui.LYM_per_val, self.ui.LYM_per_unit, 'WBC', 'LYM%'),
            (self.ui.MON_per_val, self.ui.MON_per_unit, 'WBC', 'MON%'),
            (self.ui.EOS_per_val, self.ui.EOS_per_unit, 'WBC', 'EOS%'),
            (self.ui.BAS_per_val, self.ui.BAS_per_unit, 'WBC', 'BAS%'),

            (self.ui.NEU_hash_val, self.ui.NEU_hash_unit, 'WBC_ABSOLUTE', 'NEU#'),
            (self.ui.LYM_hash_val, self.ui.LYM_hash_unit, 'WBC_ABSOLUTE', 'LYM#'),
            (self.ui.MON_hash_val, self.ui.MON_hash_unit, 'WBC_ABSOLUTE', 'MON#'),
            (self.ui.EOS_hash_val, self.ui.EOS_hash_unit, 'WBC_ABSOLUTE', 'EOS#'),
            (self.ui.BAS_hash_val, self.ui.BAS_hash_unit, 'WBC_ABSOLUTE', 'BAS#'),

            (self.ui.PLT_val, self.ui.PLT_unit, 'PLATELET', 'PLT'),
            (self.ui.MPV_val, self.ui.MPV_unit, 'PLATELET', 'MPV'),
            (self.ui.PDW_CV_val, self.ui.PDW_CV_unit, 'PLATELET', 'PDW-CV'),
            (self.ui.PDW_SD_val, self.ui.PDW_SD_unit, 'PLATELET', 'PDW-SD'),
            (self.ui.PCT_val, self.ui.PCT_unit, 'PLATELET', 'PCT'),
            (self.ui.P_LCR_val, self.ui.P_LCR_unit, 'PLATELET', 'P-LCR'),
            (self.ui.P_LCC_val, self.ui.P_LCC_unit, 'PLATELET', 'P-LCC'),
        ]

        last_id = self.db.get_last_record()
        if last_id: self.load_record(last_id)
        else: self.newReport()

        self.startServerThread()
        self.startLimsSyncThread()
        self.applyUiState()
        
        self.ui.edit_btn.clicked.connect(self.edit_mode)
        self.ui.save_btn.clicked.connect(self.save_and_disable_editing)
        self.ui.Machine_conn_check.setEnabled(False)
        self.ui.prev_btn.clicked.connect(self.on_prev_clicked)
        self.ui.next_btn.clicked.connect(self.on_next_clicked)
        self.ui.excel_btn.clicked.connect(self.generate_excel)
        self.ui.pdf_btn.clicked.connect(self.generate_pdf_report)
        self.ui.print_btn.clicked.connect(self.printReports)
        self.ui.config_btn.clicked.connect(self.openConfigDialog)
        self.ui.new_btn.clicked.connect(self.newReport)
        self.ui.cancel_btn.clicked.connect(self.cancel_editing)
        self.ui.delete_btn.clicked.connect(self.delete_record)
        self.ui.lims_lookup_btn.clicked.connect(self.lookup_lims_patient)
        self.ui.lims_sync_btn.clicked.connect(self.manual_lims_sync)

    def setup_beautiful_ui(self):
        self.setWindowTitle("CBC Analyzer Software - Operon Solutions")
        self.resize(1100, 700)
        self.setStyleSheet(GLOBAL_STYLE)
        
        icon_path = resource_path("assets/icons/logo.ico")
        self.setWindowIcon(QIcon(icon_path))
        
        def apply_shadow(widget):
            shadow = QGraphicsDropShadowEffect()
            shadow.setBlurRadius(25)
            shadow.setOffset(0, 8)
            shadow.setColor(QColor(0, 0, 0, 25))
            widget.setGraphicsEffect(shadow)
        
        self.ui = UIContainer()
        
        fields_to_create = [
            'RBC_val', 'RBC_unit', 'HGB_val', 'HGB_unit', 'HCT_val', 'HCT_unit', 'MCV_val', 'MCV_unit',
            'MCH_val', 'MCH_unit', 'MCHC_val', 'MCHC_unit', 'RDW_CV_val', 'RDW_CV_unit', 'RDW_SD_val', 'RDW_SD_unit',
            'WBC_val', 'WBC_unit', 'NEU_per_val', 'NEU_per_unit', 'LYM_per_val', 'LYM_per_unit',
            'MON_per_val', 'MON_per_unit', 'EOS_per_val', 'EOS_per_unit', 'BAS_per_val', 'BAS_per_unit',
            'NEU_hash_val', 'NEU_hash_unit', 'LYM_hash_val', 'LYM_hash_unit', 'MON_hash_val', 'MON_hash_unit',
            'EOS_hash_val', 'EOS_hash_unit', 'BAS_hash_val', 'BAS_hash_unit',
            'PLT_val', 'PLT_unit', 'MPV_val', 'MPV_unit', 'PDW_SD_val', 'PDW_SD_unit',
            'PDW_CV_val', 'PDW_CV_unit', 'PCT_val', 'PCT_unit', 'P_LCR_val', 'P_LCR_unit', 'P_LCC_val', 'P_LCC_unit'
        ]
        for f in fields_to_create:
            le = QLineEdit()
            le.setAlignment(Qt.AlignmentFlag.AlignCenter)
            if f.endswith('_unit'): le.setStyleSheet("background-color: #ecf0f1; color: #7f8c8d; border: 1px solid #bdc3c7;")
            setattr(self.ui, f, le)
            
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(15, 15, 15, 15)
        
        toolbar_layout = QHBoxLayout()
        self.ui.config_btn = QPushButton("⚙ CONFIG")
        self.ui.new_btn = QPushButton("➕ NEW")
        self.ui.save_btn = QPushButton("💾 SAVE")
        self.ui.save_btn.setObjectName("primary_btn")
        self.ui.cancel_btn = QPushButton("❌ CANCEL")
        
        self.ui.delete_btn = QPushButton("🗑 DELETE")
        self.ui.delete_btn.setObjectName("danger_btn") 

        self.ui.prev_btn = QPushButton("◀ PREV")
        self.ui.next_btn = QPushButton("NEXT ▶")
        self.ui.edit_btn = QPushButton("✏ EDIT")
        self.ui.pdf_btn = QPushButton("📄 PDF")
        self.ui.pdf_btn.setObjectName("primary_btn")
        self.ui.excel_btn = QPushButton("📊 EXCEL")
        self.ui.excel_btn.setObjectName("primary_btn")
        self.ui.print_btn = QPushButton("🖨 PRINT")
        self.ui.print_btn.setObjectName("primary_btn")
        
        checkbox_layout = QVBoxLayout()
        self.ui.chk_include_graphs = QCheckBox("Include Graphs")
        self.ui.chk_include_graphs.setChecked(True)
        self.ui.chk_include_sign = QCheckBox("Include Signature")
        self.ui.chk_include_sign.setChecked(True)
        checkbox_layout.addWidget(self.ui.chk_include_graphs)
        checkbox_layout.addWidget(self.ui.chk_include_sign)

        for btn in [self.ui.config_btn, self.ui.new_btn, self.ui.save_btn, self.ui.cancel_btn, 
                    self.ui.delete_btn, self.ui.prev_btn, self.ui.next_btn, self.ui.edit_btn, 
                    self.ui.pdf_btn, self.ui.excel_btn, self.ui.print_btn]:
            toolbar_layout.addWidget(btn)
        
        toolbar_layout.addLayout(checkbox_layout)
        main_layout.addLayout(toolbar_layout)
        
        splitter = QSplitter(Qt.Horizontal)
        main_layout.addWidget(splitter)
        
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(0, 0, 10, 0)
        
        patient_group = QGroupBox("Patient Information")
        apply_shadow(patient_group) 
        patient_layout = QGridLayout(patient_group)
        patient_layout.setHorizontalSpacing(15)
        patient_layout.setVerticalSpacing(12)
        patient_layout.setContentsMargins(15, 25, 15, 15)

        patient_layout.setColumnStretch(3, 1)
        patient_layout.setColumnStretch(5, 1)
        patient_layout.setColumnStretch(7, 1)
        
        self.ui.Name_box = QLineEdit()
        self.ui.Name_box.setFixedWidth(200) 
        
        self.ui.Age_box = QLineEdit()
        self.ui.Age_box.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        
        self.ui.gender_combo_box = QComboBox()
        self.ui.gender_combo_box.addItems(["", "Male", "Female", "Others"])
        self.ui.gender_combo_box.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        
        self.ui.PID_box = QLineEdit()
        self.ui.PID_box.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        
        self.ui.ref_by_box = QComboBox()
        self.ui.ref_by_box.setFixedWidth(200) 
        
        self.ui.regDateBox = QDateTimeEdit()
        self.ui.smplTestD_Box = QDateTimeEdit()
        self.ui.reptPrintD_box = QDateTimeEdit()
        
        for date_box in [self.ui.regDateBox, self.ui.smplTestD_Box, self.ui.reptPrintD_box]:
            date_box.setCalendarPopup(True)
            date_box.setFixedWidth(145) 
            
        self.ui.sampleTypeBox = QLineEdit()
        self.ui.sampleTypeBox.setFixedWidth(200) 
        
        self.ui.Report_no_box = QLineEdit()
        self.ui.Report_no_box.setReadOnly(True)
        self.ui.Report_no_box.setStyleSheet("background-color: #ecf0f1; font-weight: bold; color: #c0392b;")
        self.ui.Report_no_box.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        
        lbl_align = Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter
        
        patient_layout.addWidget(QLabel("Name:"), 0, 0, alignment=lbl_align)
        patient_layout.addWidget(self.ui.Name_box, 0, 1)
        patient_layout.addWidget(QLabel("Age:"), 0, 2, alignment=lbl_align)
        patient_layout.addWidget(self.ui.Age_box, 0, 3)
        patient_layout.addWidget(QLabel("Gender:"), 0, 4, alignment=lbl_align)
        patient_layout.addWidget(self.ui.gender_combo_box, 0, 5)
        patient_layout.addWidget(QLabel("PID:"), 0, 6, alignment=lbl_align)
        patient_layout.addWidget(self.ui.PID_box, 0, 7)
        
        patient_layout.addWidget(QLabel("Ref By:"), 1, 0, alignment=lbl_align)
        patient_layout.addWidget(self.ui.ref_by_box, 1, 1)
        patient_layout.addWidget(QLabel("Reg Date:"), 1, 2, alignment=lbl_align)
        patient_layout.addWidget(self.ui.regDateBox, 1, 3)
        patient_layout.addWidget(QLabel("Sample D/T:"), 1, 4, alignment=lbl_align)
        patient_layout.addWidget(self.ui.smplTestD_Box, 1, 5)
        patient_layout.addWidget(QLabel("Print D/T:"), 1, 6, alignment=lbl_align)
        patient_layout.addWidget(self.ui.reptPrintD_box, 1, 7)
        
        patient_layout.addWidget(QLabel("Sample Type:"), 2, 0, alignment=lbl_align)
        patient_layout.addWidget(self.ui.sampleTypeBox, 2, 1)
        patient_layout.addWidget(QLabel("Report No:"), 2, 6, alignment=lbl_align)
        patient_layout.addWidget(self.ui.Report_no_box, 2, 7)

        # --- Row 3: LIMS Bridge Patient ID Link & Sync Status ---
        self.ui.lims_pid_box = QLineEdit()
        self.ui.lims_pid_box.setPlaceholderText("e.g. P1 or R1")
        self.ui.lims_pid_box.setFixedWidth(120)

        self.ui.lims_lookup_btn = QPushButton("🔍 Lookup")
        self.ui.lims_lookup_btn.setFixedWidth(80)

        lims_id_lay = QHBoxLayout()
        lims_id_lay.setContentsMargins(0, 0, 0, 0)
        lims_id_lay.setSpacing(4)
        lims_id_lay.addWidget(self.ui.lims_pid_box)
        lims_id_lay.addWidget(self.ui.lims_lookup_btn)

        self.ui.lims_match_lbl = QLabel("Not linked to LIMS")
        self.ui.lims_match_lbl.setStyleSheet("color: #7f8c8d; font-size: 9pt; font-weight: normal;")

        self.ui.lims_sync_btn = QPushButton("☁ Sync LIMS")
        self.ui.lims_sync_btn.setObjectName("primary_btn")

        self.ui.lims_status_lbl = QLabel("Pending ID")
        self.ui.lims_status_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.ui.lims_status_lbl.setStyleSheet("padding: 4px 8px; border-radius: 4px; background-color: #ecf0f1; color: #7f8c8d; font-size: 8.5pt;")

        patient_layout.addWidget(QLabel("LIMS Patient ID:"), 3, 0, alignment=lbl_align)
        patient_layout.addLayout(lims_id_lay, 3, 1)
        patient_layout.addWidget(self.ui.lims_match_lbl, 3, 2, 1, 4)
        patient_layout.addWidget(self.ui.lims_sync_btn, 3, 6)
        patient_layout.addWidget(self.ui.lims_status_lbl, 3, 7)
        
        left_layout.addWidget(patient_group)
        
        results_layout = QHBoxLayout()
        results_layout.setSpacing(15)
        
        def make_section(title, fields):
            grp = QGroupBox(title)
            apply_shadow(grp)
            lay = QGridLayout(grp)
            lay.setSpacing(5)
            lay.setContentsMargins(10, 18, 10, 10)
            
            lbl_test = QLabel("Test")
            lbl_res = QLabel("Result")
            lbl_unit = QLabel("Unit")
            for l in (lbl_test, lbl_res, lbl_unit):
                l.setStyleSheet("font-weight: bold; color: #555555;")
                l.setAlignment(Qt.AlignmentFlag.AlignCenter)
            
            lay.addWidget(lbl_test, 0, 0, alignment=Qt.AlignmentFlag.AlignLeft)
            lay.addWidget(lbl_res, 0, 1)
            lay.addWidget(lbl_unit, 0, 2)
            
            for i, (name, val_w, unit_w) in enumerate(fields, start=1):
                lay.addWidget(QLabel(name), i, 0)
                val_w.setFixedWidth(55)
                unit_w.setFixedWidth(75)
                lay.addWidget(val_w, i, 1)
                lay.addWidget(unit_w, i, 2)
                
            lay.setRowStretch(len(fields)+1, 1)
            return grp

        rbc_fields = [
            ("RBC", self.ui.RBC_val, self.ui.RBC_unit), ("HGB", self.ui.HGB_val, self.ui.HGB_unit),
            ("HCT", self.ui.HCT_val, self.ui.HCT_unit), ("MCV", self.ui.MCV_val, self.ui.MCV_unit),
            ("MCH", self.ui.MCH_val, self.ui.MCH_unit), ("MCHC", self.ui.MCHC_val, self.ui.MCHC_unit),
            ("RDW-CV", self.ui.RDW_CV_val, self.ui.RDW_CV_unit), ("RDW-SD", self.ui.RDW_SD_val, self.ui.RDW_SD_unit)
        ]
        
        wbc_per_fields = [
            ("WBC", self.ui.WBC_val, self.ui.WBC_unit), ("NEU%", self.ui.NEU_per_val, self.ui.NEU_per_unit),
            ("LYM%", self.ui.LYM_per_val, self.ui.LYM_per_unit), ("MON%", self.ui.MON_per_val, self.ui.MON_per_unit),
            ("EOS%", self.ui.EOS_per_val, self.ui.EOS_per_unit), ("BAS%", self.ui.BAS_per_val, self.ui.BAS_per_unit)
        ]
        
        wbc_abs_fields = [
            ("NEU#", self.ui.NEU_hash_val, self.ui.NEU_hash_unit), ("LYM#", self.ui.LYM_hash_val, self.ui.LYM_hash_unit),
            ("MON#", self.ui.MON_hash_val, self.ui.MON_hash_unit), ("EOS#", self.ui.EOS_hash_val, self.ui.EOS_hash_unit),
            ("BAS#", self.ui.BAS_hash_val, self.ui.BAS_hash_unit)
        ]
        
        plt_fields = [
            ("PLT", self.ui.PLT_val, self.ui.PLT_unit), ("MPV", self.ui.MPV_val, self.ui.MPV_unit),
            ("PDW-SD", self.ui.PDW_SD_val, self.ui.PDW_SD_unit), ("PDW-CV", self.ui.PDW_CV_val, self.ui.PDW_CV_unit),
            ("PCT", self.ui.PCT_val, self.ui.PCT_unit), ("P-LCR", self.ui.P_LCR_val, self.ui.P_LCR_unit),
            ("P-LCC", self.ui.P_LCC_val, self.ui.P_LCC_unit)
        ]

        results_layout.addWidget(make_section("Red Blood Cells", rbc_fields))
        results_layout.addWidget(make_section("White Blood Cells (%)", wbc_per_fields))
        results_layout.addWidget(make_section("WBC Absolute (#)", wbc_abs_fields))
        results_layout.addWidget(make_section("Platelets", plt_fields))
        
        left_layout.addLayout(results_layout)
        
        status_layout = QHBoxLayout()
        self.ui.Machine_conn_check = QCheckBox("Machine Connected via Network")
        self.ui.Machine_conn_check.setStyleSheet("font-weight: bold; color: #555;")
        self.ui.progressBar = QProgressBar()
        self.ui.progressBar.setFixedWidth(150)
        status_layout.addWidget(self.ui.Machine_conn_check)
        status_layout.addStretch()
        status_layout.addWidget(self.ui.progressBar)
        left_layout.addLayout(status_layout)
        
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(10, 0, 0, 0)
        right_layout.setSpacing(10)
        
        self.ui.raw_data_box = QPlainTextEdit()
        self.ui.raw_data_box.hide() 
        
        img_style = "background-color: #ffffff; border-radius: 8px; color: #7f8c8d; border: 1px solid #dcdde1;"
        self.ui.img_wbc = QLabel("WBC Histogram")
        self.ui.img_rbc = QLabel("RBC Histogram")
        self.ui.img_plt = QLabel("PLT Histogram")
        
        for img_lbl in [self.ui.img_wbc, self.ui.img_rbc, self.ui.img_plt]:
            img_lbl.setStyleSheet(img_style)
            img_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            img_lbl.setMinimumSize(200, 150)
            apply_shadow(img_lbl)
            right_layout.addWidget(img_lbl)
            
        right_layout.addStretch()
        splitter.addWidget(left_panel)
        splitter.addWidget(right_panel)
        splitter.setSizes([850, 250])

    def show_toast(self, message, toast_type="success"):
        if self._current_toast:
            try: self._current_toast.deleteLater()
            except RuntimeError: pass
        self._current_toast = Toast(self, message, type=toast_type)
        self._current_toast.show_toast()

    def apply_unit_conversion(self, data):
        """
        Forces the CORRECT unit and reference range onto the data dictionary,
        loading ALL reference ranges directly from the Configuration Manager.
        """
        if not data: return data
        cfg = self.configMgr.loadConfig()
        target_unit = cfg.get("abs_unit", "10³/μL")
        
        # Load custom reference ranges defined via the Config Menu UI
        ref_ranges_gen = cfg.get("ref_ranges_general", self.configMgr.defaultConfig["ref_ranges_general"])
        ref_ranges_10_3 = cfg.get("ref_ranges_10_3", self.configMgr.defaultConfig["ref_ranges_10_3"])
        ref_ranges_cells = cfg.get("ref_ranges_cells", self.configMgr.defaultConfig["ref_ranges_cells"])
        
        # Loop through ALL sections dynamically to inject reference ranges
        for section, tests in data.items():
            if not isinstance(tests, dict) or section == "IMAGES": continue
            for test, item in tests.items():
                if not isinstance(item, dict): continue
                
                # 1. Assign custom reference ranges based on section
                if section == "WBC_ABSOLUTE":
                    item["ref_range"] = ref_ranges_cells.get(test, "") if target_unit == "cells/μL" else ref_ranges_10_3.get(test, "")
                else:
                    item["ref_range"] = ref_ranges_gen.get(test, "")

                # 2. Math conversion specifically for the WBC_ABSOLUTE section units
                if section == "WBC_ABSOLUTE":
                    val_str = str(item.get("value", "")).strip()
                    current_unit = str(item.get("unit", "")).strip()
                    is_current_cells = (current_unit == "cells/μL")
                    
                    if val_str:
                        try:
                            val = float(val_str)
                            if target_unit == "cells/μL" and not is_current_cells:
                                item["value"] = str(int(val * 1000))
                            elif target_unit == "10³/μL" and is_current_cells:
                                item["value"] = str(round(val / 1000, 3))
                        except ValueError:
                            pass
                    
                    item["unit"] = "cells/μL" if target_unit == "cells/μL" else "10³/μL"
                    
        return data

    @Slot(bool)
    def updateMachineStatus(self, connected):
        if connected:
            self.ui.Machine_conn_check.setChecked(True)
            self.ui.progressBar.setValue(0)
        else:
            self.ui.Machine_conn_check.setChecked(False)
            self.ui.progressBar.setValue(0)

    def startServerThread(self):
        print("START SERVER THREAD")
        CFG = self.configMgr.loadConfig()
        self.worker = serverStart(CFG["ip"], CFG["port"])
        self.worker.data_signal.connect(self.handle_new_data)
        self.worker.log_signal.connect(self.appendRawHL7)
        self.worker.status_signal.connect(self.updateMachineStatus)
        self.worker.start()

    def appendRawHL7(self, raw):
        self.ui.raw_data_box.appendPlainText(raw.replace("\x0b", "").replace("\x1c", ""))
        self.ui.raw_data_box.appendPlainText(raw)
        cursor = self.ui.raw_data_box.textCursor()
        cursor.movePosition(cursor.MoveOperation.End)
        self.ui.raw_data_box.setTextCursor(cursor)

    def openConfigDialog(self):
        Dlg = ConfigDialog(self.configMgr, self.db, self)
        if Dlg.exec() == QDialog.DialogCode.Accepted:
            print("Restarting server with new settings")
            if hasattr(self, 'worker') and self.worker.isRunning():
                self.worker.stop()
                self.worker.wait()
            self.startServerThread()
            if hasattr(self, "lims_worker"):
                self.lims_worker.trigger_sync()
            # Immediately re-apply UI states to reflect modified config (like new Reference Ranges)
            if self.current_data:
                self.current_data = self.apply_unit_conversion(self.current_data)
                self.populate_ui(self.current_data)

    def startLimsSyncThread(self):
        self.lims_worker = lims_sync.LimsSyncWorker(self.configMgr, db_path="cbc_records.db")
        self.lims_worker.sync_result_signal.connect(self.on_lims_sync_result)
        self.lims_worker.start()

    def _refresh_lims_status_badge(self):
        if not hasattr(self.ui, "lims_status_lbl"):
            return
        if not self.current_record_id:
            self.ui.lims_status_lbl.setText("Unsaved")
            self.ui.lims_status_lbl.setStyleSheet("padding: 4px 8px; border-radius: 4px; background-color: #ecf0f1; color: #7f8c8d; font-size: 8.5pt;")
            return
        rec = self.db.get_record_full(self.current_record_id)
        if not rec:
            return
        status = rec.get("sync_status", "PENDING_ID")
        order_no = rec.get("lims_order_no", "")
        err = rec.get("sync_error", "")
        if status == "SYNCED":
            lbl = f"Synced ({order_no})" if order_no else "Synced"
            self.ui.lims_status_lbl.setText(lbl)
            self.ui.lims_status_lbl.setToolTip(f"Synced at {rec.get('synced_at', '')}")
            self.ui.lims_status_lbl.setStyleSheet("padding: 4px 8px; border-radius: 4px; background-color: #d4efdf; color: #1e8449; font-size: 8.5pt;")
            self.ui.lims_match_lbl.setText(f"✓ Synced to {rec.get('lims_patient_id', '')} ({order_no})" if order_no else f"✓ Synced to {rec.get('lims_patient_id', '')}")
            self.ui.lims_match_lbl.setStyleSheet("color: #1e8449; font-size: 9pt; font-weight: bold;")
        elif status == "READY_TO_SYNC":
            self.ui.lims_status_lbl.setText("Queued...")
            self.ui.lims_status_lbl.setToolTip("Waiting to push to LIMS")
            self.ui.lims_status_lbl.setStyleSheet("padding: 4px 8px; border-radius: 4px; background-color: #d6eaf8; color: #21618c; font-size: 8.5pt;")
            self.ui.lims_match_lbl.setText(f"Queued for {rec.get('lims_patient_id', '')}...")
            self.ui.lims_match_lbl.setStyleSheet("color: #21618c; font-size: 9pt; font-weight: normal;")
        elif status == "FAILED":
            self.ui.lims_status_lbl.setText("Retry / Error")
            self.ui.lims_status_lbl.setToolTip(err or "Sync failed")
            self.ui.lims_status_lbl.setStyleSheet("padding: 4px 8px; border-radius: 4px; background-color: #fadbd8; color: #922b21; font-size: 8.5pt;")
            self.ui.lims_match_lbl.setText(f"⚠ {err[:55]}" if err else "Sync error")
            self.ui.lims_match_lbl.setStyleSheet("color: #c0392b; font-size: 9pt; font-weight: normal;")
        else:
            self.ui.lims_status_lbl.setText("Pending ID")
            self.ui.lims_status_lbl.setToolTip("Enter LIMS Patient ID and Save/Sync")
            self.ui.lims_status_lbl.setStyleSheet("padding: 4px 8px; border-radius: 4px; background-color: #fcf3cf; color: #9a7d0a; font-size: 8.5pt;")
            self.ui.lims_match_lbl.setText("Not linked to LIMS")
            self.ui.lims_match_lbl.setStyleSheet("color: #7f8c8d; font-size: 9pt; font-weight: normal;")

    @Slot(int, bool, str, str)
    def on_lims_sync_result(self, record_id, success, message, order_no):
        if record_id == self.current_record_id:
            self._refresh_lims_status_badge()
            if success:
                self.show_toast(message or f"Synced to LIMS ({order_no})", "success")
            else:
                self.show_toast(f"LIMS Sync Error: {message}", "warning")

    def lookup_lims_patient(self):
        query = self.ui.lims_pid_box.text().strip()
        if not query:
            self.show_toast("Enter a LIMS Patient ID (e.g. P1) or Order No (e.g. R1).", "warning")
            return
        cfg = self.configMgr.loadConfig()
        client = lims_sync.LimsClient(cfg.get("lims_url", ""), cfg.get("lims_api_key", ""), timeout=8.0)
        ok, res = client.lookup_patient(query)
        if not ok:
            self.ui.lims_match_lbl.setText(f"Lookup error: {res}")
            self.ui.lims_match_lbl.setStyleSheet("color: #c0392b; font-size: 9pt; font-weight: bold;")
            self.show_toast(f"LIMS Lookup failed: {res}", "error")
            return
        patient = res.get("patient", {})
        order = res.get("order")
        has_cbc = res.get("has_cbc_item", False)
        pid_code = patient.get("patientId", query)
        pname = patient.get("patient_name", "")
        order_no = order.get("order_no", "No Order") if order else "No Order"
        self.ui.lims_pid_box.setText(pid_code)
        if has_cbc:
            self.ui.lims_match_lbl.setText(f"✓ {pid_code} · {pname} | Order {order_no} (CBC ready)")
            self.ui.lims_match_lbl.setStyleSheet("color: #1e8449; font-size: 9pt; font-weight: bold;")
        else:
            self.ui.lims_match_lbl.setText(f"⚠ {pid_code} · {pname} | {order_no} (No CBC test)")
            self.ui.lims_match_lbl.setStyleSheet("color: #b7950b; font-size: 9pt; font-weight: bold;")

        # Autofill demographics only if blank / Unknown
        if not self.ui.Name_box.text().strip() or self.ui.Name_box.text().strip().lower() == "unknown":
            self.ui.Name_box.setText(pname)
        if not self.ui.Age_box.text().strip() and patient.get("patient_age") is not None:
            self.ui.Age_box.setText(f"{patient.get('patient_age')} {patient.get('patient_age_type', 'Years')}".strip())
        if not self.ui.gender_combo_box.currentText().strip() and patient.get("patient_gender"):
            self.ui.gender_combo_box.setCurrentText(patient.get("patient_gender"))

    def manual_lims_sync(self):
        if self.current_record_id is None:
            self.show_toast("Please save the report first before syncing to LIMS.", "warning")
            return
        lims_pid = self.ui.lims_pid_box.text().strip()
        if not lims_pid:
            self.show_toast("Click EDIT and enter a LIMS Patient ID first.", "warning")
            return
        cfg = self.configMgr.loadConfig()
        if not cfg.get("lims_enabled", True):
            self.show_toast("LIMS Bridge is disabled in Config.", "warning")
            return
        self.current_data["LIMS_PATIENT_ID"] = lims_pid
        self.db.update_record(self.current_record_id, self.current_data)
        self.db.queue_for_lims_sync(self.current_record_id, lims_pid)
        self._refresh_lims_status_badge()
        if hasattr(self, "lims_worker"):
            self.lims_worker.trigger_sync()
        self.show_toast(f"Queued record #{self.current_record_id} for LIMS sync...", "info")

    def closeEvent(self, event):
        if hasattr(self, 'worker') and self.worker.isRunning():
            self.worker.stop()
            self.worker.wait()
        if hasattr(self, 'lims_worker') and self.lims_worker.isRunning():
            self.lims_worker.stop()
            self.lims_worker.wait()
        event.accept()

    def refreshDoctorList(self):
        if not hasattr(self.ui, 'ref_by_box'): return
        currentText = self.ui.ref_by_box.currentText()
        doctors = self.db.get_all_doctors()
        self.ui.ref_by_box.clear()
        self.ui.ref_by_box.addItems(doctors)
        if currentText: self.ui.ref_by_box.setCurrentText(currentText)
        else: self.ui.ref_by_box.setCurrentText("SELF")

    def applyUiState(self):
        header_widgets = [self.ui.gender_combo_box, self.ui.PID_box, self.ui.Name_box, 
                          self.ui.Age_box, self.ui.Report_no_box, self.ui.regDateBox,
                          self.ui.lims_pid_box]
        header_widgets.extend([self.ui.ref_by_box, self.ui.regDateBox, self.ui.smplTestD_Box, self.ui.reptPrintD_box, self.ui.sampleTypeBox])

        all_widgets = header_widgets.copy()
        for val_w, unit_w, _, _ in self.ui_mappings:
            if val_w: all_widgets.append(val_w)
            if unit_w: all_widgets.append(unit_w)

        if self.uiMode == UIMode.VIEW:
            for w in all_widgets: w.setEnabled(False)
            self.ui.save_btn.setEnabled(False)
            self.ui.cancel_btn.setEnabled(False)
            self.ui.edit_btn.setEnabled(True)
            self.ui.config_btn.setEnabled(True)
            self.ui.delete_btn.setEnabled(True)
            self.ui.lims_lookup_btn.setEnabled(False)
            self.ui.lims_sync_btn.setEnabled(self.current_record_id is not None)

        if self.uiMode == UIMode.EDIT:
            for w in all_widgets: w.setEnabled(True)
            self.ui.save_btn.setEnabled(True)
            self.ui.cancel_btn.setEnabled(True)
            self.ui.edit_btn.setEnabled(False)
            self.ui.delete_btn.setEnabled(False)
            self.ui.Name_box.setReadOnly(False)
            self.ui.config_btn.setEnabled(True)
            self.ui.lims_lookup_btn.setEnabled(True)
            self.ui.lims_sync_btn.setEnabled(False)

    @Slot(dict)
    def handle_new_data(self, data):
        raw_hl7 = data.pop("_RAW_HL7", "")
        data = self.apply_unit_conversion(data)
        self.ui.progressBar.setValue(20)
        new_id, timestamp = self.db.add_record(data, raw_data=raw_hl7)
        self.current_record_id = new_id
        self.last_loaded_record_id = new_id
        self.current_data = data
        self.ui.progressBar.setValue(60)
        self.populate_ui(data, timestamp)
        self.ui.progressBar.setValue(100)
        self.show_toast(f"New Record loaded: {new_id} (Enter LIMS Patient ID to sync)", "info")

    def load_record(self, record_id):
        data, reg_date = self.db.get_record(record_id)
        if data:
            self.current_record_id = record_id
            self.last_loaded_record_id = record_id
            data = self.apply_unit_conversion(data)
            self.current_data = data
            self.populate_ui(data, reg_date)
        else:
            self.show_toast("Record not found.", "error")

    def on_prev_clicked(self):
        if self.current_record_id is None: return
        prev_id = self.db.get_prev_id(self.current_record_id)
        if prev_id: self.load_record(prev_id)
        else: self.show_toast("No previous record.", "warning")

    def on_next_clicked(self):
        if self.current_record_id is None: return
        next_id = self.db.get_next_id(self.current_record_id)
        if next_id: self.load_record(next_id)
        else: self.show_toast("No more records.", "warning")

    def setDateWidget(self, widget, dateStr):
        if not widget or not dateStr: return
        try:
            dt = datetime.strptime(str(dateStr).strip(), "%d-%m-%Y %I:%M %p")
            widget.setDateTime(dt)
        except ValueError:
            try:
                dt = datetime.strptime(str(dateStr).strip(), "%Y-%m-%d %I:%M %p")
                widget.setDateTime(dt)
            except ValueError:
                try:
                    dt = datetime.strptime(str(dateStr)[:14].ljust(14, '0'), "%Y%m%d%H%M%S")
                    widget.setDateTime(dt)
                except Exception: pass

    def populate_ui(self, data, reg_date=None):
        self.current_data = data

        self.ui.Name_box.setText(data.get("PATIENT", ""))
        self.ui.Age_box.setText(data.get("AGE", ""))
        self.ui.PID_box.setText(data.get("PATIENT_ID", ""))
        self.ui.lims_pid_box.setText(data.get("LIMS_PATIENT_ID", ""))
        self.ui.gender_combo_box.setCurrentText(data.get("GENDER", ""))
        self.ui.ref_by_box.setCurrentText(data.get("REF_BY", "SELF"))
        self._refresh_lims_status_badge()

        current_time_str = datetime.now().strftime("%d-%m-%Y %I:%M %p")
        self.setDateWidget(self.ui.regDateBox, data.get("REG_DATE", current_time_str))
        self.setDateWidget(self.ui.smplTestD_Box, data.get("SAMPLE_DATE", ""))
        self.setDateWidget(self.ui.reptPrintD_box, data.get("REPORT_DATE", current_time_str))

        sample = data.get("SAMPLE_TYPE", "Whole Blood")
        if isinstance(self.ui.sampleTypeBox, QLineEdit): self.ui.sampleTypeBox.setText(sample)
        else: self.ui.sampleTypeBox.setCurrentText(sample)

        if self.current_record_id: self.ui.Report_no_box.setText(str(self.current_record_id))

        images = data.get("IMAGES", {})
        def set_image(label, b64_str, default_text):
            if b64_str:
                try:
                    pixmap = QPixmap()
                    pixmap.loadFromData(base64.b64decode(b64_str))
                    label.setPixmap(pixmap.scaled(label.size(), Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
                except Exception:
                    label.clear()
                    label.setText("Image Error")
            else:
                label.clear()
                label.setText(default_text)

        wbc_img = images.get("WBC Histogram. BMP") or images.get("WBC DIFF Scattergram. HS-MS BMP")
        set_image(self.ui.img_wbc, wbc_img, "No WBC Image")
        set_image(self.ui.img_rbc, images.get("RBC Histogram. BMP"), "No RBC Image")
        set_image(self.ui.img_plt, images.get("PLT Histogram. BMP"), "No PLT Image")

        for value_widget, unit_widget, section, test in self.ui_mappings:
            item = data.get(section, {}).get(test, {})
            value_widget.setText(str(item.get("value", "")))
            unit_widget.setText(str(item.get("unit", "")))

    def edit_mode(self):
        self.uiMode = UIMode.EDIT
        self.applyUiState()

    def newReport(self):
        self.current_record_id = None
        self.current_data = {}
        self.clearUI()
        self.ui.Report_no_box.setText("NEW")
        self.uiMode = UIMode.EDIT
        self.applyUiState()

    def cancel_editing(self):
        if self.last_loaded_record_id is not None: self.load_record(self.last_loaded_record_id)
        else: self.clearUI()
        self.uiMode = UIMode.VIEW
        self.applyUiState()

    def save_and_disable_editing(self):
        print("Saving changes...")
        patient = self.ui.Name_box.text().strip()
        pid = self.ui.PID_box.text().strip()

        if not patient:
            self.show_toast("Patient Name is required.", "error")
            return
        if not pid:
            self.show_toast("Patient ID is required.", "error")
            return

        existing_images = self.current_data.get("IMAGES", {})

        self.current_data["PATIENT"] = self.ui.Name_box.text().strip()
        self.current_data["AGE"] = self.ui.Age_box.text().strip()
        self.current_data["PATIENT_ID"] = self.ui.PID_box.text().strip()
        lims_pid = self.ui.lims_pid_box.text().strip()
        self.current_data["LIMS_PATIENT_ID"] = lims_pid
        self.current_data["GENDER"] = self.ui.gender_combo_box.currentText()

        if hasattr(self.ui, "ref_by_box"):
            doctor = self.ui.ref_by_box.currentText().strip().upper()
            if not doctor: doctor = "SELF"
            self.current_data["REF_BY"] = doctor
            if self.db.add_doctor(doctor): self.refreshDoctorList()
            self.ui.ref_by_box.setCurrentText(doctor)

        if hasattr(self.ui, "regDateBox"): self.current_data["REG_DATE"] = self.ui.regDateBox.dateTime().toString("dd-MM-yyyy hh:mm AP")
        if hasattr(self.ui, "smplTestD_Box"): self.current_data["SAMPLE_DATE"] = self.ui.smplTestD_Box.dateTime().toString("dd-MM-yyyy hh:mm AP")
        if hasattr(self.ui, "reptPrintD_box"): self.current_data["REPORT_DATE"] = self.ui.reptPrintD_box.dateTime().toString("dd-MM-yyyy hh:mm AP")
        if hasattr(self.ui, "sampleTypeBox"):
            if isinstance(self.ui.sampleTypeBox, QLineEdit): self.current_data["SAMPLE_TYPE"] = self.ui.sampleTypeBox.text()
            else: self.current_data["SAMPLE_TYPE"] = self.ui.sampleTypeBox.currentText()

        self.current_data["IMAGES"] = existing_images

        for value_widget, unit_widget, section, test in self.ui_mappings:
            if section not in self.current_data: self.current_data[section] = {}
            if test not in self.current_data[section]: self.current_data[section][test] = {}
            self.current_data[section][test]["value"] = value_widget.text()
            self.current_data[section][test]["unit"] = unit_widget.text()

        # Secretly map the dynamic ref ranges behind the scenes before saving to the DB/Excel
        self.current_data = self.apply_unit_conversion(self.current_data)
        cfg = self.configMgr.loadConfig()
        self.current_data["CONFIG_SNAPSHOT"] = {
            "abs_unit": cfg.get("abs_unit", "10³/μL"),
            "ref_ranges_general": cfg.get("ref_ranges_general", {}),
            "ref_ranges_10_3": cfg.get("ref_ranges_10_3", {}),
            "ref_ranges_cells": cfg.get("ref_ranges_cells", {}),
        }

        if self.current_record_id is None:
            new_id, timestamp = self.db.add_record(self.current_data)
            self.current_record_id = new_id
            self.last_loaded_record_id = new_id
            self.ui.Report_no_box.setText(str(new_id))
        else:
            self.db.update_record(self.current_record_id, self.current_data)

        if lims_pid and cfg.get("lims_enabled", True) and cfg.get("lims_auto_sync_on_save", True):
            self.db.queue_for_lims_sync(self.current_record_id, lims_pid)
            if hasattr(self, "lims_worker"):
                self.lims_worker.trigger_sync()

        self.uiMode = UIMode.VIEW
        self.applyUiState()
        self._refresh_lims_status_badge()
        self.show_toast("Record Saved Successfully.", "success")
    
    def delete_record(self):
        if self.current_record_id is None:
            self.show_toast("No record loaded to delete.", "warning")
            return
        reply = QMessageBox.question(self, "Confirm Delete",
                                     f"Are you sure you want to permanently delete Report #{self.current_record_id}?",
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                                     QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            try:
                self.db.delete_record(self.current_record_id)
                self.show_toast("Record deleted successfully.", "success")
                prev_id = self.db.get_prev_id(self.current_record_id)
                self.current_record_id = None
                self.last_loaded_record_id = None
                
                if prev_id: self.load_record(prev_id)
                else:
                    last_id = self.db.get_last_record()
                    if last_id: self.load_record(last_id)
                    else: self.newReport()
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to delete record:\n{e}")

    def clearUI(self):
        self.current_data = {}
        self.ui.Name_box.clear()
        self.ui.Age_box.clear()
        self.ui.PID_box.clear()
        if hasattr(self.ui, "lims_pid_box"):
            self.ui.lims_pid_box.clear()
            self.ui.lims_match_lbl.setText("Not linked to LIMS")
            self.ui.lims_match_lbl.setStyleSheet("color: #7f8c8d; font-size: 9pt; font-weight: normal;")
        self._refresh_lims_status_badge()
        self.ui.gender_combo_box.setCurrentIndex(0)
        if hasattr(self.ui, "ref_by_box"): self.ui.ref_by_box.setCurrentText("SELF")
        self.ui.Report_no_box.setText("NEW")

        now = QDateTime.currentDateTime()
        if hasattr(self.ui, "regDateBox"): self.ui.regDateBox.setDateTime(now)
        if hasattr(self.ui, "smplTestD_Box"): self.ui.smplTestD_Box.setDateTime(now)
        if hasattr(self.ui, "reptPrintD_box"): self.ui.reptPrintD_box.setDateTime(now)
        if hasattr(self.ui, "sampleTypeBox"):
            if isinstance(self.ui.sampleTypeBox, QLineEdit): self.ui.sampleTypeBox.clear()
            else: self.ui.sampleTypeBox.setCurrentIndex(0)

        for value_widget, unit_widget, _, _ in self.ui_mappings:
            value_widget.clear()
            unit_widget.clear()

        if hasattr(self.ui, 'img_wbc'):
            self.ui.img_wbc.clear()
            self.ui.img_wbc.setText("WBC Histogram")
            self.ui.img_rbc.clear()
            self.ui.img_rbc.setText("RBC Histogram")
            self.ui.img_plt.clear()
            self.ui.img_plt.setText("PLT Histogram")

    def _scrape_current_state(self):
        if not self.current_data: return
        self.current_data['PATIENT'] = self.ui.Name_box.text()
        self.current_data['AGE'] = self.ui.Age_box.text()
        self.current_data['PATIENT_ID'] = self.ui.PID_box.text()
        self.current_data['GENDER'] = self.ui.gender_combo_box.currentText()
        if hasattr(self.ui, 'ref_by_box'): self.current_data['REF_BY'] = self.ui.ref_by_box.currentText()
        if hasattr(self.ui, 'regDateBox'): self.current_data['REG_DATE'] = self.ui.regDateBox.dateTime().toString("dd-MM-yyyy hh:mm AP")
        if hasattr(self.ui, 'smplTestD_Box'): self.current_data['SAMPLE_DATE'] = self.ui.smplTestD_Box.dateTime().toString("dd-MM-yyyy hh:mm AP")
        if hasattr(self.ui, 'sampleTypeBox'):
            if isinstance(self.ui.sampleTypeBox, QLineEdit): self.current_data['SAMPLE_TYPE'] = self.ui.sampleTypeBox.text()
            else: self.current_data['SAMPLE_TYPE'] = self.ui.sampleTypeBox.currentText()

        for value_widget, unit_widget, section, test in self.ui_mappings:
            if section not in self.current_data: self.current_data[section] = {}
            if test not in self.current_data[section]: self.current_data[section][test] = {}
            self.current_data[section][test]["value"] = value_widget.text()
            self.current_data[section][test]["unit"] = unit_widget.text()
            
        # Ensure units/ref_ranges are populated natively before Excel extraction gets it
        self.current_data = self.apply_unit_conversion(self.current_data)
            
    def _update_print_date(self):
        now_str = datetime.now().strftime("%d-%m-%Y %I:%M %p")
        if hasattr(self.ui, 'reptPrintD_box'): self.ui.reptPrintD_box.setDateTime(QDateTime.currentDateTime())
        self.current_data['REPORT_DATE'] = now_str

    def generate_excel(self):
        if not self.current_data:
            self.show_toast("No data loaded!", "warning")
            return
        if self.uiMode == UIMode.VIEW:
             self._scrape_current_state()
             self._update_print_date()
        
        wants_graphs = self.ui.chk_include_graphs.isChecked()
        wants_sign = self.ui.chk_include_sign.isChecked()
        sign_path = self.configMgr.loadConfig().get("sign_path", "")
        
        success = self.excel_gen.generate(self.current_data, include_graphs=wants_graphs, include_sign=wants_sign, sign_path=sign_path)
        if success:
            self.show_toast("Excel Generated Successfully.", "success")
            self.excel_gen.open_file()
        else:
            self.show_toast("Could not generate report. Close the Excel file if it's open.", "error")

    def generate_pdf_report(self):
        if not self.current_data:
            self.show_toast("No data loaded!", "warning")
            return
        if self.uiMode == UIMode.EDIT:
            self._scrape_current_state()
            self._update_print_date()

        wants_graphs = self.ui.chk_include_graphs.isChecked()
        wants_sign = self.ui.chk_include_sign.isChecked()
        sign_path = self.configMgr.loadConfig().get("sign_path", "")
        
        QApplication.setOverrideCursor(sys.modules['PySide6.QtCore'].Qt.WaitCursor)
        success, result_msg = self.excel_gen.save_as_pdf(self.current_data, include_graphs=wants_graphs, include_sign=wants_sign, sign_path=sign_path)
        QApplication.restoreOverrideCursor()
        
        if success:
            self.excel_gen.open_pdf_folder()
            self.show_toast("PDF Saved Successfully.", "success")
        else:
            QMessageBox.critical(self, "Error", f"PDF Generation Failed:\n{result_msg}")

    def printReports(self):
        if not self.current_data:
            self.show_toast("No data loaded to print!", "warning")
            return
        if self.uiMode == UIMode.VIEW:
            self._scrape_current_state()
            self._update_print_date()

        wants_graphs = self.ui.chk_include_graphs.isChecked()
        wants_sign = self.ui.chk_include_sign.isChecked()
        sign_path = self.configMgr.loadConfig().get("sign_path", "")
        
        QApplication.setOverrideCursor(sys.modules['PySide6.QtCore'].Qt.WaitCursor)
        success, msg = self.excel_gen.print_file(self.current_data, include_graphs=wants_graphs, include_sign=wants_sign, sign_path=sign_path)
        QApplication.restoreOverrideCursor()

        if success:
            self.show_toast("Document sent to printer.", "success")
        else:
            QMessageBox.critical(self, "Print Error", f"Failed to print:\n {msg}")

if __name__ == "__main__":
    app = QApplication(sys.argv)

    icon_path = resource_path("assets/icons/logo.ico")
    app.setWindowIcon(QIcon(icon_path))

    login = LoginDialog()

    if login.exec() == QDialog.DialogCode.Accepted:
        window = MainWindow()
        window.show()
        sys.exit(app.exec())



# UPDATE_LICENSE_2024-01-01_2027-08-30


