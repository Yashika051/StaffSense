import os
import random
from datetime import datetime, timedelta

import numpy as np
import pandas as pd

np.random.seed(42)
random.seed(42)

# Create data folder
os.makedirs("data", exist_ok=True)

wards = ["Emergency", "ICU", "General", "Maternity"]
shifts = ["Morning", "Evening", "Night"]

# Typical patient demand for each ward
base_demand = {
    "Emergency": 35,
    "ICU": 14,
    "General": 45,
    "Maternity": 18
}

# Demand changes by shift
shift_multiplier = {
    "Morning": 1.00,
    "Evening": 1.15,
    "Night": 0.80
}

# -----------------------------------
# 1. Generate patient census data
# -----------------------------------

records = []

start_date = datetime.today() - timedelta(days=180)

for day_number in range(180):
    current_date = start_date + timedelta(days=day_number)

    day_of_week = current_date.strftime("%A")
    is_weekend = current_date.weekday() >= 5

    for ward in wards:
        for shift in shifts:

            demand = base_demand[ward] * shift_multiplier[shift]

            # Emergency demand rises during weekends
            if ward == "Emergency" and is_weekend:
                demand *= 1.20

            # General ward is slightly busier on weekdays
            if ward == "General" and not is_weekend:
                demand *= 1.10

            # Random hospital surge
            surge = np.random.choice(
                [0, 1],
                p=[0.94, 0.06]
            )

            if surge:
                demand *= np.random.uniform(1.25, 1.60)

            patient_count = max(
                1,
                round(np.random.normal(demand, demand * 0.12))
            )

            # Average patient severity from 1 to 5
            acuity_score = round(
                np.clip(
                    np.random.normal(
                        4.2 if ward == "ICU" else 2.7,
                        0.5
                    ),
                    1,
                    5
                ),
                2
            )

            records.append({
                "date": current_date.date(),
                "ward": ward,
                "shift": shift,
                "day_of_week": day_of_week,
                "is_weekend": int(is_weekend),
                "surge": surge,
                "patient_count": patient_count,
                "acuity_score": acuity_score
            })

census_df = pd.DataFrame(records)

census_df.to_csv(
    "data/hospital_census.csv",
    index=False
)

# -----------------------------------
# 2. Generate staff roster
# -----------------------------------

staff_records = []

skills_by_ward = {
    "Emergency": "Emergency Care",
    "ICU": "Critical Care",
    "General": "General Nursing",
    "Maternity": "Maternity Care"
}

staff_id = 1

for ward in wards:
    staff_count = 18 if ward == "General" else 12

    for _ in range(staff_count):
        weekly_hours = random.randint(20, 46)

        staff_records.append({
            "staff_id": f"STAFF-{staff_id:03d}",
            "staff_name": f"Staff Member {staff_id}",
            "primary_ward": ward,
            "skill": skills_by_ward[ward],
            "weekly_hours": weekly_hours,
            "overtime_risk": int(weekly_hours > 40),
            "consecutive_shifts": random.randint(0, 4),
            "days_since_last_call_in": random.randint(1, 45),
            "available": random.choice([1, 1, 1, 0])
        })

        staff_id += 1

staff_df = pd.DataFrame(staff_records)

staff_df.to_csv(
    "data/staff_roster.csv",
    index=False
)

print("Data generated successfully")
print("Hospital census shape:", census_df.shape)
print("Staff roster shape:", staff_df.shape)

print("\nHospital census sample:")
print(census_df.head())

print("\nStaff roster sample:")
print(staff_df.head())