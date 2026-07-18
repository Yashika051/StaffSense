import os
import joblib
import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder


# Load data
df = pd.read_csv("data/hospital_census.csv")

df["date"] = pd.to_datetime(df["date"])

# Sort chronologically within each ward and shift
df = df.sort_values(["ward", "shift", "date"])


# Create forecasting features
df["month"] = df["date"].dt.month
df["day_of_month"] = df["date"].dt.day

# Patient count from the previous equivalent shift
df["previous_patient_count"] = (
    df.groupby(["ward", "shift"])["patient_count"]
    .shift(1)
)

# Average patient count across the previous seven days
df["rolling_7_day_average"] = (
    df.groupby(["ward", "shift"])["patient_count"]
    .transform(
        lambda values: values.shift(1).rolling(7).mean()
    )
)

# Remove rows without sufficient historical data
df = df.dropna().reset_index(drop=True)


features = [
    "ward",
    "shift",
    "day_of_week",
    "is_weekend",
    "month",
    "day_of_month",
    "acuity_score",
    "previous_patient_count",
    "rolling_7_day_average"
]

target = "patient_count"

X = df[features]
y = df[target]


# Use earlier dates for training and latest dates for testing
split_date = df["date"].quantile(0.80)

train_mask = df["date"] <= split_date
test_mask = df["date"] > split_date

X_train = X[train_mask]
X_test = X[test_mask]

y_train = y[train_mask]
y_test = y[test_mask]


categorical_features = [
    "ward",
    "shift",
    "day_of_week"
]

numerical_features = [
    "is_weekend",
    "month",
    "day_of_month",
    "acuity_score",
    "previous_patient_count",
    "rolling_7_day_average"
]


preprocessor = ColumnTransformer(
    transformers=[
        (
            "categorical",
            OneHotEncoder(handle_unknown="ignore"),
            categorical_features
        ),
        (
            "numerical",
            "passthrough",
            numerical_features
        )
    ]
)


model = Pipeline(
    steps=[
        ("preprocessor", preprocessor),
        (
            "regressor",
            GradientBoostingRegressor(
                n_estimators=150,
                learning_rate=0.05,
                max_depth=3,
                random_state=42
            )
        )
    ]
)


# Train model
model.fit(X_train, y_train)

# Test predictions
predictions = model.predict(X_test)

mae = mean_absolute_error(y_test, predictions)
r2 = r2_score(y_test, predictions)


# Save model
os.makedirs("models", exist_ok=True)

joblib.dump(
    model,
    "models/patient_demand_model.pkl"
)


# Save test predictions for later dashboard use
results = df.loc[test_mask, ["date", "ward", "shift", "patient_count"]].copy()

results["predicted_patient_count"] = predictions.round(1)
results["absolute_error"] = (
    results["patient_count"] -
    results["predicted_patient_count"]
).abs()

results.to_csv(
    "data/forecast_results.csv",
    index=False
)


print("Model trained successfully")
print("Training rows:", len(X_train))
print("Testing rows:", len(X_test))
print("Mean Absolute Error:", round(mae, 2))
print("R² score:", round(r2, 2))

print("\nForecast sample:")
print(results.head(10))