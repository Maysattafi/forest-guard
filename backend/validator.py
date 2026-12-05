#the validator is the one verifying that the data from the esp 32 is valid 
REQUIRED_FIELDS = ["node_id", "temperature", "humidity", "smoke", "flame", "battery"]

LIMITS = {
    "temperature": (-40, 85),
    "humidity": (0, 100),
    "smoke": (0, 4095),
    "flame": (0, 1),
    "battery": (0, 100),
}

def validate_reading(data):
    if not isinstance(data, dict):
        return False, "message is not a JSON object"

    for field in REQUIRED_FIELDS:
        if field not in data:
            return False, f"missing field: {field}"

    if not isinstance(data["node_id"], str) or data["node_id"] == "":
        return False, "node_id must be a non-empty text"

    for field, (low, high) in LIMITS.items():
        value = data[field]
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            return False, f"{field} is not a number"
        if not low <= value <= high:
            return False, f"{field} out of range: {value}"

    return True, "ok"