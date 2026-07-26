import openpyxl
from openpyxl.drawing.image import Image as XLImage
import os
import sys
import base64
from datetime import datetime
import win32com.client 
import pythoncom

# --- CONFIGURATION ---
CELL_MAPPING = {
    "PATIENT": "D3",        
    "AGE": "D4",            
    "PATIENT_ID": "D6",     
    "DATE": "H5",
    "GENDER" : "D5",
    "REF_BY": "I6",
    "REG_DATE": "I3",       
    "SAMPLE_DATE": "I4",    
    "REPORT_DATE": "I5",    
    "SAMPLE_TYPE": "D7",    
    "RBC": "D33",
    "HGB": "D32",
    "HCT": "D34",
    "MCV": "D35",
    "MCH": "D36",
    "MCHC": "D37",
    "RDW-CV": "D38",
    "RDW-SD": "D39",
    "WBC": "D13",
    "NEU%": "D14",
    "LYM%": "D15",
    "MON%": "D16",
    "EOS%": "D17",
    "BAS%": "D18",
    "NEU#": "D23",
    "LYM#": "D24",
    "MON#": "D25",
    "EOS#": "D26",
    "BAS#": "D27",
    "PLT": "D43",
    "MPV": "D44",
    "PDW-CV": "D45",
    "PDW-SD": "D46",
    "PCT": "D47",
    "P-LCR": "D48",
    "P-LCC": "D49"
}

IMAGES_MAPPING = {
    "WBC Histogram. BMP" : "I13",
    "RBC Histogram. BMP" : "I32",
    "PLT Histogram. BMP" : "I43" 
}

# Units go to Column F
UNIT_MAPPING = {
    "NEU#_UNIT": "F23",
    "LYM#_UNIT": "F24",
    "MON#_UNIT": "F25",
    "EOS#_UNIT": "F26",
    "BAS#_UNIT": "F27",
}

# All Ref Ranges go to Column G
REF_MAPPING = {
    "WBC_REF": "G13", "NEU%_REF": "G14", "LYM%_REF": "G15", 
    "MON%_REF": "G16", "EOS%_REF": "G17", "BAS%_REF": "G18",
    
    "NEU#_REF" : "G23", "LYM#_REF" : "G24", "MON#_REF" : "G25",
    "EOS#_REF" : "G26", "BAS#_REF" : "G27",

    "HGB_REF": "G32", "RBC_REF": "G33", "HCT_REF": "G34", 
    "MCV_REF": "G35", "MCH_REF": "G36", "MCHC_REF": "G37", 
    "RDW-CV_REF": "G38", "RDW-SD_REF": "G39",

    "PLT_REF": "G43", "MPV_REF": "G44", "PDW-CV_REF": "G45", 
    "PDW-SD_REF": "G46", "PCT_REF": "G47", "P-LCR_REF": "G48", 
    "P-LCC_REF": "G49"
}

# The cell where the digital signature will be dynamically placed
SIGNATURE_CELL = "I50"

