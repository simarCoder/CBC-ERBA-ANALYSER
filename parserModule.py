# MSH|^~\&|H560|Erba|||20251229145248||ORU^R01|20251229_145139_215|P|2.3.1||||||UNICODE

# raw_data = """
# PID|1||||^HARVINDER KAUR
# PV1|1
# OBR|1||2559|01001^Automated Count^99MRC||20251229145117|20251229145139|||||||20251229145117||||||||||HM||||||||admin
# OBX|1|IS|02001^Take Mode^99MRC||O||||||F
# OBX|2|IS|02002^Blood Mode^99MRC||W||||||F
# OBX|3|IS|02003^Test Mode^99MRC||CBC+DIFF||||||F
# OBX|4|NM|30525-0^Age^LN||50|yr|||||F
# OBX|5|IS|09001^Remark^99MRC||||||||F
# OBX|6|IS|03001^Ref Group^99MRC||General||||||F
# OBX|7|NM|6690-2^WBC^LN||6.67|10*3/uL|3.50-9.50|~N|||F
# OBX|8|NM|770-8^NEU%^LN||62.0|%|40.0-75.0|~N|||F
# OBX|9|NM|736-9^LYM%^LN||28.3|%|20.0-50.0|~N|||F
# OBX|10|NM|5905-5^MON%^LN||7.0|%|3.0-10.0|~N|||F
# OBX|11|NM|713-8^EOS%^LN||2.1|%|0.4-8.0|~N|||F
# OBX|12|NM|706-2^BAS%^LN||0.6|%|0.0-1.0|~N|||F
# OBX|13|NM|751-8^NEU#^LN||4.13|10*3/uL|1.80-6.30|~N|||F
# OBX|14|NM|731-0^LYM#^LN||1.89|10*3/uL|1.10-3.20|~N|||F
# OBX|15|NM|742-7^MON#^LN||0.47|10*3/uL|0.10-0.60|~N|||F
# OBX|16|NM|711-2^EOS#^LN||0.14|10*3/uL|0.02-0.52|~N|||F
# OBX|17|NM|704-7^BAS#^LN||0.04|10*3/uL|0.00-0.06|~N|||F
# OBX|18|NM|26477-0^*ALY#^LN||0.03|10*3/uL|0.00-0.20|~N|||F
# OBX|19|NM|13046-8^*ALY%^LN||0.4|%|0.0-2.0|~N|||F
# OBX|20|NM|11001^*LIC#^99MRC||0.02|10*3/uL|0.00-0.20|~N|||F
# OBX|21|NM|11002^*LIC%^99MRC||0.3|%|0.0-2.5|~N|||F
# OBX|22|NM|11009^*NRBC#^99MRC||0.000|10*3/uL|0.000-9999.999|~N|||F
# OBX|23|NM|11010^*NRBC%^99MRC||0.00|%|0.00-9999.99|~N|||F
# OBX|24|NM|789-8^RBC^LN||4.03|10*6/uL|3.80-5.80|~N|||F
# OBX|25|NM|718-7^HGB^LN||10.1|g/dL|11.5-17.5|L~A|||F
# OBX|26|NM|4544-3^HCT^LN||31.0|%|35.0-50.0|L~A|||F
# OBX|27|NM|787-2^MCV^LN||76.9|fL|82.0-100.0|L~A|||F
# OBX|28|NM|785-6^MCH^LN||24.9|pg|27.0-34.0|L~A|||F
# OBX|29|NM|786-4^MCHC^LN||32.4|g/dL|31.6-35.4|~N|||F
# OBX|30|NM|788-0^RDW-CV^LN||13.3|%|11.0-16.0|~N|||F
# OBX|31|NM|21000-5^RDW-SD^LN||42.2|fL|35.0-56.0|~N|||F
# OBX|32|NM|11092^*Mentzr^LN||19.05|||~N|||F
# OBX|33|NM|11093^*RDWI^LN||254.07|||~N|||F
# OBX|34|NM|777-3^PLT^LN||270|10*3/uL|125-350|~N|||F
# OBX|35|NM|32623-1^MPV^LN||9.7|fL|6.5-12.0|~N|||F
# OBX|36|NM|32207-3^PDW-SD^LN||13.1|fL|9.0-17.0|~N|||F
# OBX|37|NM|11090^PDW-CV^LN||16.1|%|10.0-17.9|~N|||F
# OBX|38|NM|11003^PCT^99MRC||0.264|%|0.108-0.282|~N|||F
# OBX|39|NM|48386-7^P-LCR^LN||35.7|%|11.0-45.0|~N|||F
# OBX|40|NM|34167-7^P-LCC^LN||96|10*3/uL|30-90|H~A|||F
# OBX|41|ED|12003^WBC Histogram. BMP^99MRC||^Image^PNG^Base64^iVBORw0KGgoAAAANSUhEUgAAAJwAAABvCAIAAACW3D6tAAAAA3NCSVQICAjb4U/gAAAACXBIWXMAAAsTAAALEwEAmpwYAAAEGElEQVR4nO3dT2gTaRzG8V+WHlLo4S1USMCCES8JeGjZQmdYDw7kkCkK6smKF70WL552KXtY6i7sGgU1u6eyoATBo5AIFqeHQsdDaQ6CEfbQwxYiWMjACs6h8O5hpBvj9F/+zCTPPp9DaZKSTvrN753MpKUJrbUQlm/i3gDqPUYFxKiAGBUQowJiVECMCohRATEqIEYFxKiA2qNem7/mrDjB58Xfirlsbu8m0zCdFSc9mU5Ppk9nTk9PTZf+KAU3+b6/cGshPZkePzE+PTNd26hFs/UUqj1qLptzVj9HLT8rJ8eS7mtXRN5vv9/a3ho/MT6aHK2/qW/WNstPyks/LwX95i7OicjWX1vND83FHxatvOXteNE+EPrPSNtl67x1+/vbIuLteLIrN2/crFQrxqzhrDpz+bnga5RSwcdcNtdoNGRD3tbfvnr5Krj18qXL/kff3/UjfBT0hfaoxqxRf1eXXam+qFp5yy7YV65eWfppyVl17IItIs2d5sKtBRFpbDeSI0m7YC//uWwaZuudzF+fj+wB0Ne+eqE0IuaM6W64lRcVu2BnzmS8Hc/zPGfNsfKWiCSTSXPGNGdM85xZr9erK1UO5aBpn1QRsfLW+tq667rlx+XgYvlpOTWRClbd0bHRvUFUSpUelhZ/XCzeK7bew51f7ljnLOM7o//bTyFCDmnsvL38eDl7NhsUtwt26UEpGNMv7Iq75mZOZYxZQ42p4v3PXWsbtbu/3k2dTPV3w+kAOoyaUI9+fxR8/umfTzIi6+661nqztikiSik1oZRS9gW7+aGptW783TBmjcypzNS3U6mTqcrzSujdUjQSune/o+R5nv/R54zGrpdRaUDwNCEgRgXEqIDaj1MTifC9bCKR6Mn34y48AiEnH/bTfY9ePTPoYJEuv1prdo0A96mAGBUQowJiVECMCohRATEqIEYFxKiAGBUQowI6UtT93rrpAE//RoCTCohRATEqIEYFxKiAGBUQowJiVECMCohRATEqIEYFxKiAGBUQowJiVECMCiiGqPzlh37jpAJiVECMCohRATEqIEYFxKiAGBXQ4VF7+DcXFA1OKiBGBRRPVJ7+7StOKiBGBcSogBgVEKMCYlRAjAootqg8VO0fTiogRgV0jP920VetSzHfFOpSnFGD3erex73r+WZfl2JefkNfLgVX8mVUx+JffkOHMriSI9uZQyY13h8rD3s6w1e/gAY9Koe1A4MeVdj1+IYgKh3XcETlQc6xDEdUEdFacx0+oqGJGuDIHsVBUQfz2J8je6j4zyh1prXrAD7z4jVky2+rYGTj3opB1L7AclmLXffP1Cj2mv3YN/+f7/NQQ7z80n4YFdAgHrRQlzipgBgVEKMCYlRAjAqIUQExKiBGBcSogBgVEKMC+hechOtn27S7pQAAAABJRU5ErkJggg==||||||F
# OBX|42|NM|12051^RBC Histogram. Left Line^99MRC||25||||||F
# OBX|43|NM|12052^RBC Histogram. Right Line^99MRC||233||||||F
# OBX|44|ED|12053^RBC Histogram. BMP^99MRC||^Image^PNG^Base64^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||||||F
# OBX|45|NM|12101^PLT Histogram. Left Line^99MRC||4||||||F
# OBX|46|NM|12102^PLT Histogram. Right Line^99MRC||50||||||F
# OBX|47|ED|12103^PLT Histogram. BMP^99MRC||^Image^PNG^Base64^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||||||F
# OBX|48|ED|12153^WBC DIFF Scattergram. HS-MS BMP^99MRC||^Image^PNG^Base64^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||||||F
# OBX|49|ED|12152^WBC DIFF Scattergram. LS-HS BMP^99MRC||^Image^PNG^Base64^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||||||F
# OBX|50|ED|12151^WBC DIFF Scattergram. LS-MS BMP^99MRC||^Image^PNG^Base64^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||||||F
# OBX|51|ED|12154^BASO Scattergram. LS-MS BMP^99MRC||^Image^PNG^Base64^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||||||F
# 
# """


