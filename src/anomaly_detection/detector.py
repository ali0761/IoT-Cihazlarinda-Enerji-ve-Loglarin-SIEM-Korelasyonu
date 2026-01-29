"""
Anomaly Detection Module
Machine learning-based anomaly detection for IoT devices
"""

import json
import os
import numpy as np
from typing import Dict, List, Tuple, Optional
from datetime import datetime
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
import pickle


class MLAnomalyDetector:
    """Machine Learning-based anomaly detector"""
    
    def __init__(self, model_path: str = "models/anomaly_detector.pkl"):
        self.model_path = model_path
        self.model = None
        self.scaler = StandardScaler()
        self.is_trained = False
        self.feature_names = [
            'power_consumption',
            'cpu_usage',
            'memory_usage',
            'error_count',
            'warning_count',
            'critical_count'
        ]
        
    def extract_features(self, energy_data: Dict, logs: List[Dict]) -> np.ndarray:
        """Extract features from energy data and logs"""
        features = []
        
        # Energy features
        features.append(energy_data.get('power_consumption', 0))
        features.append(energy_data.get('cpu_usage', 0))
        features.append(energy_data.get('memory_usage', 0))
        
        # Log features - count by severity
        error_count = sum(1 for log in logs if log.get('level') == 'ERROR')
        warning_count = sum(1 for log in logs if log.get('level') == 'WARNING')
        critical_count = sum(1 for log in logs if log.get('level') == 'CRITICAL')
        
        features.append(error_count)
        features.append(warning_count)
        features.append(critical_count)
        
        return np.array(features)
    
    def prepare_training_data(self, correlations: List[Dict]) -> np.ndarray:
        """Prepare training data from correlations"""
        X = []
        
        for correlation in correlations:
            energy_data = correlation.get('energy_data', {})
            logs = correlation.get('related_logs', [])
            
            features = self.extract_features(energy_data, logs)
            X.append(features)
        
        return np.array(X)
    
    def train(self, training_data: np.ndarray, contamination: float = 0.1):
        """
        Train the anomaly detection model
        
        Args:
            training_data: Feature matrix
            contamination: Expected proportion of outliers in dataset
        """
        if len(training_data) == 0:
            raise ValueError("Training data is empty")
        
        # Scale features
        X_scaled = self.scaler.fit_transform(training_data)
        
        # Train Isolation Forest
        self.model = IsolationForest(
            contamination=contamination,
            random_state=42,
            n_estimators=100
        )
        self.model.fit(X_scaled)
        
        self.is_trained = True
        print(f"Model trained on {len(training_data)} samples")
        
    def predict(self, features: np.ndarray) -> Tuple[int, float]:
        """
        Predict if data point is anomalous
        
        Returns:
            (prediction, anomaly_score) where prediction is -1 for anomaly, 1 for normal
        """
        if not self.is_trained:
            raise ValueError("Model not trained yet")
        
        if features.ndim == 1:
            features = features.reshape(1, -1)
        
        X_scaled = self.scaler.transform(features)
        
        prediction = self.model.predict(X_scaled)[0]
        anomaly_score = self.model.score_samples(X_scaled)[0]
        
        return prediction, anomaly_score
    
    def detect_anomalies(self, correlations: List[Dict]) -> List[Dict]:
        """Detect anomalies in correlation data"""
        if not self.is_trained:
            raise ValueError("Model not trained yet")
        
        anomalies = []
        
        for correlation in correlations:
            energy_data = correlation.get('energy_data', {})
            logs = correlation.get('related_logs', [])
            
            features = self.extract_features(energy_data, logs)
            prediction, score = self.predict(features)
            
            if prediction == -1:  # Anomaly detected
                anomaly = {
                    'timestamp': correlation.get('timestamp'),
                    'device_id': correlation.get('device_id'),
                    'anomaly_score': float(score),
                    'energy_data': energy_data,
                    'related_logs': logs,
                    'detection_method': 'ML-IsolationForest'
                }
                anomalies.append(anomaly)
        
        return anomalies
    
    def save_model(self):
        """Save trained model to disk"""
        if not self.is_trained:
            raise ValueError("Model not trained yet")
        
        os.makedirs(os.path.dirname(self.model_path), exist_ok=True)
        
        model_data = {
            'model': self.model,
            'scaler': self.scaler,
            'feature_names': self.feature_names
        }
        
        with open(self.model_path, 'wb') as f:
            pickle.dump(model_data, f)
        
        print(f"Model saved to {self.model_path}")
    
    def load_model(self):
        """Load trained model from disk"""
        if not os.path.exists(self.model_path):
            raise FileNotFoundError(f"Model file not found: {self.model_path}")
        
        with open(self.model_path, 'rb') as f:
            model_data = pickle.load(f)
        
        self.model = model_data['model']
        self.scaler = model_data['scaler']
        self.feature_names = model_data['feature_names']
        self.is_trained = True
        
        print(f"Model loaded from {self.model_path}")


