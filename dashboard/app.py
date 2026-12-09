import time
import requests
import pandas as pd
import streamlit as st

API = "http://127.0.0.1:8000"

st.set_page_config(page_title="FOREST GUARD", layout="wide")


def get_json(path, default):
    """Call the backend and return default if anything goes wrong."""
    try:
        r = requests.get(f"{API}{path}", timeout=3)
        r.raise_for_status()
        return r.json()
    except Exception:
        return default


def fire_risk(temp, smoke, flame):
    # Adjust these thresholds to match your Wokwi sensors
    if flame or smoke > 2000 or temp > 45:
        return "HIGH"
    if smoke > 1000 or temp > 35:
        return "MEDIUM"
    return "LOW"


live = get_json("/latest", {})
history = get_json("/history", [])

# Safety checks: make sure the data has the shape we expect
if not isinstance(live, dict) or "temperature" not in live:
    live = {}
if not isinstance(history, list):
    history = []
history = [h for h in history if isinstance(h, dict) and "time" in h]

# ---------- Header ----------
st.title("FOREST GUARD")
st.subheader("Smart Forest Fire Detection System")

if live:
    st.success(f"Monitoring System Active - last update {live.get('time', '-')}")
else:
    st.warning("No live data. Start the backend and press Play in Wokwi.")

st.write("Solar-powered forest monitoring dashboard")

# ---------- Live values from Wokwi ----------
temp = live.get("temperature", 0)
hum = live.get("humidity", 0)
smoke = live.get("smoke", 0)
flame = live.get("flame", False)
risk = fire_risk(temp, smoke, flame) if live else "-"

st.subheader("Live Node: ZONE_01")
c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Temperature", f"{temp} °C" if live else "-")
c2.metric("Humidity", f"{hum} %" if live else "-")
c3.metric("Smoke", smoke if live else "-")
c4.metric("Flame", ("DETECTED" if flame else "None") if live else "-")
c5.metric("Fire Risk", risk)

# ---------- Summary (energy values are simulated) ----------
d1, d2, d3, d4 = st.columns(4)
d1.metric("Active Nodes", 1 if live else 0)
d2.metric("Solar Power (simulated)", "3.6 W")
d3.metric("Battery (simulated)", "82%")
d4.metric("Active Alerts", 1 if risk == "HIGH" else 0)

st.subheader("Forest Status")
if risk == "HIGH":
    st.error("FIRE RISK HIGH")
elif risk == "MEDIUM":
    st.warning("Elevated risk")
else:
    st.success("Normal Monitoring")

# ---------- Sensor table ----------
rows = []
if live:
    rows.append({
        "Zone": "ZONE_01 (live)",
        "Temperature": temp,
        "Humidity": hum,
        "Smoke": smoke,
        "Flame": flame,
        "Fire Risk": risk,
    })
rows.append({
    "Zone": "ZONE_02 (simulated)",
    "Temperature": 42,
    "Humidity": 20,
    "Smoke": 2500,
    "Flame": False,
    "Fire Risk": "HIGH",
})
rows.append({
    "Zone": "ZONE_03 (simulated)",
    "Temperature": 35,
    "Humidity": 40,
    "Smoke": 300,
    "Flame": False,
    "Fire Risk": "MEDIUM",
})

st.subheader("Sensor Monitoring")
st.dataframe(pd.DataFrame(rows), width="stretch")

# ---------- Live charts ----------
if history:
    hdf = pd.DataFrame(history).set_index("time")
    st.subheader("Live Sensor History")
    g1, g2 = st.columns(2)
    g1.line_chart(hdf[["temperature", "humidity"]])
    g2.line_chart(hdf[["smoke"]])

# ---------- Energy charts (simulated) ----------
energy = pd.DataFrame({
    "Time": ["08:00", "10:00", "12:00", "14:00", "16:00"],
    "Solar Power": [1, 2, 3.6, 3, 1.5],
    "Battery": [40, 50, 65, 80, 85],
}).set_index("Time")

st.subheader("Energy Monitoring (simulated)")
e1, e2 = st.columns(2)
e1.line_chart(energy[["Solar Power"]])
e2.line_chart(energy[["Battery"]])

# ---------- Alerts ----------
st.title("Alertes du système")

alertes = []
if live:
    if flame:
        alertes.append(("HIGH", "ZONE_01 — Flamme détectée"))
    if smoke > 2000:
        alertes.append(("HIGH", "ZONE_01 — Niveau de fumée élevé"))
    if temp > 45:
        alertes.append(("HIGH", "ZONE_01 — Température très élevée"))
    elif temp > 35:
        alertes.append(("WARNING", "ZONE_01 — Température élevée"))

if not alertes:
    st.info("Aucune alerte pour le moment")

for niveau, message in alertes:
    if niveau == "HIGH":
        st.error(message)
    else:
        st.warning(message)

# ---------- Auto refresh ----------
time.sleep(3)
st.rerun()