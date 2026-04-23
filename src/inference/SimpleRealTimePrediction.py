import serial
import time
from socket_server import RealTimeSocketServer
import numpy as np
import pickle
import lightgbm as lgb
from pathlib import Path

class SimpleRealTimePrediction:
    def __init__(self, arduino_port='COM6', arduino_baud=9600, model_path=None, encoder_path=None, socket_host='0.0.0.0', socket_port=5050):
        # Load model and encoder directly instead of using PosturePredictor
        base_dir = Path(__file__).resolve().parent
        self.model_path = Path(model_path) if model_path else base_dir / 'posture_classification_model.txt'
        self.encoder_path = Path(encoder_path) if encoder_path else base_dir / 'label_encoder.pkl'

        self.model = lgb.Booster(model_file=str(self.model_path))
        with open(self.encoder_path, 'rb') as f:
            self.label_encoder = pickle.load(f)
        print(f"✅ Model loaded from {self.model_path}")
        print(f"✅ Label encoder loaded from {self.encoder_path}")
        print(f"Available posture classes: {list(self.label_encoder.classes_)}")
        
        self.arduino_port = arduino_port
        self.arduino_baud = arduino_baud
        self.ser = None
        self.socket_server = RealTimeSocketServer(socket_host, socket_port)

    def connect_arduino(self):
        try:
            self.ser = serial.Serial(self.arduino_port, self.arduino_baud, timeout=2)
            print(f"Connected to Arduino on {self.arduino_port}")
            self.ser.flushInput()
            time.sleep(2)
            return True
        except Exception as e:
            print(f"Failed to connect to Arduino: {e}")
            return False

    def get_sensor_data(self):
        if not self.ser:
            return None
        try:
            latest_line = None
            # Drain the buffer, keep only the most recent complete line
            while self.ser.in_waiting:
                line = self.ser.readline().decode('utf-8', errors='ignore').strip()
                if line and ',' in line and not line.startswith("FSR"):
                    latest_line = line
            # If nothing in buffer, just read one line
            if latest_line is None:
                line = self.ser.readline().decode('utf-8', errors='ignore').strip()
                if line and ',' in line and not line.startswith("FSR"):
                    latest_line = line
            if latest_line:
                values = [int(float(x.strip())) for x in latest_line.split(',')]
                if len(values) == 8:
                    return values
        except Exception as e:
            print(f"Error reading sensor data: {e}")
        return None

    def predict_posture(self, fsr_readings):
        """
        Predict posture from FSR sensor readings using raw data (8 features).
        
        Args:
            fsr_readings (list): List of 8 FSR sensor values
            
        Returns:
            str: Predicted posture label
        """
        if len(fsr_readings) != 8:
            raise ValueError(f"Expected 8 FSR sensor readings, got {len(fsr_readings)}")
        
        # Convert to numpy array and reshape for prediction
        features = np.array(fsr_readings).reshape(1, -1)
        
        # Make prediction
        probabilities = self.model.predict(features)
        predicted_class_idx = np.argmax(probabilities, axis=1)[0]
        
        # Convert to human-readable label
        predicted_label = self.label_encoder.inverse_transform([predicted_class_idx])[0]
        
        return predicted_label


    def run(self, interval=1.0):
        if not self.connect_arduino():
            return
        print("\n--- Simple Real-Time Prediction (Socket Mode) ---")
        print("Socket server running. Press Ctrl+C to stop.")
        
        self.socket_server.start()
        try:
            while True:
                sensor_data = self.get_sensor_data()
                if sensor_data:
                    prediction = self.predict_posture(sensor_data)
                    print(f"Sensor: {sensor_data} => Prediction: {prediction}")
                    # Send to all connected clients
                    self.socket_server.broadcast({"fsr": sensor_data, "prediction": prediction})
                else:
                    print("Waiting for valid sensor data...")
                time.sleep(interval)
        except KeyboardInterrupt:
            print("\nStopped.")
        finally:
            if self.ser:
                self.ser.close()
            self.socket_server.stop()

if __name__ == "__main__":
    predictor = SimpleRealTimePrediction()
    predictor.run()