class RuleBasedDetector:
    """Rule-based anomaly detector"""
    
    def __init__(self):
        self.rules = []
        self._initialize_default_rules()
    
    def _initialize_default_rules(self):
        """Initialize default detection rules"""
        # Rule 1: High power consumption
        self.add_rule(
            name="high_power_consumption",
            condition=lambda e, l: e.get('power_consumption', 0) > 30,
            severity="HIGH",
            description="Power consumption exceeds normal threshold"
        )
        
        # Rule 2: Multiple failed authentication
        self.add_rule(
            name="failed_auth",
            condition=lambda e, l: any('failed authentication' in log.get('event', '').lower() 
                                      for log in l),
            severity="CRITICAL",
            description="Failed authentication attempts detected"
        )
        
        # Rule 3: Critical errors with high power
        self.add_rule(
            name="critical_with_high_power",
            condition=lambda e, l: (
                e.get('power_consumption', 0) > 20 and
                any(log.get('level') == 'CRITICAL' for log in l)
            ),
            severity="CRITICAL",
            description="Critical errors combined with high power consumption"
        )
        
        # Rule 4: Unusual network activity
        self.add_rule(
            name="unusual_network",
            condition=lambda e, l: any('scanning' in log.get('event', '').lower() or
                                      'malformed' in log.get('event', '').lower()
                                      for log in l),
            severity="HIGH",
            description="Unusual network activity detected"
        )
    
    def add_rule(self, name: str, condition: callable, 
                severity: str, description: str):
        """Add a detection rule"""
        rule = {
            'name': name,
            'condition': condition,
            'severity': severity,
            'description': description
        }
        self.rules.append(rule)
    
    def check_rules(self, energy_data: Dict, logs: List[Dict]) -> List[Dict]:
        """Check data against all rules"""
        triggered_rules = []
        
        for rule in self.rules:
            try:
                if rule['condition'](energy_data, logs):
                    triggered_rules.append({
                        'name': rule['name'],
                        'severity': rule['severity'],
                        'description': rule['description']
                    })
            except Exception as e:
                print(f"Error checking rule {rule['name']}: {e}")
        
        return triggered_rules
    
    def detect_anomalies(self, correlations: List[Dict]) -> List[Dict]:
        """Detect anomalies using rules"""
        anomalies = []
        
        for correlation in correlations:
            energy_data = correlation.get('energy_data', {})
            logs = correlation.get('related_logs', [])
            
            triggered = self.check_rules(energy_data, logs)
            
            if triggered:
                anomaly = {
                    'timestamp': correlation.get('timestamp'),
                    'device_id': correlation.get('device_id'),
                    'energy_data': energy_data,
                    'related_logs': logs,
                    'triggered_rules': triggered,
                    'detection_method': 'Rule-Based',
                    'severity': max(triggered, key=lambda x: 
                                  {'LOW': 1, 'MEDIUM': 2, 'HIGH': 3, 'CRITICAL': 4}[x['severity']])['severity']
                }
                anomalies.append(anomaly)
        
        return anomalies


