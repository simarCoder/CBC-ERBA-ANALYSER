# # ... existing code ...
# from PySide6.QtWidgets import (QApplication, QMainWindow, QMessageBox, QDialog, 
#                                QVBoxLayout, QHBoxLayout, QGridLayout, QFormLayout, 
#                                QGroupBox, QFrame, QSplitter, QDateEdit, 
#                                QDateTimeEdit, QComboBox, QPlainTextEdit, 
#                                QCheckBox, QProgressBar, QLineEdit, QPushButton, 
#                                QLabel, QWidget, QGraphicsDropShadowEffect, QSizePolicy,
#                                QFileDialog, QGraphicsOpacityEffect)
# from PySide6.QtCore import QThread, Signal, Slot, QDate, QDateTime, Qt, QObject, QTimer, QPropertyAnimation, QEasingCurve

# import parserModule
# import database
# # ... existing code ...
# class UIMode(Enum):
#     VIEW = auto()
#     EDIT = auto()

# class UIContainer:
#     """Empty container for UI objects"""
#     pass

# class Toast(QFrame):
#     """Custom Animated Toast Notification for Non-Blocking Alerts"""
#     def __init__(self, parent, message, type="success", duration=3000):
#         super().__init__(parent)
#         self.parent_widget = parent
#         self.duration = duration
        
#         # Styling based on alert type
#         colors = {
#             "success": ("#d4edda", "#155724", "#c3e6cb", "✅"),
#             "error": ("#f8d7da", "#721c24", "#f5c6cb", "❌"),
#             "warning": ("#fff3cd", "#856404", "#ffeeba", "⚠️"),
#             "info": ("#d1ecf1", "#0c5460", "#bee5eb", "ℹ️")
#         }
#         bg, color, border, icon = colors.get(type, colors["info"])
        
#         self.setObjectName("Toast")
#         self.setStyleSheet(f"""
#             QFrame#Toast {{
#                 background-color: {bg};
#                 border: 1px solid {border};
#                 border-radius: 8px;
#             }}
#             QLabel {{
#                 color: {color};
#                 font-size: 10pt;
#                 font-weight: bold;
#                 background: transparent;
#                 border: none;
#             }}
#         """)
        
#         layout = QHBoxLayout(self)
#         layout.setContentsMargins(15, 10, 15, 10)
        
#         icon_lbl = QLabel(icon)
#         text_lbl = QLabel(message)
#         text_lbl.setWordWrap(True)
        
#         layout.addWidget(icon_lbl)
#         layout.addWidget(text_lbl)
        
#         # Animation setup (Opacity)
#         self.opacity_effect = QGraphicsOpacityEffect(self)
#         self.setGraphicsEffect(self.opacity_effect)
#         self.opacity_effect.setOpacity(0.0)
        
#         self.fade_in = QPropertyAnimation(self.opacity_effect, b"opacity")
#         self.fade_in.setDuration(300)
#         self.fade_in.setStartValue(0.0)
#         self.fade_in.setEndValue(1.0)
#         self.fade_in.setEasingCurve(QEasingCurve.Type.OutCubic)
        
#         self.fade_out = QPropertyAnimation(self.opacity_effect, b"opacity")
#         self.fade_out.setDuration(500)
#         self.fade_out.setStartValue(1.0)
#         self.fade_out.setEndValue(0.0)
#         self.fade_out.setEasingCurve(QEasingCurve.Type.InCubic)
#         self.fade_out.finished.connect(self.deleteLater)
        
#         # Timer to trigger fade out
#         self.timer = QTimer(self)
#         self.timer.setSingleShot(True)
#         self.timer.setInterval(self.duration)
#         self.timer.timeout.connect(self.fade_out.start)
        
#     def show_toast(self):
#         self.adjustSize()
#         padding = 25
#         # Float the toast at the bottom right corner of the parent main window
#         x = self.parent_widget.width() - self.width() - padding
#         y = self.parent_widget.height() - self.height() - padding
#         self.move(x, y)
#         self.show()
#         self.fade_in.start()
#         self.timer.start()


# class serverStart(QThread):
# # ... existing code ...
#         self.ui.regDateBox.setDate(QDate.currentDate())
#         self.ui.reptPrintD_box.setDateTime(QDateTime.currentDateTime())
#         self.ui.smplTestD_Box.setDateTime(QDateTime.currentDateTime())
    
#         self._current_toast = None # Keeps track of active toast
        
#         self.ui.ref_by_box.setEditable(True)
#         self.ui.ref_by_box.setInsertPolicy(QComboBox.InsertPolicy.NoInsert)
# # ... existing code ...
#         splitter.addWidget(left_panel)
#         splitter.addWidget(right_panel)
#         splitter.setSizes([850, 250])

