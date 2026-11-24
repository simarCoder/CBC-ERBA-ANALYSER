import PyInstaller.__main__
import os
import shutil

# --- CONFIGURATION ---
APP_NAME = "CBC_Analyzer_Pro"
MAIN_SCRIPT = "main.py"
ICON_PATH = "assets/icons/logo.ico"

# CHOOSE YOUR BUILD MODE:
# Set to True for a single .exe file (Neat, but takes ~5 seconds to open).
# Set to False for a folder distribution (Instant opening time).
ONE_FILE_MODE = True 

print(f"Starting PyInstaller build for {APP_NAME}...")

# Base PyInstaller arguments
pyinstaller_args = [
    MAIN_SCRIPT,
    f'--name={APP_NAME}',
    '--windowed',         # Hides the black background console window
    '--clean',            # Cleans the cache before building
    '--noconfirm'         # Overwrites previous builds without asking
]

# Add Icon if it exists
if os.path.exists(ICON_PATH):
    pyinstaller_args.append(f'--icon={ICON_PATH}')
    # Also bundle the icon inside the app for the window title bar
    pyinstaller_args.append(f'--add-data={ICON_PATH};assets/icons')
else:
    print(f"Warning: Icon not found at {ICON_PATH}")

# Add Excel Templates to the bundle
if os.path.exists("report_template.xlsx"):
    pyinstaller_args.append('--add-data=report_template.xlsx;.')
if os.path.exists("report_template_graphs.xlsx"):
    pyinstaller_args.append('--add-data=report_template_graphs.xlsx;.')

# Apply Build Mode
if ONE_FILE_MODE:
    pyinstaller_args.append('--onefile')
else:
    pyinstaller_args.append('--onedir')

# Execute PyInstaller
try:
    PyInstaller.__main__.run(pyinstaller_args)
    print("\n=======================================================")
    print(f"✅ Build Successful!")
    print(f"Your application is located in the 'dist' folder.")
    print("=======================================================")
except Exception as e:
    print(f"\n❌ Build Failed: {e}")