class ExcelReport:
    def __init__(self, output_path="current_report.xlsx"):
        self.template_with_graphs = "report_template_graphs.xlsx"
        self.template_no_graphs = "report_template.xlsx"
        
        self.output_path = output_path
        self.pdf_folder = os.path.join(os.getcwd(), "PDF_Reports")
        self.tempImgFolder = os.path.join(os.getcwd(), "temp_images")
        if not os.path.exists(self.tempImgFolder):
            os.makedirs(self.tempImgFolder)

    def generate(self, data_dict, include_graphs=True, include_sign=False, sign_path=""):
        template_path = self.template_with_graphs if include_graphs else self.template_no_graphs

        if not os.path.exists(template_path):
            self._create_dummy_template(template_path)
            print(f"WARNING: Template '{template_path}' not found.")

        try:
            wb = openpyxl.load_workbook(template_path)
            ws = wb.active 
        except Exception as e:
            print(f"Error loading Excel template: {e}")
            return False

        flat_data = self._flatten_data(data_dict)

        # 1. Write Values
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

        # 2. Write Units (to Column F)
        for key, cell_address in UNIT_MAPPING.items():
            if key in flat_data:
                unit_val = flat_data[key]
                target = ws[cell_address]
                if isinstance(target, tuple): target[0][0].value = unit_val
                else: target.value = unit_val
                
        # 3. Write All Ref Ranges (to Column G)
        for key, cell_address in REF_MAPPING.items():
            if key in flat_data:
                ref_val = flat_data[key]
                target = ws[cell_address]
                if isinstance(target, tuple): target[0][0].value = ref_val
                else: target.value = ref_val

        # 4. Insert Images
        if include_graphs:
            imagesDict = data_dict.get("IMAGES", {})
            for imgName , base64Str in imagesDict.items():
                targetCell = IMAGES_MAPPING.get(imgName.strip())
                if targetCell and base64Str:
                    try:
                        imgData = base64.b64decode(base64Str)
                        safeName = "".join([c for c in imgName if c.isalnum()]) + ".png"
                        imgPath = os.path.join(self.tempImgFolder, safeName)
                        with open(imgPath, "wb") as f: f.write(imgData)

                        img = XLImage(imgPath)
                        MAX_HIST_W = 280
                        MAX_HIST_H = 160
                        hist_scale = min(MAX_HIST_W / img.width, MAX_HIST_H / img.height)
                        if hist_scale < 1.0: 
                            img.width = int(img.width * hist_scale)
                            img.height = int(img.height * hist_scale)

                        ws.add_image(img, targetCell)
                    except Exception as e:
                        print(f"Failed to insert image {imgName}: {e}")

        # 5. Insert Signature
        if include_sign and sign_path and os.path.exists(sign_path):
            try:
                sign_img = XLImage(sign_path)
                MAX_SIGN_W = 200
                MAX_SIGN_H = 90
                sign_scale = min(MAX_SIGN_W / sign_img.width, MAX_SIGN_H / sign_img.height)
                if sign_scale < 1.0: 
                    sign_img.width = int(sign_img.width * sign_scale)
                    sign_img.height = int(sign_img.height * sign_scale)
                
                ws.add_image(sign_img, SIGNATURE_CELL)
            except Exception as e:
                print(f"Failed to insert signature: {e}")

        try:
            wb.save(self.output_path)
            return True
        except PermissionError:
            print("ERROR: Could not save file. Is it open in Excel?")
            return False

    def save_as_pdf(self, data_dict, include_graphs=True, include_sign=False, sign_path=""):
        if not self.generate(data_dict, include_graphs=include_graphs, include_sign=include_sign, sign_path=sign_path):
            return False, "Could not save intermediate Excel file."

        if not os.path.exists(self.pdf_folder):
            try: os.makedirs(self.pdf_folder)
            except OSError as e: return False, f"Could not create PDF folder: {e}"

        p_name = str(data_dict.get("PATIENT", "Unknown")).strip()
        p_name = "".join([c for c in p_name if c.isalpha() or c.isdigit() or c==' ']).rstrip()
        p_id = str(data_dict.get("PATIENT_ID", "NoID"))
        date_str = datetime.now().strftime("%Y-%m-%d_%H%M%S")
        pdf_name = f"{p_id}_{p_name}_{date_str}.pdf"
        pdf_path = os.path.join(self.pdf_folder, pdf_name)

        abs_excel_path = os.path.abspath(self.output_path)
        abs_pdf_path = os.path.abspath(pdf_path)

        excel_app = None
        wb = None
        try:
            pythoncom.CoInitialize() 
            excel_app = win32com.client.Dispatch("Excel.Application")
            excel_app.Visible = False
            excel_app.DisplayAlerts = False
            
            wb = excel_app.Workbooks.Open(abs_excel_path)
            ws = wb.ActiveSheet
            try: ws.Unprotect()
            except: pass

            for shape in ws.Shapes:
                try: shape.Placement = 1 
                except: pass

            excel_app.ScreenUpdating = True
            wb.Save()
            wb.ExportAsFixedFormat(0, abs_pdf_path, 0, True, False)
            return True, abs_pdf_path
        except Exception as e:
            return False, str(e)
        finally:
            if wb:
                try: wb.Close(False)
                except: pass
            if excel_app:
                try: excel_app.Quit()
                except: pass
            pythoncom.CoUninitialize()

    def print_file(self, data_dict, include_graphs=True, include_sign=False, sign_path=""):
        if not self.generate(data_dict, include_graphs=include_graphs, include_sign=include_sign, sign_path=sign_path):
            return False, "Could not save intermediate Excel file."

        abs_excel_path = os.path.abspath(self.output_path)
        excel_app = None
        wb = None
        try:
            pythoncom.CoInitialize()
            excel_app = win32com.client.Dispatch("Excel.Application")
            excel_app.Visible = False
            excel_app.DisplayAlerts = False

            wb = excel_app.Workbooks.Open(abs_excel_path)
            ws = wb.ActiveSheet
            for shape in ws.Shapes:
                try: shape.Placement = 1
                except: pass
            
            wb.Save() 
            wb.PrintOut()
            return True, "Sent to Printer"
        except Exception as e:
            return False, str(e)
        finally:
            if wb:
                try: wb.Close(False)
                except: pass
            if excel_app:
                try: excel_app.Quit()
                except: pass
            pythoncom.CoUninitialize()

    def open_file(self):
        if os.path.exists(self.output_path):
            if sys.platform == "win32": os.startfile(self.output_path)
            else:
                import subprocess
                opener = "open" if sys.platform == "darwin" else "xdg-open"
                subprocess.call([opener, self.output_path])

    def open_pdf_folder(self):
        if os.path.exists(self.pdf_folder):
            if sys.platform == "win32": os.startfile(self.pdf_folder)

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
                        # Make sure to flatten the Ref Range separately so the template gets both!
                        flat[f"{test_name}_REF"] = test_data.get("ref_range", "")
        return flat

    def _create_dummy_template(self, template_path):
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "CBC Report"
        ws['A1'] = f"WARNING: THIS IS A GENERATED DUMMY TEMPLATE ({template_path})."
        for key, cell in CELL_MAPPING.items(): ws[cell] = f"{{ {key} }}" 
        wb.save(template_path)