#     def show_toast(self, message, toast_type="success"):
#         """Helper to show modern, non-blocking floating notifications"""
#         if self._current_toast:
#             try: self._current_toast.deleteLater()
#             except RuntimeError: pass
#         self._current_toast = Toast(self, message, type=toast_type)
#         self._current_toast.show_toast()

#     def apply_unit_conversion(self, data):
# # ... existing code ...
#         if data:
#             self.current_record_id = record_id
#             self.last_loaded_record_id = record_id
#             data = self.apply_unit_conversion(data)
#             self.current_data = data
#             self.populate_ui(data, reg_date)
#         else:
#             self.show_toast("Record not found.", "error")

#     def on_prev_clicked(self):
#         if self.current_record_id is None: return
#         prev_id = self.db.get_prev_id(self.current_record_id)
#         if prev_id: self.load_record(prev_id)
#         else: self.show_toast("No previous record found.", "warning")

#     def on_next_clicked(self):
#         if self.current_record_id is None: return
#         next_id = self.db.get_next_id(self.current_record_id)
#         if next_id: self.load_record(next_id)
#         else: self.show_toast("No more records found.", "warning")

#     def setDateWidget(self, widget, dateStr):
# # ... existing code ...
#     def save_and_disable_editing(self):
#         print("Saving changes...")
#         patient = self.ui.Name_box.text().strip()
#         pid = self.ui.PID_box.text().strip()

#         if not patient:
#             self.show_toast("Patient Name is required.", "error")
#             return
#         if not pid:
#             self.show_toast("Patient ID is required.", "error")
#             return

#         existing_images = self.current_data.get("IMAGES", {})
# # ... existing code ...
#         self.uiMode = UIMode.VIEW
#         self.applyUiState()
#         self.show_toast("Record Saved Successfully.", "success")
    
#     def delete_record(self):
#         if self.current_record_id is None:
#             self.show_toast("No record loaded to delete.", "warning")
#             return

#         reply = QMessageBox.question(self, "Confirm Delete",
# # ... existing code ...
#                 # Issue the delete command to the database
#                 self.db.delete_record(self.current_record_id)
#                 self.show_toast("Record deleted successfully.", "success")
                
#                 # Fetch a nearby record to populate the UI
# # ... existing code ...
#     def generate_excel(self):
#         if not self.current_data:
#             self.show_toast("No data loaded!", "warning")
#             return
#         if self.uiMode == UIMode.VIEW:
# # ... existing code ...
        
#         success = self.excel_gen.generate(self.current_data, include_graphs=wants_graphs, include_sign=wants_sign, sign_path=sign_path)
#         if success:
#             self.show_toast("Excel Generated Successfully.", "success")
#             self.excel_gen.open_file()
#         else:
#             self.show_toast("Could not generate report. Close the Excel file if it's open.", "error")

#     def generate_pdf_report(self):
#         if not self.current_data:
#             self.show_toast("No data loaded!", "warning")
#             return
#         if self.uiMode == UIMode.EDIT:
# # ... existing code ...
#         if success:
#             self.excel_gen.open_pdf_folder()
#             self.show_toast("PDF Saved Successfully.", "success")
#         else:
#             QMessageBox.critical(self, "Error", f"PDF Generation Failed:\n{result_msg}")

#     def printReports(self):
#         if not self.current_data:
#             self.show_toast("No data loaded to print!", "warning")
#             return
#         if self.uiMode == UIMode.VIEW:
# # ... existing code ...
#         QApplication.restoreOverrideCursor()

#         if success:
#             self.show_toast("Document sent to printer.", "success")
#         else:
#             QMessageBox.critical(self, "Print Error", f"Failed to print:\n {msg}")

# if __name__ == "__main__":
# # ... existing code ...
# ```eof

# ... existing code ...
UNIT_MAPPING = {
    "NEU#_UNIT": "F23",
    "LYM#_UNIT": "F24",
    "MON#_UNIT": "F25",
    "EOS#_UNIT": "F26",
    "BAS#_UNIT": "F27",
}

ABS_REF_MAPPING = {
    "NEU#_REF" : "G23",
    "LYM#_REF" : "G24",
    "MON#_REF" : "G25",
    "EOS#_REF" : "G26",
    "BAS#_REF" : "G27"
}

# The cell where the digital signature will be dynamically placed
# Set to I50 so the top-left corner starts exactly where the screenshot shows.
SIGNATURE_CELL = "I50"

