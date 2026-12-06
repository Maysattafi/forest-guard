SMOKE_THRESHOLD = 1500


def check_reading(data):
    alerts = []

    if data["flame"] == 1:
        alerts.append(("flame", "critical", "Flame detected"))

    if data["smoke"] >= SMOKE_THRESHOLD:
        alerts.append(
            ("smoke", "high", f"Smoke level {data['smoke']} is above {SMOKE_THRESHOLD}")
        )

    return alerts