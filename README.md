# 🧵 Fabric Identification System

A real-time smart fabric detector that identifies **Cotton**, **Linen**, **Nylon**, **Polyester**, and **Silk** in seconds using light spectroscopy and Machine Learning.

---

## 💡 How It Works (In Simple Words)

Every fabric reflects light differently.
1. **Scan**: You place a piece of cloth on the **AS7265x Light Sensor**.
2. **Read**: The sensor shines light on the cloth and measures **18 light channels** (from `410 nm` to `940 nm`), just like a digital fingerprint.
3. **Send**: The **ESP32** board sends those 18 numbers to your computer (via USB cable or Wi-Fi).
4. **Identify**: Our **AI Model (SVM)** compares the light fingerprint and immediately shows the fabric name and confidence `%` on the **Web Dashboard** (and saves a copy to **Firebase**).

```text
  [ Fabric ] ──► [ AS7265x Sensor ] ──► [ ESP32 ] ──► [ Python AI Backend ] ──► [ Live Dashboard ]
```

---

## 🔌 Hardware Wiring (ESP32 ↔ AS7265x Sensor)

Connect 4 wires between the ESP32 and the AS7265x sensor:

| Sensor Pin | ESP32 Pin | What it does |
| :--- | :--- | :--- |
| **VCC** | **3V3** | Power (3.3V) |
| **GND** | **GND** | Ground |
| **SDA** | **D4** *(GPIO 4)* | Data line |
| **SCL** | **TX2** *(GPIO 17)* | Clock line |

---

## 🚀 How to Run (1-Click Setup)

### What You Need
- A Windows PC with **Python 3.10+** installed *(check **"Add Python to PATH"** during installation)*.
- The **ESP32 + AS7265x Sensor** plugged into a USB port.

### Start the Project
1. Download or clone this project:
   ```bash
   git clone https://github.com/Haridh432/Fabric_identification.git
   ```
   *(Or click **Code → Download ZIP** on GitHub and extract it.)*
2. Open the **`Fabric_identification`** folder.
3. Double-click **`run_realtime.bat`**.
   - *First time only:* It will automatically create a Python environment and install all required libraries (takes 1–2 minutes).
4. Your browser will open automatically to **`http://127.0.0.1:3000`**.

> **To Stop:** Close the browser tab and press **`Ctrl + C`** in the black terminal window.

---

## 📊 Using the Web Dashboard

Once **`http://127.0.0.1:3000`** opens:

1. **Check the Top Status Bar**:
   - **ESP32** `ONLINE` · **AS7265x** `ONLINE` · **ML Model** `ONLINE` · **Firebase** `ONLINE`
2. **Select Fabric Label & Sample ID**:
   - Under **Capture & Labeling**, select the **Fabric Class Label** and update **Physical Fabric Sample ID** (e.g., `SAMPLE_COTTON_01`, `SAMPLE_COTTON_02`) for each new cloth piece.
3. **Click `▶ Start Capture` to Scan**:
   - *Note:* Nothing on the graph, prediction card, or tables changes until you click **▶ Start Capture**.
   - Once clicked, the **Live Spectrum Graph (`410–940 nm`)**, **Live Fabric Identification** (Cotton, Linen, Nylon, Polyester, or Silk + confidence `%`), and **Samples Collected** update live every 10 seconds.
4. **Stop & Export CSV**:
   - Click **⏹ Stop Capture** when finished to freeze the display.
   - Click **📥 Export CSV (Wide / ML)** to download your collected dataset.

---

## 📁 Project Folder Guide

```text
Fabric_identification/
├── run_realtime.bat          # Double-click this to start everything
├── run_realtime.py           # Starts backend, dashboard, and USB bridge
├── esp32_sensor_bridge.py    # Reads ESP32 over USB and sends to backend & Firebase
├── esp32/
│   └── fabric_sensor/
│       └── fabric_sensor.ino # Code uploaded to the ESP32 board
├── backend/
│   ├── main.py               # FastAPI server (/predict, /latest-scan, /model-info)
│   ├── ml_service.py         # Loads SVM models and runs SNV preprocessing
│   ├── firebase_service.py   # Syncs scans & predictions with Firebase
│   └── schemas.py            # Input/output data validation
├── models/
│   ├── fabric_svm_pipeline_v2.pkl
│   └── fabric_svm_pipeline_v3.pkl
└── dashboard/
    ├── index.html            # Web dashboard page
    ├── css/style.css         # Light Mode dashboard styling
    └── js/                   # Live chart, capture, Firebase & API scripts
```

---

## 🛠 Quick Troubleshooting

| Problem | Easy Fix |
| :--- | :--- |
| **ESP32 / AS7265x shows `OFFLINE`** | Unplug and replug the USB cable, make sure `SDA` is on **D4** and `SCL` is on **TX2**, and close Arduino Serial Monitor if it is open. |
| **Firebase shows `Rules Locked (401)`** | In Firebase Console → **Realtime Database → Rules**, set `".read": true` and `".write": true`, then click **Publish**. |
| **Python not found** | Reinstall Python 3.10+ and check **"Add Python to PATH"**. |
