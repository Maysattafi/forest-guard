import json
from fastapi import FastAPI
import paho.mqtt.client as mqtt

BROKER = "broker.hivemq.com"
TOPIC = "forestguard/saif/forest_guard_01/telemetry"

app = FastAPI()
latest = {}

def on_connect(client, userdata, flags, rc, properties=None):
    print("MQTT connected")
    client.subscribe(TOPIC)

def on_message(client, userdata, msg):
    try:
        latest.update(json.loads(msg.payload.decode()))
        print("Received:", latest)
    except Exception as e:
        print("Bad message:", e)

@app.on_event("startup")
def start_mqtt():
    try:
        client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    except AttributeError:
        client = mqtt.Client()
    client.on_connect = on_connect
    client.on_message = on_message
    client.connect(BROKER, 1883)
    client.loop_start()

@app.get("/latest")
def get_latest():
    return latest