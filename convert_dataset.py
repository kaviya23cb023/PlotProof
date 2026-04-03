import pandas as pd

# Load dataset
df = pd.read_csv("land_case_dataset_5000.csv")

# ---------------- CLEANING ----------------
df['Village'] = df['Village'].astype(str).str.lower().str.strip()
df['Case_Status'] = df['Case_Status'].fillna("No Case")
df['Case_Type'] = df['Case_Type'].fillna("None")

# ---------------- CREATE NEW DATAFRAME ----------------
df_new = pd.DataFrame()

df_new['village'] = df['Village']
df_new['survey_no'] = df['Survey_No']
df_new['owner_name'] = "Unknown"   # placeholder

df_new['case_status'] = df['Case_Status']
df_new['dispute_type'] = df['Case_Type']

# ---------------- SMART STATUS LOGIC ----------------
def get_status(row):

    case_status = str(row['Case_Status']).strip()
    case_type = str(row['Case_Type']).strip()

    # 🔴 HIGH RISK → DISPUTED
    if case_type in ["Illegal Occupation", "Ownership Conflict", "Property Conflict"]:
        return "Disputed"

    # 🟠 MEDIUM RISK → RISKY
    elif case_status in ["Ongoing", "Pending"]:
        return "Risky"

    # 🟡 CLOSED CASE → STILL RISKY
    elif case_status == "Closed":
        return "Risky"

    # 🟢 SAFE
    else:
        return "Safe"


df_new['status'] = df.apply(get_status, axis=1)

# ---------------- FINAL CLEANUP ----------------
df_new = df_new.dropna()
df_new = df_new.reset_index(drop=True)

# ---------------- SAVE ----------------
df_new.to_csv("land_data.csv", index=False)

print("✅ Dataset converted successfully!")
print("📊 Status Distribution:")
print(df_new['status'].value_counts())