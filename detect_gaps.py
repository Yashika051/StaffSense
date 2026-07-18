import math
import pandas as pd


# Load forecast results
forecast_df = pd.read_csv("data/forecast_results.csv")

# Staffing rules:
# number of patients one nurse can handle in each ward
patient_to_nurse_ratio = {
    "Emergency": 4,
    "ICU": 2,
    "General": 6,
    "Maternity": 4
}

# Simulated scheduled nurses per ward and shift
scheduled_staff = {
    "Emergency": 10,
    "ICU": 6,
    "General": 8,
    "Maternity": 5
}


def calculate_required_staff(row):
    ratio = patient_to_nurse_ratio[row["ward"]]

    return math.ceil(
        row["predicted_patient_count"] / ratio
    )


forecast_df["required_staff"] = forecast_df.apply(
    calculate_required_staff,
    axis=1
)

forecast_df["scheduled_staff"] = forecast_df["ward"].map(
    scheduled_staff
)

forecast_df["staffing_gap"] = (
    forecast_df["required_staff"]
    - forecast_df["scheduled_staff"]
)

forecast_df["staffing_status"] = forecast_df[
    "staffing_gap"
].apply(
    lambda gap: "Shortage" if gap > 0 else "Sufficient"
)

gap_df = forecast_df[
    forecast_df["staffing_gap"] > 0
].copy()

gap_df.to_csv(
    "data/staffing_gaps.csv",
    index=False
)

print("Staffing gap detection complete")
print("Total forecasts checked:", len(forecast_df))
print("Total shortages detected:", len(gap_df))

print("\nStaffing shortages:")
print(
    gap_df[
        [
            "date",
            "ward",
            "shift",
            "predicted_patient_count",
            "required_staff",
            "scheduled_staff",
            "staffing_gap"
        ]
    ].head(15)
)