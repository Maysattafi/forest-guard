import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="FOREST GUARD",
    layout="wide"
)
st.title("FOREST GUARD")
st.subheader("Smart Forest Fire Detection System")
st.success("Monitoring System Active")

st.write(
    "Solar-powered forest monitoring dashboard"
)

col1, col2, col3, col4 = st.columns(4)

col1.metric("Active Nodes", 4)
col2.metric("Solar Power", "3.6 W")
col3.metric("Battery", "82%")
col4.metric("Active Alerts", 1)

st.subheader("Forest Status")
st.success("Normal Monitoring")


data = {
    "Zone": ["ZONE_01", "ZONE_02", "ZONE_03"],
    "Temperature": [30, 42, 35],
    "Humidity": [55, 20, 40],
    "Smoke": [0, 1, 0],
    "Fire Risk": ["LOW", "HIGH", "MEDIUM"]
}

df = pd.DataFrame(data)

st.subheader("Sensor Monitoring")
st.dataframe(df, use_container_width=True)


data = {
    "Time": ["08:00", "10:00", "12:00", "14:00", "16:00"],
    "Solar Power": [1, 2, 3.6, 3, 1.5],
    "Battery": [40, 50, 65, 80, 85]
}
df = pd.DataFrame(data)

st.subheader("Energy Monitoring")
st.line_chart(
    df.set_index("Time")[["Solar Power"]]
)
st.line_chart(
    df.set_index("Time")[["Battery"]]
)

st.title("Alertes du système")

# Liste des alertes simulées
alertes = [
    {
        "zone": "ZONE_02",
        "message": "Risque incendie élevé",
        "niveau": "HIGH"
    },
    {
        "zone": "ZONE_01",
        "message": "Batterie faible",
        "niveau": "WARNING"
    }
]

# Affichage des alertes
for alerte in alertes:

    if alerte["niveau"] == "HIGH":
        st.error(
            f'{alerte["zone"]} — {alerte["message"]}'
        )

    elif alerte["niveau"] == "WARNING":
        st.warning(
            f'{alerte["zone"]} — {alerte["message"]}'
        )