# ========= CODE ===========




from datetime import datetime



def safe_get(lst, idx):
    """Helper to get list item safely without crashing."""
    return lst[idx] if idx < len(lst) else ""


def parse_hl7_date(dateStr):
    """Converts HL7 date string (YYYYMMDDHHMMSS) to DD-MM-YYYY HH:MM AP"""
    if not dateStr or len(dateStr) < 8:
        return ""
    try:
        # HL7 format is usually YYYYMMDDHHMMSS...
        # We slice the first 14 chars and pad with zeros if seconds/minutes are missing
        clean_str = dateStr[:14].ljust(14, '0') 
        # FIXED: Added %S to handle the full 14-character string
        dt = datetime.strptime(clean_str, "%Y%m%d%H%M%S")
        # FIXED: Standardized output to match PySide6 QDateTimeEdit format expectation
        return dt.strftime("%d-%m-%Y %I:%M %p")
    except ValueError:
        return dateStr
    


def normalize_results(results):
    normalized = {}
    for item in results:
        key = item["test"]
        if not key:
            continue
        normalized[key] = {
            "value": item["value"],
            "unit": item["unit"],
            "range": item["range"],
            "flag": item["flag"],
            "type": item.get("type", "NM")
        }
    return normalized

def build_section(data, params):
    section = {}
    for p in params:
        default_obj = {"value": "", "unit": "", "range": "", "flag": ""}
        section[p] = data.get(p, default_obj)
    return section

