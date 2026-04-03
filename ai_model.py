import pandas as pd
import os

# ================= LOAD DATA =================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
csv_path = os.path.join(BASE_DIR, "land_data.csv")

df = pd.read_csv(csv_path)

# ================= CLEAN DATA =================
df.columns = df.columns.str.strip().str.lower()

df['village_clean'] = df['village'].astype(str).str.strip().str.lower()
df['survey_no'] = df['survey_no'].astype(str).str.strip()

# ================= MAIN FUNCTION =================
def analyze_land(village, survey_no):

    village = str(village).strip().lower()
    survey_no = str(survey_no).strip()

    print("🔍 Input:", village, survey_no)

    # ================= MATCH =================
    result = df[
        (df['village_clean'] == village) &
        (df['survey_no'] == survey_no)
    ]

    print("📊 Matching rows:", len(result))

    # ================= CASE 1: FOUND =================
    if not result.empty:

        row = result.iloc[0]

        owner = row.get('owner_name', "Unknown")
        case_status = row.get('case_status', "Unknown")
        dispute_type = row.get('dispute_type', "Unknown")

        # ================= DECISION LOGIC =================
        if str(case_status).lower() == "pending":
            status = "Disputed"
            reason = "Active court case found"
            suggestions = [
                "Avoid purchasing this land",
                "Verify case details in court records",
                "Consult a legal expert immediately"
            ]

        elif str(case_status).lower() == "closed":
            status = "Risky"
            reason = "Past dispute record found"
            suggestions = [
                "Check previous case documents",
                "Verify ownership history",
                "Proceed with caution before buying"
            ]

        else:
            status = "Safe"
            reason = "No disputes found"
            suggestions = [
                "Land appears safe",
                "Verify documents before purchase",
                "Proceed with normal registration process"
            ]

        # ✅ RETURN FOR FOUND CASE
        return (
            status,
            0.85,
            "Rule-based",
            "85%",
            reason,
            owner,
            case_status,
            dispute_type,
            1,
            {},
            [owner],
            "Low Risk Area",
            suggestions
        )

    # ================= CASE 2: NOT FOUND =================
    else:

        return (
            "Safe",
            0.5,
            "Default",
            "50%",
            "No record found in dataset",
            "-",
            "-",
            "-",
            0,
            {},
            [],
            "Low Risk Area",
            ["No disputes found, but verify documents manually"]
        )