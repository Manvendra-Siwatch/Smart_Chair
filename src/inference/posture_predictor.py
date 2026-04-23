"""
Posture Prediction Module

This module loads the trained LightGBM model and label encoder to predict
posture classifications from FSR sensor data and return human-readable labels.

Usage:
    from posture_predictor import PosturePredictor
    
    predictor = PosturePredictor()
    prediction = predictor.predict([fsr1, fsr2, fsr3, fsr4, fsr5, fsr6, fsr7, fsr8])
    print(f"Predicted posture: {prediction}")
"""

import numpy as np
import pandas as pd
import pickle
import lightgbm as lgb
from pathlib import Path
import warnings
warnings.filterwarnings('ignore')


class PosturePredictor:
    """
    A class to load the trained posture classification model and make predictions.
    """
    
    def __init__(self, model_path=None, encoder_path=None):
        """
        Initialize the predictor by loading the model and label encoder.
        
        Args:
            model_path (str): Path to the saved LightGBM model
            encoder_path (str): Path to the saved label encoder pickle file
        """
        base_dir = Path(__file__).resolve().parent
        self.model_path = Path(model_path) if model_path else base_dir / 'posture_classification_model.txt'
        self.encoder_path = Path(encoder_path) if encoder_path else base_dir / 'label_encoder.pkl'
        self.model = None
        self.label_encoder = None
        self.feature_names = None
        
        # Load the model and encoder
        self.load_model()
        self.load_encoder()
        
        print("✅ Posture Predictor initialized successfully!")
        print(f"Available posture classes: {list(self.label_encoder.classes_)}")
    
    def load_model(self):
        """Load the trained LightGBM model."""
        try:
            self.model = lgb.Booster(model_file=str(self.model_path))
            print(f"✅ Model loaded from {self.model_path}")
        except Exception as e:
            raise FileNotFoundError(f"❌ Could not load model from {self.model_path}: {e}")
    
    def load_encoder(self):
        """Load the label encoder."""
        try:
            with open(self.encoder_path, 'rb') as f:
                self.label_encoder = pickle.load(f)
            print(f"✅ Label encoder loaded from {self.encoder_path}")
        except Exception as e:
            raise FileNotFoundError(f"❌ Could not load label encoder from {self.encoder_path}: {e}")
    
    def engineer_features(self, fsr_data):
        """
        Apply the same feature engineering used during training.
        
        Args:
            fsr_data (list or array): FSR sensor readings [fsr1, fsr2, ..., fsr8]
            
        Returns:
            numpy.array: Engineered features ready for prediction
        """
        # Convert to numpy array if needed
        fsr_data = np.array(fsr_data).reshape(1, -1)
        
        # Create DataFrame with FSR columns
        fsr_cols = [f'fsr{i}' for i in range(1, 9)]
        df = pd.DataFrame(fsr_data, columns=fsr_cols)
        
        # Apply the same feature engineering as in training
        # Define sensor groups based on smart chair layout
        back_sensors = ['fsr1', 'fsr2']      # Back sensors
        front_sensors = ['fsr3', 'fsr4']     # Front sensors  
        right_sensors = ['fsr1', 'fsr3', 'fsr5', 'fsr6']  # Right side sensors
        left_sensors = ['fsr2', 'fsr8', 'fsr7', 'fsr4']   # Left side sensors
        
        # 1) Regional pressure sums
        df['sum_back'] = df[back_sensors].sum(axis=1)
        df['sum_front'] = df[front_sensors].sum(axis=1)
        df['sum_right'] = df[right_sensors].sum(axis=1)
        df['sum_left'] = df[left_sensors].sum(axis=1)
        
        # 2) Pressure contrasts (differences)
        df['back_vs_front'] = df['sum_back'] - df['sum_front']
        df['right_vs_left'] = df['sum_right'] - df['sum_left']
        
        # 3) Pressure ratios (avoid division by zero)
        eps = 1e-6
        df['back_front_ratio'] = df['sum_back'] / (df['sum_front'] + eps)
        df['right_left_ratio'] = df['sum_right'] / (df['sum_left'] + eps)
        
        # 4) Total pressure and pressure distribution features
        df['total_pressure'] = df[fsr_cols].sum(axis=1)
        df['pressure_std'] = df[fsr_cols].std(axis=1)
        df['pressure_range'] = df[fsr_cols].max(axis=1) - df[fsr_cols].min(axis=1)
        
        return df.values
    
    def predict(self, fsr_readings, return_probability=False):
        """
        Predict posture from FSR sensor readings.
        
        Args:
            fsr_readings (list): List of 8 FSR sensor values [fsr1, fsr2, ..., fsr8]
            return_probability (bool): If True, also return prediction probabilities
            
        Returns:
            str: Predicted posture label (e.g., "upright", "leaning_forward")
            tuple: (label, probabilities) if return_probability=True
        """
        # Validate input
        if len(fsr_readings) != 8:
            raise ValueError("❌ Expected 8 FSR sensor readings, got {}".format(len(fsr_readings)))
        
        # Engineer features
        features = self.engineer_features(fsr_readings)
        
        # Make prediction
        probabilities = self.model.predict(features)
        predicted_class_idx = np.argmax(probabilities, axis=1)[0]
        
        # Convert to human-readable label
        predicted_label = self.label_encoder.inverse_transform([predicted_class_idx])[0]
        
        if return_probability:
            # Return probabilities for all classes
            class_probs = {
                self.label_encoder.classes_[i]: probabilities[0][i] 
                for i in range(len(self.label_encoder.classes_))
            }
            return predicted_label, class_probs
        
        return predicted_label
    
    def predict_batch(self, fsr_batch):
        """
        Predict postures for multiple FSR readings at once.
        
        Args:
            fsr_batch (list of lists): Multiple FSR readings, each with 8 values
            
        Returns:
            list: List of predicted posture labels
        """
        predictions = []
        for fsr_reading in fsr_batch:
            prediction = self.predict(fsr_reading)
            predictions.append(prediction)
        
        return predictions
    
    def get_model_info(self):
        """
        Get information about the loaded model.
        
        Returns:
            dict: Model information
        """
        return {
            'model_type': 'LightGBM',
            'num_classes': len(self.label_encoder.classes_),
            'classes': list(self.label_encoder.classes_),
            'num_features': self.model.num_feature(),
            'model_path': self.model_path,
            'encoder_path': self.encoder_path
        }