def parse_hl7_data(raw_data):
    segments = raw_data.strip().splitlines()
    pidID = ""
    obrID = ""


    parsed_data = {
        "patientName": "Unknown",
        "patientID": "",  # <--- Placeholder for ID
        "results": [],
        "images" : {}, #dictionary to store images data separatly

        "regDate": "",
        "sampleTestDate" : "",
        "reportPrintDate" : "",
        "sampleType" : "Whole Blood"
    }
     # FIXED: Standardized default datetime generation
    parsed_data["regDate"] = datetime.now().strftime("%d-%m-%Y %I:%M %p")

    # for i, seg in enumerate(segments[:5]):
    #     print(i, repr(seg))


    for segment in segments:
        if not segment.strip(): continue

        fields = segment.split("|")
        segment_id = fields[0]
        if segment_id == "MSH":
            mshDate = safe_get(fields, 6)
            parsed_data["reportPrintDate"] = parse_hl7_date(mshDate)

        elif segment_id == "PID":
            # --- 1. EXTRACT PATIENT NAME ---
            name_field = safe_get(fields, 5)
            parts = [p.strip() for p in name_field.split("^") if p.strip()]
            parsed_data["patientName"] = " ".join(parts)

            # --- 2. EXTRACT PATIENT ID (PID) ---
            # Standard HL7 puts the ID at index 3. 
            # Sometimes index 2 is used as an alternative ID.
            pid_val = safe_get(fields, 3).strip()
            if not pid_val:
                pid_val = safe_get(fields, 2).strip() # Fallback if index 3 is empty
            pidID = pid_val.split("^")[0]
            # Clean up caret symbols if they exist (e.g., 123^4^5 -> 123)
            # parsed_data["patientID"] = pid_val.split("^")[0]

        elif segment_id == "OBR":
            #filler order number (Index 3) first
            obrVal3 = safe_get(fields, 3).strip()
            obrVal2 = safe_get(fields, 2).strip()

            obrdate = safe_get(fields, 7)
            parsed_data["sampleTestDate"] = parse_hl7_date(obrdate)
            
            if parsed_data["sampleTestDate"]:
                parsed_data["regDate"] = parsed_data["sampleTestDate"]
            else:
                pass

            if obrVal3:
                obrID = obrVal3.split("^")[0]
            elif obrVal2:
                obrID = obrVal2.split("^")[0] 

        elif segment_id == "OBX":
            value_type = safe_get(fields, 2)
            test_id_full = safe_get(fields, 3)
            value = safe_get(fields, 5)
            unit = safe_get(fields, 6)
            ref_range = safe_get(fields, 7)
            flag = safe_get(fields, 8)

            id_parts = (test_id_full.split("^") + ["", "", ""])[:3]
            code, name, system = id_parts

            if value_type == "ED":
                components = value.split("^")
                if len(components) >= 5 and components[3] == "Base64" :
                    base64Data = components[4]
                    parsed_data["images"][name] = base64Data
                    value = "[Image Captured]" # Placeholder for text display
                else:
                    value = "[Invalid Image Data]"

            parsed_data["results"].append({
                "test": name, 
                "value": value,
                "unit": unit,
                "range": ref_range,
                "flag": flag
            })

    if obrID:
        parsed_data["patientID"] = obrID
    elif pidID:
        parsed_data["patientID"] = pidID
    else:
        parsed_data["patientID"] = "Unknown"

    # --- CONSTRUCT FINAL MODEL ---
    normalized = normalize_results(parsed_data["results"])

    wbc_params = ["WBC", "NEU%", "LYM%", "MON%", "EOS%", "BAS%"]
    wbc_abs_params = ["NEU#", "LYM#", "MON#", "EOS#", "BAS#", "ALY#", "LIC#", "NRBC#"]
    wbc_per_extra = ["ALY%", "LIC%", "NRBC%"]
    rbc_params = ["RBC", "HGB", "HCT", "MCV", "MCH", "MCHC", "RDW-CV", "RDW-SD"]
    plt_params = ["PLT", "MPV", "PDW-CV", "PDW-SD", "PCT", "P-LCR", "P-LCC"]

    # Extract Age
    age_obj = normalized.get("Age", {"value": "", "unit": ""})
    final_age_string = f"{age_obj['value']} {age_obj['unit']}".strip()

    final_model = {
        "PATIENT": parsed_data["patientName"],
        "PATIENT_ID": parsed_data["patientID"], # <--- NEW FIELD
        "AGE": final_age_string,

        "REG_DATE": parsed_data["regDate"],
        "SAMPLE_DATE": parsed_data["sampleTestDate"],
        "REPORT_DATE": parsed_data["reportPrintDate"],
        "SAMPLE_TYPE": parsed_data["sampleType"],

        "WBC": build_section(normalized, wbc_params),
        "WBC_ABSOLUTE": build_section(normalized, wbc_abs_params),
        "WBC_EXTRA": build_section(normalized, wbc_per_extra),
        "RBC": build_section(normalized, rbc_params),
        "PLATELET": build_section(normalized, plt_params),
        "IMAGES" : parsed_data["images"] #pass the images dictionary
    }
    # print("====================")
    # print(final_model)
    # print("====================")
    # print(final_model.keys()) 
    return final_model
# print("no syntax")
# model = parse_hl7_data(raw_data)
# print(model)
