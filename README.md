# 🧵 Fabric Identification System

Real-time identification of **Cotton**, **Linen**, **Polyester**, **Silk**, **Rayon**, and **Wool** (100% pure fabrics) using an **AS7265x 18-channel spectrometer** (`410–940 nm`), **ESP32**, **FastAPI + SVM**, **Firebase**, and a **Light Mode Web Dashboard**.

```text
Fabric ──► AS7265x (18 Ch) ──► ESP32 ──► FastAPI (SNV + SVM) ──► Dashboard & Firebase
```

---

## 🔌 Hardware Wiring

| AS7265x Pin | ESP32 Pin | Purpose |
| :--- | :--- | :--- |
| **VCC** | **3V3** | 3.3V Power |
| **GND** | **GND** | Ground |
| **SDA** | **D4** (`GPIO 4`) | I2C Data |
| **SCL** | **TX2** (`GPIO 17`) | I2C Clock |

---

## 🚀 Quick Start (1-Click)

1. Install **Python 3.10+** *(check **"Add Python to PATH"**)*.
2. Plug the **ESP32 + AS7265x** into USB.
3. Double-click **`run_realtime.bat`** *(auto-installs packages on first run)*.
4. Browser opens to **`http://127.0.0.1:3000`**.

> **Stop:** Close the browser and press **`Ctrl + C`** in the terminal.

---

## 📊 Using the Dashboard

1. **Status Bar**: Wait for **`ESP32`**, **`AS7265x`**, **`Firebase`**, and **`ML Model`** to show **`ONLINE`**.
2. **Label**: Choose **Fabric Class Label** and update **Physical Fabric Sample ID** (e.g., `SAMPLE_COTTON_01`).
3. **Scan**: Click **`▶ Start Capture`** *(graph, predictions, and capture only update while capturing)*.
4. **Export**: Click **`⏹ Stop Capture`** when done, then **`📥 Export CSV (Wide / ML)`**.

---

## 📁 Project Structure

```text
Fabric_identification/
├── run_realtime.bat          # 1-Click launcher
├── run_realtime.py           # Starts backend, dashboard & USB bridge
├── esp32_sensor_bridge.py    # USB Serial -> FastAPI & Firebase
├── esp32/fabric_sensor/      # ESP32 Arduino firmware (.ino)
├── backend/                  # FastAPI server, SNV + SVM service & Firebase sync
├── models/                   # Trained SVM V2 & V3 pipelines + metadata
└── dashboard/                # Light Mode Web UI (HTML, CSS, JS)
```

---

## 🛠 Troubleshooting

| Issue | Fix |
| :--- | :--- |
| **Graph not updating** | Click **`▶ Start Capture`** first. |
| **ESP32 / Sensor `OFFLINE`** | Check `SDA → D4`, `SCL → TX2`, `3V3`, `GND`, and close Arduino Serial Monitor. |
| **Firebase `401`** | Set `".read": true, ".write": true` in Firebase Realtime Database Rules. |
