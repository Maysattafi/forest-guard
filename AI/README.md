# 🔥 FOREST GUARD
### Smart IoT-Based Forest Fire Detection and Prevention System

Forest fires spread fast, and intervening after the fire is visible is often too late.
**FOREST GUARD** monitors environmental conditions in the forest and predicts the **risk of fire** early, so alerts can be raised before the situation gets out of control.

| Component | Role |
|---|---|
| **IoT** | ESP32 + sensors (solar powered) measure the forest environment |
| **Machine Learning** | A model learns from historical data to predict fire risk |
| **Dashboard** | Displays measurements, predictions and alerts |

---

## 1. Architecture

```
FOREST ENVIRONMENT
        │
        ▼
1. IoT LAYER ─────────── ESP32 + environmental sensors + solar energy
        │                 (temperature, humidity, wind, rain, smoke ...)
        ▼
2. COMMUNICATION LAYER ─ Wi-Fi / MQTT
        │
        ▼
3. AI / ML LAYER ─────── Dataset → EDA → Preprocessing → Training → Prediction
        │
        ▼
4. APPLICATION LAYER ─── Dashboard + Alerts + Fire risk visualization
```

## 2. Team

| Member | Domain |
|---|---|
| Siwar | AI / Machine Learning / Data Science |
| Saif | IoT / Hardware |
| Mays | IoT / System |
| Isra | IoT / System |

---

## 3. The AI / ML part

**Question answered by the model:**
> Given the environmental conditions, can we predict whether there is a risk of forest fire?

It is a **binary classification** problem: `fire` (1) vs `not fire` (0).

### Dataset
[Algerian Forest Fires Dataset](https://archive.ics.uci.edu/) (UCI Machine Learning Repository): about 244 daily observations from two regions of Algeria (Bejaia and Sidi Bel-abbes), June to September 2012.

| Feature | Description | Measured by IoT sensors? |
|---|---|---|
| Temperature | Air temperature | ✅ |
| RH | Relative humidity | ✅ |
| Ws | Wind speed | ✅ |
| Rain | Rainfall | ✅ |
| FFMC, DMC, DC, ISI, BUI, FWI | Fire Weather Index system codes (computed from weather) | ❌ |
| Classes | **Target**: fire / not fire | — |

### Two scenarios
- **Scenario A (all features)**: benchmark, upper bound of performance. The FWI-system indices are computed from the weather and are strongly linked to the target.
- **Scenario B (sensor features)**: `Temperature, RH, Ws, Rain`. This is the **deployable** model, since these are the values the ESP32 can really measure.

### Pipeline
1. **Dataset collection**
2. **EDA** (missing values, duplicates, outliers, distributions, correlations)
3. **Preprocessing** (parsing, cleaning, feature selection, stratified train/test split, scaling inside a Pipeline)
4. **Model training**: Logistic Regression, Decision Tree, Random Forest, XGBoost (5-fold × 3 repeated stratified cross-validation)
5. **Evaluation**: Accuracy, Precision, Recall, F1-score, Confusion Matrix, ROC-AUC
6. **Model selection & saving** → `models/forest_fire_model.pkl`
7. **Integration** with the IoT system and dashboard through `src/predict.py`

### How the best model is chosen
The highest accuracy is **not** necessarily the best model. Missing a real fire (**False Negative**) is the most dangerous error, so models are ranked by:

1. **Recall**: how many real fires are detected
2. **F1-score**: balance between Precision and Recall
3. **Confusion Matrix**: where the errors are

The decision **threshold** is also tuned on out-of-fold predictions of the training set (never on the test set) to keep Recall ≥ 0.95 with the best possible Precision.

### Results

> Fill in after running `03_Model_Training.ipynb`.

| Scenario | Best model | Recall | F1 | ROC-AUC |
|---|---|---|---|---|
| A (all features) | | | | |
| B (sensor features) | | | | |

Final model: **…**, threshold: **…**, False Negatives on test: **…**

---

## 4. Project structure

```
FOREST_GUARD/
│
├── Data/
│   ├── Raw/
│   │   └── dataset.csv            # original UCI file
│   └── Processed/
│       ├── forest_fires_clean_eda.csv
│       ├── train.csv
│       └── test.csv
│
├── notebooks/
│   ├── 01_EDA.ipynb               # understand the data
│   ├── 02_Preprocessing.ipynb     # clean, select features, split
│   └── 03_Model_Training.ipynb    # train, evaluate, save the model
│
├── src/
│   ├── __init__.py
│   ├── preprocessing.py           # reusable preprocessing functions
│   └── predict.py                 # use the saved model for predictions
│
├── models/
│   ├── forest_fire_model.pkl      # final pipeline (scaler + model)
│   └── model_info.json            # features, threshold, metrics
│
├── requirements.txt
└── README.md
```

---

## 5. Getting started

```bash
# 1. Clone and enter the project
git clone <repo-url>
cd FOREST_GUARD

# 2. Create a virtual environment (recommended)
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # Linux / macOS

# 3. Install dependencies
pip install -r requirements.txt

# 4. Put the dataset in Data/Raw/dataset.csv, then run the notebooks in order:
#    01_EDA.ipynb → 02_Preprocessing.ipynb → 03_Model_Training.ipynb
jupyter notebook
```

## 6. Making a prediction

After running `03_Model_Training.ipynb`, the model can be used from the sensor values:

```python
from src.predict import predict_fire_risk

predict_fire_risk(temperature=36, rh=30, ws=20, rain=0.0)
# {'prediction': 'fire', 'probability': 0.87, 'risk_level': 'high', 'threshold': 0.35}
```

Or from the command line (run from the `FOREST_GUARD/` folder):

```bash
python -m src.predict 36 30 20 0
```

### Integration with the IoT system
The ESP32 publishes sensor measurements through **MQTT**. The receiving service maps them to the model inputs and sends the result to the dashboard:

| MQTT / sensor field | Model input |
|---|---|
| temperature (°C) | `temperature` |
| relative humidity (%) | `rh` |
| wind speed (km/h) | `ws` |
| rainfall (mm) | `rain` |

> ⚠️ Units must match the dataset (°C, %, km/h, mm). Check the sensor calibration and units with the IoT team.

The returned `risk_level` (`low` / `medium` / `high`) can drive the alerts and the risk visualization on the dashboard.

---

## 7. Limitations

- Small dataset (~244 rows), only two regions of Algeria and one fire season (2012).
- The model is trained on **daily** weather observations, while sensors produce frequent readings: aggregate or sample the sensor data consistently (e.g. midday values) before predicting.
- `Rain` and `Ws` ranges in the field may differ from the dataset: the model should be **re-validated and re-trained** with real sensor data from Tunisian forests when available.
- Smoke detection is not part of the current model (no smoke feature in the dataset).

## 8. Future work
- Collect real sensor data and fine-tune the model.
- Add smoke / gas sensor data and an image-based detection layer.
- Add real-time alerts (SMS / email / push) from the dashboard.