class ExcelReport:
# ... existing code ...
    def generate(self, data_dict, include_graphs=True, include_sign=False, sign_path=""):
        # Choose the correct template dynamically
        template_path = self.template_with_graphs if include_graphs else self.template_no_graphs

        if not os.path.exists(template_path):
            self._create_dummy_template(template_path)
            print(f"WARNING: Template '{template_path}' not found. Created a dummy one.")

        try:
            wb = openpyxl.load_workbook(template_path)
            ws = wb.active 
        except Exception as e:
            print(f"Error loading Excel template: {e}")
            return False

        flat_data = self._flatten_data(data_dict)

        for key, cell_address in CELL_MAPPING.items():
            if key in flat_data:
                val = flat_data[key]
                clean_val = val

                if isinstance(val, (dict, list)):
                    clean_val = str(val) 
                else:
                    try: clean_val = float(val)
                    except (ValueError, TypeError): clean_val = val

                target = ws[cell_address]
                if isinstance(target, tuple): target[0][0].value = clean_val
                else: target.value = clean_val

        for key, cell_address in UNIT_MAPPING.items():
            if key in flat_data:
                unit_val = flat_data[key]
                target = ws[cell_address]
                if isinstance(target, tuple): target[0][0].value = unit_val
                else: target.value = unit_val

        # ---> DYNAMICALLY WRITE ABSOLUTE REFERENCE RANGES TO EXCEL <---
        for key, cell_address in ABS_REF_MAPPING.items():
            if key in flat_data and cell_address:
                ref_val = flat_data[key]
                target = ws[cell_address]
                if isinstance(target, tuple): target[0][0].value = ref_val
                else: target.value = ref_val

        # Only process and insert images if the checkbox is True
# ... existing code ...
    def _flatten_data(self, nested_data):
        flat = {}
        flat["PATIENT"] = nested_data.get("PATIENT", "")
        flat["AGE"] = nested_data.get("AGE", "")
        flat["GENDER"] = nested_data.get("GENDER", "") 
        flat["PATIENT_ID"] = nested_data.get("PATIENT_ID", "")
        flat["REF_BY"] = nested_data.get("REF_BY", "")

        flat["REG_DATE"] = nested_data.get("REG_DATE", "")
        flat["SAMPLE_DATE"] = nested_data.get("SAMPLE_DATE", "")
        flat["REPORT_DATE"] = nested_data.get("REPORT_DATE", "")
        flat["SAMPLE_TYPE"] = nested_data.get("SAMPLE_TYPE", "")

        for section_key, section_val in nested_data.items():
            if isinstance(section_val, dict):
                for test_name, test_data in section_val.items():
                    if isinstance(test_data, dict):
                        flat[test_name] = test_data.get("value", "")
                        flat[f"{test_name}_UNIT"] = test_data.get("unit", "")
                        # Flatten the ref range so the Excel generator can find it
                        flat[f"{test_name}_REF"] = test_data.get("ref_range", "")
        return flat

# ... existing code ...
```eof

### 2. Update `main.py`

```python:main.py
# ... existing code ...
        splitter.addWidget(left_panel)
        splitter.addWidget(right_panel)
        splitter.setSizes([850, 250])

    def show_toast(self, message, toast_type="success"):
        """Helper to show modern, non-blocking floating notifications"""
        if self._current_toast:
            try: self._current_toast.deleteLater()
            except RuntimeError: pass
        self._current_toast = Toast(self, message, type=toast_type)
        self._current_toast.show_toast()

    def apply_unit_conversion(self, data):
        if not data: return data
        cfg = self.configMgr.loadConfig()
        target_unit = cfg.get("abs_unit", "10³/μL")
        
        # --- STANDARD REFERENCE RANGES ---
        # Modify these numbers if your lab uses different standard values
        ref_ranges_10_3 = {
            "NEU#": "2.00 - 7.00",
            "LYM#": "1.00 - 3.00",
            "MON#": "0.20 - 1.00",
            "EOS#": "0.02 - 0.50",
            "BAS#": "0.00 - 0.10"
        }
        ref_ranges_cells = {
            "NEU#": "2000 - 7000",
            "LYM#": "1000 - 3000",
            "MON#": "200 - 1000",
            "EOS#": "20 - 500",
            "BAS#": "0 - 100"
        }
        
        for section in ["WBC_ABSOLUTE"]: 
            if section not in data: continue
            for test, item in data[section].items():
                if not item: continue
                
                # 1. Dynamically assign reference range based on chosen unit
                if target_unit == "cells/μL":
                    item["ref_range"] = ref_ranges_cells.get(test, "")
                else:
                    item["ref_range"] = ref_ranges_10_3.get(test, "")

                # 2. Perform the mathematical unit conversions
                if "value" not in item: continue
                val_str = str(item.get("value", "")).strip()
                current_unit = str(item.get("unit", "")).strip()
                if not val_str: continue

                try: val = float(val_str)
                except ValueError: continue
                
                if target_unit == "cells/μL" and current_unit in ["10*3/uL", "10^3/uL", "10³/μL"]:
                    item["value"] = str(int(val * 1000))
                    item["unit"] = "cells/μL"
                elif target_unit == "10³/μL" and current_unit == "cells/μL":
                    item["value"] = str(round(val / 1000, 3))
                    item["unit"] = "10³/μL"
                elif target_unit == "10³/μL" and current_unit in ["10*3/uL", "10^3/uL"]:
                    item["unit"] = "10³/μL"
                    
        return data

    @Slot(bool)