class HybridDetector:
    """Combines ML and rule-based detection"""
    
    def __init__(self, model_path: str = "models/anomaly_detector.pkl"):
        self.ml_detector = MLAnomalyDetector(model_path)
        self.rule_detector = RuleBasedDetector()
    
    def train_ml_model(self, training_data: np.ndarray):
        """Train ML model"""
        self.ml_detector.train(training_data)
    
    def detect_anomalies(self, correlations: List[Dict], 
                        use_ml: bool = True, use_rules: bool = True) -> Dict[str, List[Dict]]:
        """
        Detect anomalies using both methods
        
        Returns:
            Dictionary with 'ml_anomalies', 'rule_anomalies', and 'combined_anomalies'
        """
        ml_anomalies = []
        rule_anomalies = []
        
        if use_ml and self.ml_detector.is_trained:
            ml_anomalies = self.ml_detector.detect_anomalies(correlations)
        
        if use_rules:
            rule_anomalies = self.rule_detector.detect_anomalies(correlations)
        
        # Combine both - union of detections
        combined = self._combine_detections(ml_anomalies, rule_anomalies)
        
        return {
            'ml_anomalies': ml_anomalies,
            'rule_anomalies': rule_anomalies,
            'combined_anomalies': combined
        }
    
    def _combine_detections(self, ml_anomalies: List[Dict], 
                           rule_anomalies: List[Dict]) -> List[Dict]:
        """Combine ML and rule-based detections"""
        combined = []
        
        # Create lookup for quick matching
        ml_lookup = {
            (a['timestamp'], a['device_id']): a 
            for a in ml_anomalies
        }
        
        rule_lookup = {
            (a['timestamp'], a['device_id']): a 
            for a in rule_anomalies
        }
        
        # Get all unique (timestamp, device_id) pairs
        all_keys = set(ml_lookup.keys()) | set(rule_lookup.keys())
        
        for key in all_keys:
            timestamp, device_id = key
            
            anomaly = {
                'timestamp': timestamp,
                'device_id': device_id,
                'detection_methods': []
            }
            
            if key in ml_lookup:
                ml_data = ml_lookup[key]
                anomaly['ml_detection'] = True
                anomaly['anomaly_score'] = ml_data.get('anomaly_score')
                anomaly['energy_data'] = ml_data.get('energy_data')
                anomaly['related_logs'] = ml_data.get('related_logs')
                anomaly['detection_methods'].append('ML')
            
            if key in rule_lookup:
                rule_data = rule_lookup[key]
                anomaly['rule_detection'] = True
                anomaly['triggered_rules'] = rule_data.get('triggered_rules', [])
                anomaly['severity'] = rule_data.get('severity')
                if 'energy_data' not in anomaly:
                    anomaly['energy_data'] = rule_data.get('energy_data')
                if 'related_logs' not in anomaly:
                    anomaly['related_logs'] = rule_data.get('related_logs')
                anomaly['detection_methods'].append('Rules')
            
            # If both detected, mark as high confidence
            anomaly['confidence'] = 'HIGH' if len(anomaly['detection_methods']) > 1 else 'MEDIUM'
            
            combined.append(anomaly)
        
        return combined


if __name__ == "__main__":
    # Demo usage
    detector = HybridDetector()
    
    # Example correlation data
    sample_correlation = {
        'timestamp': datetime.now().isoformat(),
        'device_id': 'camera_001',
        'energy_data': {
            'power_consumption': 35.0,
            'cpu_usage': 85.0,
            'memory_usage': 70.0
        },
        'related_logs': [
            {
                'level': 'CRITICAL',
                'event': 'Multiple failed authentication attempts'
            }
        ]
    }
    
    # Test rule-based detection
    rule_anomalies = detector.rule_detector.detect_anomalies([sample_correlation])
    
    if rule_anomalies:
        print(f"Rule-based detector found {len(rule_anomalies)} anomalies")
        for anomaly in rule_anomalies:
            print(f"  Device: {anomaly['device_id']}")
            print(f"  Severity: {anomaly['severity']}")
            print(f"  Rules triggered: {len(anomaly['triggered_rules'])}")