def main():
    """
    Example usage of the PosturePredictor class.
    """
    print("=== Posture Predictor Demo ===")
    
    try:
        # Initialize predictor
        predictor = PosturePredictor()
        
        # Example FSR readings (replace with actual sensor data)
        example_readings = [
            [100, 120, 80, 90, 70, 85, 95, 110],  # Example 1
            [200, 180, 150, 160, 140, 155, 175, 190],  # Example 2
            [50, 60, 200, 210, 40, 45, 55, 65],  # Example 3
        ]
        
        print("\n=== Single Predictions ===")
        for i, readings in enumerate(example_readings):
            prediction = predictor.predict(readings)
            print(f"Example {i+1}: FSR readings {readings}")
            print(f"Predicted posture: {prediction}")
            print()
        
        print("=== Prediction with Probabilities ===")
        prediction, probabilities = predictor.predict(example_readings[0], return_probability=True)
        print(f"Predicted posture: {prediction}")
        print("Class probabilities:")
        for class_name, prob in probabilities.items():
            print(f"  {class_name}: {prob:.4f} ({prob*100:.2f}%)")
        
        print("\n=== Batch Predictions ===")
        batch_predictions = predictor.predict_batch(example_readings)
        for i, prediction in enumerate(batch_predictions):
            print(f"Example {i+1}: {prediction}")
        
        print("\n=== Model Information ===")
        model_info = predictor.get_model_info()
        for key, value in model_info.items():
            print(f"{key}: {value}")
            
    except Exception as e:
        print(f"❌ Error: {e}")
        print("Make sure the model files exist:")
        print("- posture_classification_model.txt")
        print("- label_encoder.pkl")


if __name__ == "__main__":
    main()
