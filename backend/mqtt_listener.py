# The one getting the data from the ESP32
import json
import paho.mqtt.client as mqtt
from validator import validate_reading
from database import init_db, save_reading, save_alert, recent_alert_exists
from alerts import check_reading

import os

BROKER = os.getenv("MQTT_BROKER", "localhost")
PORT = int(os.getenv("MQTT_PORT", "1883"))
PREFIX = os.getenv("MQTT_TOPIC_PREFIX", "forestguard")
TOPIC = f"{PREFIX}/+/+/readings"

def on_connect(client, userdata, flags, reason_code, properties):
    print("Connected, code:", reason_code)
    client.subscribe(TOPIC)

def on_message(client, userdata, msg):
    text = msg.payload.decode()

    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        print("Bad message, not JSON:", text)
        return

    ok, reason = validate_reading(data)
    if not ok:
        print("REJECTED:", reason)
        return

    zone = msg.topic.split("/")[1]
    reading_id = save_reading(zone, data)
    print(f"ACCEPTED and SAVED as reading #{reading_id} (zone {zone})")
    for alert_type, severity, message in check_reading(data):
        if recent_alert_exists(data["node_id"], alert_type):
            continue
        save_alert(reading_id, zone, data["node_id"], alert_type, severity, message)
        print(f"ALERT [{severity}] {alert_type}: {message}")
init_db()
client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.on_connect = on_connect
client.on_message = on_message
client.connect(BROKER, PORT)
client.loop_forever()