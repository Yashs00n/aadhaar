import pandas as pd
import random
import uuid
import os
from datetime import datetime, timedelta

# Settings
NUM_CITIZENS = 500
DATA_DIR = "./mock_data"

if not os.path.exists(DATA_DIR):
    os.makedirs(DATA_DIR)

# Helpers
def generate_udid():
    return str(uuid.uuid4()).split('-')[0].upper() + str(uuid.uuid4()).split('-')[1].upper()

names = ["Aarav", "Vivaan", "Aditya", "Vihaan", "Arjun", "Sai", "Reyansh", "Ayaan", "Krishna", "Ishaan",
         "Diya", "Saanvi", "Ananya", "Aadhya", "Pari", "Anika", "Navya", "Angel", "Myra", "Sara"]
surnames = ["Kumar", "Singh", "Sharma", "Patel", "Gupta", "Mishra", "Yadav", "Das", "Reddy", "Nair"]

cities = ["Mumbai", "Delhi", "Bangalore", "Hyderabad", "Chennai", "Kolkata", "Pune", "Ahmedabad"]
states = ["Maharashtra", "Delhi", "Karnataka", "Telangana", "Tamil Nadu", "West Bengal", "Maharashtra", "Gujarat"]

# 1. Generate Central Identity Registry (The "One ID")
data_citizens = []
for _ in range(NUM_CITIZENS):
    uid = generate_udid()
    name = f"{random.choice(names)} {random.choice(surnames)}"
    age = random.randint(18, 70)
    city_idx = random.randint(0, len(cities)-1)
    
    data_citizens.append({
        "Unified_ID": uid,
        "Name": name,
        "Age": age,
        "Gender": random.choice(["Male", "Female"]),
        "Phone": f"9{random.randint(100000000, 999999999)}",
        "City": cities[city_idx],
        "State": states[city_idx],
        "Is_Verified": True
    })

df_citizens = pd.DataFrame(data_citizens)
df_citizens.to_csv(f"{DATA_DIR}/unified_citizens.csv", index=False)
print(f"Generated {NUM_CITIZENS} citizens.")

# 2. Generate Linked Bank Data
banks = ["HDFC Bank", "SBI", "ICICI Bank", "Axis Bank"]
data_bank = []
# Not everyone has a bank account (90%)
for _, row in df_citizens.sample(frac=0.9).iterrows():
    data_bank.append({
        "Unified_ID": row["Unified_ID"],
        "Bank_Name": random.choice(banks),
        "Account_Number": f"{random.randint(1000,9999)}-{random.randint(100000,999999)}",
        "Balance": random.randint(1000, 500000),
        "Last_Transaction": (datetime.now() - timedelta(days=random.randint(0, 30))).strftime("%Y-%m-%d")
    })
pd.DataFrame(data_bank).to_csv(f"{DATA_DIR}/unified_bank.csv", index=False)

# 3. Generate Linked Driving License Data
# Only people > 18 (all are > 18 in this sample) and maybe 60% own vehicles
data_dl = []
for _, row in df_citizens.sample(frac=0.6).iterrows():
    data_dl.append({
        "Unified_ID": row["Unified_ID"],
        "DL_Number": f"DL-{random.randint(10,99)}20{random.randint(10,24)}{random.randint(1000000,9999999)}",
        "Vehicle_Class": random.choice(["MCWG", "LMV", "LMV-NT", "HGMV"]),
        "Validity": (datetime.now() + timedelta(days=random.randint(365, 3650))).strftime("%Y-%m-%d")
    })
pd.DataFrame(data_dl).to_csv(f"{DATA_DIR}/unified_dl.csv", index=False)

# 4. Generate Health Record Metadata
# 40% have a health ID history
data_health = []
for _, row in df_citizens.sample(frac=0.4).iterrows():
    data_health.append({
        "Unified_ID": row["Unified_ID"],
        "ABHA_Number": f"{random.randint(10,99)}-{random.randint(1000,9999)}-{random.randint(1000,9999)}",
        "Blood_Group": random.choice(["A+", "B+", "O+", "AB+", "O-"]),
        "Last_Checkup": (datetime.now() - timedelta(days=random.randint(0, 365))).strftime("%Y-%m-%d")
    })
pd.DataFrame(data_health).to_csv(f"{DATA_DIR}/unified_health.csv", index=False)

print("All linked datasets generated in /mock_data")
