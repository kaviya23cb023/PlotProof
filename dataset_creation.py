import pandas as pd
import random
from datetime import datetime

# Configuration
file_path = r'C:\My files\Niral thiruvizha\plotproof\land_data.csv'
villages = ['Rajapalayam', 'Madurai', 'Salem', 'Virudhunagar', 'Tirunelveli', 'Coimbatore', 'Trichy', 'Erode', 'Thanjavur', 'Kanchipuram', 'Vellore', 'Theni', 'Dindigul', 'Tuticorin', 'Karur', 'Namakkal', 'Sivakasi', 'Nagapattinam', 'Hosur', 'Pollachi']
owners = ['Ramasamy', 'Kumar', 'Suresh', 'Anand', 'Meena', 'Lakshmi', 'Baskar', 'Prakash', 'Rajesh', 'Revathi', 'Mani', 'Selvam', 'Kamala', 'Ganesh', 'Deepa', 'Arun', 'Nandhini', 'Vijay', 'Santhosh', 'Uma']
case_types = [
    ('No Case', 'None', 'Safe', 'No disputes found'),
    ('Pending', 'Ownership dispute', 'Risky', 'Active ownership litigation in district court'),
    ('Pending', 'Fraud case', 'Disputed', 'Possible fraudulent document registration'),
    ('Closed', 'Boundary issue', 'Risky', 'Previous boundary dispute record found'),
    ('Pending', 'Boundary issue', 'Disputed', 'Encroachment claim under investigation'),
    ('No Case', 'None', 'Safe', 'Clear title deed verified'),
    ('Pending', 'Ownership dispute', 'Risky', 'Inheritance conflict pending in court')
]

data = []

for i in range(100):
    village = random.choice(villages)
    survey_no = random.randint(1, 500)
    owner = random.choice(owners)
    case_info = random.choice(case_types)
    
    data.append({
        'village': village,
        'survey_no': survey_no,
        'owner_name': owner,
        'case_status': case_info[0],
        'dispute_type': case_info[1],
        'status': case_info[2],
        'reason': case_info[3],
        'last_updated': '2026-03-29'
    })

df = pd.DataFrame(data)
df.to_csv(file_path, index=False)
print(f"Successfully generated 100 rows at: {file_path}")
