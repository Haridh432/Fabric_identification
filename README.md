# 🧵 Fabric Identification System

A real-time material classification system that identifies **Cotton**, **Linen**, **Nylon**, **Polyester**, and **Silk** using **18-channel optical spectroscopy** (`AS7265x`), an **ESP32 microcontroller**, a **FastAPI + SVM Machine Learning backend**, **Firebase Realtime Database**, and a **Light Mode Web Dashboard**.

---

## 💡 1. Overview (How It Works in Simple Words)

Every fabric absorbs and reflects light differently depending on its fiber structure:
1. **Scan**: Place a fabric sample flat against the **AS7265x Triad Spectrometer**.
2. **Measure**: The sensor illuminates the fabric and reads **18 calibrated light channels** from `410 nm` (violet) to `940 nm` (near-infrared).
3. **Transmit**: The **ESP32** sends those 18 intensity values every 2 seconds over **USB Serial** (or **Wi-Fi**) to the **FastAPI Backend**.
4. **Identify**: The backend applies **SNV (Standard Normal Variate)** normalization and runs our combined **SVM (V2 + V3)** machine learning ensemble to predict the fabric type and probability for all 5 classes.
5. **Display & Store**: When you click **`▶ Start Capture`** on the dashboard, the **Live Spectrum** graph, **Live Fabric Identification** card, and **Samples Collected** list update live, and final results are saved to **Firebase**.

```text
  ┌───────────────────┐
  │   Fabric Sample   │
  └─────────┬─────────┘
            │ Light reflection (410–940 nm)
            ▼
  ┌───────────────────┐      I2C (D4 / TX2)      ┌───────────────────┐
  │  AS7265x Sensor   │ ───────────────────────► │  ESP32 Dev Module │
  └───────────────────┘                          └─────────┬─────────┘
                                                           │
                         ┌─────────────────────────────────┴─────────────────────────────────┐
                         │ USB Serial (115200 baud)                                          │ Wi-Fi HTTPS
                         ▼                                                                   ▼
             ┌───────────────────────┐                                           ┌───────────────────────┐
             │ esp32_sensor_bridge.py│                                           │ Firebase Realtime DB  │
             └───────────┬───────────┘                                           │  (fabric_scans/{id})  │
                         │ POST /predict                                         └───────────▲───────────┘
                         ▼                                                                   │
             ┌───────────────────────────────────────────────────────────────────────────────┴──┐
             │                        Python FastAPI ML Backend (:8000)                         │
             │   18-Channel Validation ──► SNV Preprocessing ──► Combined SVM (V2 + V3)         │
             └───────────────────────────────────────┬──────────────────────────────────────────┘
                                                     │ Poll (800 ms)
                                                     ▼
             ┌──────────────────────────────────────────────────────────────────────────────────┐
             │                         Web Dashboard (http://127.0.0.1:3000)                    │
             │  ● Live Spectrum (18 Ch)  ● Fabric & 5-Class Probabilities  ● CSV Export         │
             └──────────────────────────────────────────────────────────────────────────────────┘
```

---

## 🔌 2. Hardware Setup & Wiring

Connect **4 wires** between your **ESP32 Dev Module** and **AS7265x Triad Spectrometer**:

```text
ESP32 Dev Module             AS7265x Triad Spectrometer
┌──────────────────┐         ┌──────────────────┐
│              3V3 ├────────►│ VCC (3.3V)       │
│              GND ├────────►│ GND              │
│     D4  (GPIO 4) ├────────►│ SDA              │
│     TX2 (GPIO17) ├────────►│ SCL              │
└──────────────────┘         └──────────────────┘
```

| Sensor Pin | ESP32 Pin | GPIO | Purpose |
| :--- | :--- | :--- | :--- |
| **VCC** | **3V3** | — | 3.3V Power Supply |
| **GND** | **GND** | — | Common Ground |
| **SDA** | **D4** | `GPIO 4` | I2C Data Line |
| **SCL** | **TX2** | `GPIO 17` | I2C Clock Line |

