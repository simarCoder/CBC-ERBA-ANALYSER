import base64
from datetime import datetime
import os

class LicenseManager:
    def __init__(self, filepath="license.dat"):
        self.filepath = filepath
        self.minValidDate = datetime(2025, 1, 1)     

    def encode_(self, dateStr):
        """Obscures the date string so it isn't human readable, and it remains safe."""
        # Simple Base64 encoding
        # For real security we will use encryption(Fernet/AES), but this stops casual editing
        return base64.b64encode(dateStr.encode()).decode()
    
    def decode_(self, encodedStr):
        """Decodes the obscured string back to a date"""
        try:
            return base64.b64decode(encodedStr.encode()).decode()
        except:
            return None
        
    def validate(self):
        """Checks the specific state of the license.
        Returns one of: "VALID", "MISSING", "CLOCK_ERROR", "EXPIRED", "CORRUPT"
        """
        now = datetime.now()

        # --- Global Check System Clock (Time Travel past hardcoded minimum) ---
        if now < self.minValidDate:
            return "CLOCK_ERROR"
        
        if not os.path.exists(self.filepath):
            return "MISSING"
            
        try:
            with open(self.filepath, "r") as f:
                encoded = f.read().strip()
                dateStr = self.decode_(encoded)
                
                if not dateStr:
                    return "CORRUPT"
                
                # --- NEW LOGIC: Handle double-date format (Start_End) ---
                if "_" in dateStr:
                    start_str, end_str = dateStr.split("_")
                    start_date = datetime.strptime(start_str, "%Y-%m-%d")
                    end_date = datetime.strptime(end_str, "%Y-%m-%d")
                    
                    # If the current date is BEFORE the start date (likely backdated clock)
                    if now < start_date:
                        return "CLOCK_ERROR"
                        
                    # If the current date is AFTER the end date
                    if now > end_date:
                        return "EXPIRED"
                        
                # --- LEGACY LOGIC: Handle single-date format (End only) ---
                else:
                    expiryDate = datetime.strptime(dateStr, "%Y-%m-%d")
                    if now > expiryDate:
                        return "EXPIRED"
                
                return "VALID"
                
        except Exception:
            return "CORRUPT"
        
    def getExpiryDate(self):
        """Reads the file and returns the decoded string (used for UI Display)."""
        if not os.path.exists(self.filepath):
            return "Not Found"
        try:
            with open(self.filepath, "r") as f:
                return self.decode_(f.read().strip())
        except:
            return "Error"
        
    def updateLicense(self, newDateStr):
        """ Saves a new date string (Single or Double format)"""
        with open(self.filepath, "w") as f:
            encoded = self.encode_(newDateStr)
            f.write(encoded)