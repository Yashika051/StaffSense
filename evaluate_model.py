import pandas as pd
import matplotlib.pyplot as plt

results = pd.read_csv(
    "data/forecast_results.csv",
    parse_dates=["date"]
)

# Select one ward and shift for a clear chart
sample = results[
    (results["ward"] == "Emergency")
    & (results["shift"] == "Evening")
].sort_values("date")

plt.figure(figsize=(12, 6))

plt.plot(
    sample["date"],
    sample["patient_count"],
    marker="o",
    label="Actual patients"
)

plt.plot(
    sample["date"],
    sample["predicted_patient_count"],
    marker="o",
    label="Predicted patients"
)

plt.title("StaffSense: Emergency Evening Demand Forecast")
plt.xlabel("Date")
plt.ylabel("Patient Count")
plt.xticks(rotation=45)
plt.legend()
plt.tight_layout()

plt.savefig("data/forecast_chart.png")
plt.show()

print("Forecast chart created successfully")