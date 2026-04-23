# Smart Chair for Real-Time Posture Detection

This repository contains my Study Project work on a smart chair that detects sitting posture in real time using pressure sensors (FSRs), with an additional proof-of-concept setup using ultrasonic sensors.

The project includes:
- Arduino firmware for sensor acquisition
- Python scripts for labeled data collection
- Notebooks for preprocessing and model training
- Inference scripts and trained model artifacts
- Full project report and original documentation

## Repository Structure

```text
Smart Chair/
|-- data/
|   |-- raw/                     # Per-user raw CSV recordings
|   `-- processed/               # Cleaned dataset ready for training
|-- docs/
|   |-- Report.pdf               # Full project report (primary reference)
|   `-- Read Me.docx             # Original project note
|-- firmware/
|   `-- arduino/
|       |-- FSRInput.ino
|       |-- UltrasonicInput.ino
|       `-- combinedFsrUltrasonic.ino
|-- notebooks/
|   |-- csvManager.ipynb         # Dataset merge + cleaning workflow
|   |-- MyModel.ipynb            # Main FSR model training notebook
|   `-- combined_model_code.ipynb# Sensor-fusion experimentation notebook
|-- src/
|   |-- data_collection/
|   |   |-- DataCollectionCode.py
|   |   `-- DataCollectionCodeWithUltrasonic.py
|   `-- inference/
|       |-- posture_predictor.py
|       |-- SimpleRealTimePrediction.py
|       |-- posture_classification_model.txt
|       `-- label_encoder.pkl
|-- requirements.txt
`-- README.md
```

## Hardware and Software

### Hardware
- Arduino Mega 2560
- 8x FSR RP S40 ST
- 2x HC-SR04 ultrasonic sensors (fusion setup)
- 8x 470 ohm resistors

### Software
- Python 3.12+
- Arduino IDE 2.x

## Project Pipeline

1. Collect sensor readings from Arduino over serial.
2. Label posture in real time via keyboard (`u`, `s`, `l`, `r`, `f`, `b`, `o`).
3. Merge and clean data (remove transition windows and invalid labels).
4. Train LightGBM model using FSR features + engineered posture features.
5. Run real-time prediction from serial sensor stream.

## Main Results (from report + notebook)

- FSR-only LightGBM model: ~99.7% test accuracy (internal split).
- FSR + ultrasonic proof-of-concept ensemble: ~94% accuracy (limited ultrasonic data).
- Report discusses likely overfitting risk due highly similar sequential samples across splits.

See `docs/Report.pdf` for complete methodology, discussion, and future work.

## Data Availability

The original dataset used in this project is not published in this repository.

- Raw and processed data under `data/raw/` and `data/processed/` are intentionally kept private.
- This public repository is for code, workflow, and reproducibility structure only.
- If sample data is added later, it will be synthetic or explicitly cleared for public release.
- Any private dataset shared outside this repository is not authorized for reuse or redistribution without written permission.

## Quick Start

### 1) Install dependencies

```bash
pip install -r requirements.txt
```

### 2) Upload firmware

Use Arduino IDE and upload one of:
- `firmware/arduino/FSRInput.ino` (FSR only)
- `firmware/arduino/UltrasonicInput.ino` (ultrasonic only)
- `firmware/arduino/combinedFsrUltrasonic.ino` (combined stream)

### 3) Collect labeled data

```bash
python src/data_collection/DataCollectionCode.py
```

or

```bash
python src/data_collection/DataCollectionCodeWithUltrasonic.py
```

Set the correct serial `PORT` in script (default is `COM6`).

### 4) Train / retrain model

Open and run:
- `notebooks/csvManager.ipynb`
- `notebooks/MyModel.ipynb`

### 5) Run inference

```bash
python src/inference/posture_predictor.py
```

or real-time stream mode:

```bash
python src/inference/SimpleRealTimePrediction.py
```

## Important Notes

- `SimpleRealTimePrediction.py` imports `socket_server.RealTimeSocketServer`, but `socket_server.py` is not currently present in this repository.
- `combined_model_code.ipynb` contains original Kaggle-style paths and is kept as experiment history.
- Trained model files are now expected under `src/inference/` by default.

## Posture Labels

- `upright`
- `slouching`
- `leaning_left`
- `leaning_right`
- `forward`
- `backward`
- `off_chair` / `unknown` (used during collection, usually removed before final training)

## Acknowledgment

This work was completed as part of EEE F266 (Study Project), BITS Pilani Hyderabad Campus.
