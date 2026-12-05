from alert_schema import Alert


alert = Alert(
    detector_name="CombinationShiftDetector",
    alert_type="combination_shift",
    summary="An unusual increase in a substance combination was detected.",
    region="TX",
    substance="Fentanyl + Cocaine",
    evidence=[
        {
            "description": "Combination frequency increased compared with baseline."
        }
    ],
    metrics={
        "current_count": 25,
        "baseline_mean": 8.4,
        "threshold": 11.4,
    },
    source_mode="synthetic",
    data_limitations=[
        "Evaluated using synthetic data.",
        "Overlapping detection windows may produce repeated signals."
    ],
)


print("Alert object:")
print(alert)

print("\nAlert dictionary:")
print(alert.to_dict())

print("\nAlert ID:")
print(alert.alert_id)

print("\nStatus:")
print(alert.status)

print("\nTest completed successfully!")