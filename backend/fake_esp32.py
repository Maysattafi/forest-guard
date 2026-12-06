import json
import os
from paho.mqtt import publish

BROKER = os.getenv("MQTT_BROKER", "localhost")
PORT = int(os.getenv("MQTT_PORT", "1883"))
PREFIX = os.getenv("MQTT_TOPIC_PREFIX", "forestguard")

good = {
    "node_id": "node1",
    "temperature": 27.5,
    "humidity": 60.2,
    "smoke": 120,
    "flame": 0,
    "battery": 87,
}

missing_smoke = {k: v for k, v in good.items() if k != "smoke"}
too_hot = {**good, "temperature": 9999}
fire = {**good, "temperature": 60, "smoke": 3000, "flame": 1}

for reading in [good, missing_smoke, too_hot, fire]:
    publish.single(
        f"{PREFIX}/zoneA/node1/readings",
        json.dumps(reading),
        hostname=BROKER,
        port=PORT,
    )
    print("Sent:", reading)