# ... existing code ...
    def populate_ui(self, data, reg_date=None):
        self.current_data = data

        self.ui.Name_box.setText(data.get("PATIENT", ""))
        self.ui.Age_box.setText(data.get("AGE", ""))
        self.ui.PID_box.setText(data.get("PATIENT_ID", ""))
        self.ui.gender_combo_box.setCurrentText(data.get("GENDER", "Male"))
        self.ui.ref_by_box.setCurrentText(data.get("REF_BY", "SELF"))

        current_time_str = datetime.now().strftime("%d-%m-%Y %I:%M %p")
        self.setDateWidget(self.ui.regDateBox, data.get("REG_DATE", current_time_str))
        self.setDateWidget(self.ui.smplTestD_Box, data.get("SAMPLE_DATE", ""))
        self.setDateWidget(self.ui.reptPrintD_box, data.get("REPORT_DATE", current_time_str))

        sample = data.get("SAMPLE_TYPE", "Whole Blood")
        if isinstance(self.ui.sampleTypeBox, QLineEdit):
            self.ui.sampleTypeBox.setText(sample)
        else:
            self.ui.sampleTypeBox.setCurrentText(sample)

        if self.current_record_id:
            self.ui.Report_no_box.setText(str(self.current_record_id))

        images = data.get("IMAGES", {})
        
        def set_image(label, b64_str, default_text):
            if b64_str:
                try:
                    pixmap = QPixmap()
                    pixmap.loadFromData(base64.b64decode(b64_str))
                    label.setPixmap(pixmap.scaled(label.size(), Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
                except Exception as e:
                    label.clear()
                    label.setText("Image Error")
            else:
                label.clear()
                label.setText(default_text)

        wbc_img = images.get("WBC Histogram. BMP") or images.get("WBC DIFF Scattergram. HS-MS BMP")
        set_image(self.ui.img_wbc, wbc_img, "No WBC Image")
        set_image(self.ui.img_rbc, images.get("RBC Histogram. BMP"), "No RBC Image")
        set_image(self.ui.img_plt, images.get("PLT Histogram. BMP"), "No PLT Image")

        # FIXED UI MAPPING BUG: The second widget is the Reference Range widget, not the unit widget!
        for value_widget, ref_widget, section, test in self.ui_mappings:
            item = data.get(section, {}).get(test, {})
            value_widget.setText(str(item.get("value", "")))
            ref_widget.setText(str(item.get("ref_range", "")))

    def edit_mode(self):
# ... existing code ...
        self.current_data["IMAGES"] = existing_images

        # FIXED UI MAPPING BUG: Save the ref_range from the UI, but do not destroy the units already in the dict.
        for value_widget, ref_widget, section, test in self.ui_mappings:
            if section not in self.current_data: self.current_data[section] = {}
            if test not in self.current_data[section]: self.current_data[section][test] = {}
            self.current_data[section][test]["value"] = value_widget.text()
            self.current_data[section][test]["ref_range"] = ref_widget.text()

        if self.current_record_id is None:
# ... existing code ...
        if hasattr(self.ui, "sampleTypeBox"):
            if isinstance(self.ui.sampleTypeBox, QLineEdit): self.ui.sampleTypeBox.clear()
            else: self.ui.sampleTypeBox.setCurrentIndex(0)

        for value_widget, ref_widget, _, _ in self.ui_mappings:
            value_widget.clear()
            ref_widget.clear()

        if hasattr(self.ui, 'img_wbc'):
# ... existing code ...
        if hasattr(self.ui, 'sampleTypeBox'):
            if isinstance(self.ui.sampleTypeBox, QLineEdit):
                self.current_data['SAMPLE_TYPE'] = self.ui.sampleTypeBox.text()
            else:
                self.current_data['SAMPLE_TYPE'] = self.ui.sampleTypeBox.currentText()

        for value_widget, ref_widget, section, test in self.ui_mappings:
            if section not in self.current_data: self.current_data[section] = {}
            if test not in self.current_data[section]: self.current_data[section][test] = {}
            self.current_data[section][test]["value"] = value_widget.text()
            self.current_data[section][test]["ref_range"] = ref_widget.text()
            
    def _update_print_date(self):
# ... existing code ...
```eof