- **Serial Baud Rate**: `115200`
- **Firmware File**: [esp32/fabric_sensor/fabric_sensor.ino](file:///c:/Users/Harish/Desktop/project/Fabric_identification/esp32/fabric_sensor/fabric_sensor.ino) (requires `SparkFun AS7265X` library in Arduino IDE if re-flashing).

---

## 🚀 3. Quick Start (1-Click Local Run)

### Requirements
- **Windows 10 / 11**
- **Python 3.10+** *(make sure **"Add Python to PATH"** is checked during installation)*
- **ESP32 + AS7265x Sensor** connected via USB cable

### Run the System
1. Download or clone the repository:
   ```bash
   git clone https://github.com/Haridh432/Fabric_identification.git
   ```
   *(Or click **Code → Download ZIP** on GitHub and extract it.)*
2. Open the **`Fabric_identification`** folder.
3. Double-click **`run_realtime.bat`**.
   - **First run**: Automatically creates `.venv`, installs dependencies, and checks the SVM models.
   - **Every run**: Starts the FastAPI backend (`:8000`), starts the Web Dashboard (`:3000`), auto-detects the ESP32 USB COM port, and opens your browser automatically.

> **To Stop:** Close the browser tab and press **`Ctrl + C`** in the terminal window.

---

## 📊 4. How to Use the Web Dashboard

Open **`http://127.0.0.1:3000`** (Light Mode UI):

1. **Top Status Bar**:
   - Verify all 4 indicators are green (**`ONLINE`**): **`ESP32`**, **`AS7265x`**, **`Firebase`**, and **`ML Model`**.
2. **Select Ground-Truth Label (For Dataset Collection)**:
   - Under **Capture & Labeling**, choose the **Fabric Class Label** (`Cotton`, `Linen`, `Nylon`, `Polyester`, `Silk`, or **`+ Add Class`**).
   - Update **Physical Fabric Sample ID** when switching to a new cloth piece (e.g., `SAMPLE_COTTON_01` $\rightarrow$ `SAMPLE_COTTON_02`) to prevent data leakage.
3. **Click `▶ Start Capture` to Begin Scanning**:
   - *Important:* The **Live Spectrum** graph, **Live Fabric Identification** card, and **Samples Collected** table stay paused until you click **`▶ Start Capture`**.
   - Once clicked, incoming scans update the dashboard live every **2 seconds**:
     - **Live Spectrum**: 18-channel curve (`410–940 nm`) with UV/Blue, Green/Yellow, Orange/Red, and NIR band markers.
     - **Live Fabric Identification**: Shows the predicted fabric, confidence `%`, confidence tier (`Low` 0–49%, `Moderate` 50–74%, `High` 75–100%), and horizontal probability bars for all 5 fabrics.
     - **Mismatch Warning**: If the selected ground-truth label differs from the ML prediction during capture, a non-blocking **`⚠ Prediction mismatch`** banner alerts you without stopping capture.
4. **Stop & Export**:
   - Click **`⏹ Stop Capture`** to freeze the display when switching fabrics.
   - Click **`📥 Export CSV (Wide / ML)`** to download the collected samples in ML-ready wide format.
5. **Inspection Tables**:
   - **Raw Sensor Data (18 Ch)**: Filterable table of all 18 wavelengths and relative intensities.
   - **Samples Collected**: View or remove (`✕`) individual captured rows.
   - **Recent Predictions**: Shows the latest **10** predictions (`Time | Scan ID | Fabric | Confidence`).
   - **Live Data Feed**: Real-time log of incoming scans.

---

## 🧠 5. Machine Learning Pipeline & Models

The backend loads both trained pipelines once at startup from `models/`:
- **`models/fabric_svm_pipeline_v2.pkl`** ([model_metadata_v2.json](file:///c:/Users/Harish/Desktop/project/Fabric_identification/models/model_metadata_v2.json)) — Test Accuracy: `94.74%`, 5-Fold CV: `90.47%`
- **`models/fabric_svm_pipeline_v3.pkl`** ([model_metadata_v3.json](file:///c:/Users/Harish/Desktop/project/Fabric_identification/models/model_metadata_v3.json)) — Test Accuracy: `78.38%`, 5-Fold CV: `82.00%`

### Live Preprocessing & Inference Flow
```text
Raw 18-Channel Intensities (410–940 nm)
  ──► SNV (Standard Normal Variate: (x - mean) / std)
  ──► V2 Pipeline (StandardScaler + RBF SVM) + V3 Pipeline (StandardScaler + RBF SVM)
  ──► Soft-Voting Average across all 5 classes
  ──► Predicted Fabric + Confidence + 5-Class Probabilities
```

### Standalone Model Verification Scripts
- Check loaded model metadata:
  ```bash
  .venv\Scripts\python test_model.py
  ```
- Run standalone prediction test on a sample 18-channel Cotton spectrum:
  ```bash
  .venv\Scripts\python predict_test.py
  ```

---

## 🔥 6. Firebase Realtime Database Structure

Each processed scan is stored cleanly under **`fabric_scans/`** with 4 simple fields:

```json
fabric_scans/
  └── SCAN_000001/
        ├── scan_id: "SCAN_000001"
        ├── time: "2026-11-28 11:29:10"
        ├── predicted_fabric: "Cotton"
        └── confidence: 82.45
```

---

## 🌐 7. FastAPI Backend Endpoints

Interactive Swagger docs are available at **`http://127.0.0.1:8000/docs`**.

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/health` | Backend, ML model, and Firebase health status |
| `GET` | `/model-info` | Active SVM model metadata, classes, and accuracy metrics |
| `POST` | `/predict` | Validate 18-channel spectrum, apply SNV, and return prediction + 5 probabilities |
| `POST` | `/scan` | Ingest raw scan and run automatic prediction when ML is available |
| `GET` | `/latest-scan` | Latest scan, live prediction, and recent 10 predictions |
| `GET` | `/recent-predictions` | Latest 10 prediction records |
| `GET` | `/live-feed` | Recent 30 live scan records |
| `GET` | `/device-status` | ESP32 and AS7265x online/offline status |

---

## 📁 8. Project Folder Structure

```text
Fabric_identification/
├── run_realtime.bat              # 1-Click Windows launcher (auto-setup + start)
├── run_realtime.py               # Starts FastAPI, Dashboard server & USB bridge
├── esp32_sensor_bridge.py        # USB Serial reader -> FastAPI & Firebase
├── requirements.txt              # Root Python dependencies (scikit-learn==1.6.1, etc.)
├── test_model.py                 # Verifies V2 model loading & metadata
├── predict_test.py               # Standalone 18-channel Cotton prediction test
├── .env.example                  # Environment variables template
├── esp32/
│   └── fabric_sensor/
│       └── fabric_sensor.ino     # ESP32 firmware (AS7265x on D4/TX2, 115200 baud)
├── backend/
│   ├── main.py                   # FastAPI application & REST endpoints
│   ├── ml_service.py             # Loads V2 + V3 pipelines, runs SNV & soft-voting
│   ├── firebase_service.py       # Firebase background sync & 4-field writer
│   ├── schemas.py                # Pydantic validation (enforces 18 channels)
│   └── requirements.txt          # Backend Python dependencies
├── models/
│   ├── fabric_svm_pipeline_v2.pkl
│   ├── model_metadata_v2.json
│   ├── fabric_svm_pipeline_v3.pkl
│   └── model_metadata_v3.json
├── ml/
│   └── dataset/
│       └── collected_samples.csv # Real collected AS7265x training samples
└── dashboard/
    ├── index.html                # Light Mode dashboard interface
    ├── css/style.css             # Styling & responsive layout
    └── js/
        ├── dashboard.js          # Polling, live prediction UI & mismatch warning
        ├── chart.js              # Chart.js 18-channel spectrum visualizer
        ├── capture.js            # Manual Start/Stop capture & Wide/ML CSV export
        └── firebase.js           # Firebase Realtime Database client
```

---

## 🛠 9. Troubleshooting

| Problem | Cause | Solution |
| :--- | :--- | :--- |
| **Graph doesn't move after opening page** | Waiting for manual start | Click **`▶ Start Capture`** — updates are gated until capture starts. |
| **ESP32 / AS7265x shows `OFFLINE`** | Loose wiring or COM port busy | Check `SDA → D4`, `SCL → TX2`, `3V3`, `GND`, and close Arduino Serial Monitor. |
| **Firebase shows `Rules Locked (401)`** | Database rules are private | In Firebase Console → **Realtime Database → Rules**, set `".read": true, ".write": true` and **Publish**. |
| **ML Model shows `OFFLINE`** | Backend not running or missing `.pkl` | Restart `run_realtime.bat` and verify `models/fabric_svm_pipeline_v2.pkl` & `v3.pkl` exist. |
| **Python not recognized** | Python not added to PATH | Install Python 3.10+ with **"Add Python to PATH"** checked. |
