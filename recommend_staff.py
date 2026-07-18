import pandas as pd


gaps_df = pd.read_csv(
    "data/staffing_gaps.csv",
    parse_dates=["date"]
)

staff_df = pd.read_csv("data/staff_roster.csv")


# Dynamic workload values
staff_df["current_weekly_hours"] = staff_df["weekly_hours"]
staff_df["current_consecutive_shifts"] = staff_df["consecutive_shifts"]
staff_df["current_days_since_call"] = staff_df[
    "days_since_last_call_in"
]


shift_order = {
    "Morning": 1,
    "Evening": 2,
    "Night": 3
}

gaps_df["shift_order"] = gaps_df["shift"].map(shift_order)

gaps_df = gaps_df.sort_values(
    ["date", "shift_order", "ward"]
).reset_index(drop=True)


def calculate_staff_score(staff):
    score = 40
    reasons = ["matching ward skill"]

    # Prefer lower weekly workload
    workload_score = max(
        0,
        40 - staff["current_weekly_hours"]
    )

    score += workload_score

    if staff["current_weekly_hours"] <= 32:
        reasons.append("low weekly workload")
    elif staff["current_weekly_hours"] <= 40:
        reasons.append("manageable workload")

    # Prefer employees who have not been called recently
    call_in_score = min(
        staff["current_days_since_call"],
        30
    )

    score += call_in_score

    if staff["current_days_since_call"] >= 20:
        reasons.append("not recently called in")

    # Fatigue penalty
    fatigue_penalty = (
        staff["current_consecutive_shifts"] * 7
    )

    score -= fatigue_penalty

    if staff["current_consecutive_shifts"] >= 3:
        reasons.append("fatigue risk")

    # Check whether this extra shift creates overtime
    if staff["current_weekly_hours"] + 8 > 40:
        score -= 25
        reasons.append("overtime risk")

    return round(score, 2), ", ".join(reasons)


recommendation_records = []
unfilled_records = []

current_date = None
current_week = None
selected_today = set()


for _, gap in gaps_df.iterrows():

    gap_date = gap["date"]
    gap_week = gap_date.isocalendar().week

    # Move to a new date
    if current_date is None or gap_date != current_date:

        if current_date is not None:
            days_passed = max(
                1,
                (gap_date - current_date).days
            )

            staff_df["current_days_since_call"] += days_passed

            staff_df["current_consecutive_shifts"] = (
                staff_df["current_consecutive_shifts"]
                - days_passed
            ).clip(lower=0)

        selected_today = set()
        current_date = gap_date

    # Start a new working week
    if current_week is None or gap_week != current_week:
        staff_df["current_weekly_hours"] = staff_df["weekly_hours"]
        current_week = gap_week

    eligible_staff = staff_df[
        (staff_df["primary_ward"] == gap["ward"])
        & (staff_df["available"] == 1)
        & (~staff_df["staff_id"].isin(selected_today))
        & (staff_df["current_consecutive_shifts"] < 5)
    ].copy()

    if not eligible_staff.empty:

        eligible_staff[
            ["recommendation_score", "reason"]
        ] = eligible_staff.apply(
            lambda staff: pd.Series(
                calculate_staff_score(staff)
            ),
            axis=1
        )

        eligible_staff = eligible_staff.sort_values(
            "recommendation_score",
            ascending=False
        )

    number_required = int(gap["staffing_gap"])

    selected_staff = eligible_staff.head(number_required)

    for rank, (_, staff) in enumerate(
        selected_staff.iterrows(),
        start=1
    ):

        recommendation_records.append({
            "date": gap_date.date(),
            "ward": gap["ward"],
            "shift": gap["shift"],
            "staffing_gap": number_required,
            "recommendation_rank": rank,
            "staff_id": staff["staff_id"],
            "staff_name": staff["staff_name"],
            "weekly_hours_before":
                staff["current_weekly_hours"],
            "consecutive_shifts_before":
                staff["current_consecutive_shifts"],
            "days_since_last_call_in":
                staff["current_days_since_call"],
            "recommendation_score":
                staff["recommendation_score"],
            "reason": staff["reason"]
        })

        staff_index = staff_df[
            staff_df["staff_id"] == staff["staff_id"]
        ].index[0]

        # Update workload after assignment
        staff_df.loc[
            staff_index,
            "current_weekly_hours"
        ] += 8

        staff_df.loc[
            staff_index,
            "current_consecutive_shifts"
        ] += 1

        staff_df.loc[
            staff_index,
            "current_days_since_call"
        ] = 0

        selected_today.add(staff["staff_id"])

    unfilled_count = number_required - len(selected_staff)

    if unfilled_count > 0:
        unfilled_records.append({
            "date": gap_date.date(),
            "ward": gap["ward"],
            "shift": gap["shift"],
            "required_extra_staff": number_required,
            "recommended_staff": len(selected_staff),
            "unfilled_positions": unfilled_count
        })


recommendations_df = pd.DataFrame(recommendation_records)
unfilled_df = pd.DataFrame(unfilled_records)


recommendations_df.to_csv(
    "data/staff_recommendations.csv",
    index=False
)

unfilled_df.to_csv(
    "data/unfilled_staffing_gaps.csv",
    index=False
)


print("Dynamic staff recommendations generated")
print("Total recommended assignments:", len(recommendations_df))
print("Unfilled shortage cases:", len(unfilled_df))

print("\nRecommendation sample:")

print(
    recommendations_df[
        [
            "date",
            "ward",
            "shift",
            "staff_name",
            "weekly_hours_before",
            "recommendation_score",
            "reason"
        ]
    ].head(15)
)