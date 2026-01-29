"""
Correlation Engine
Correlates energy consumption data with system logs to detect anomalies
"""

import json
import os
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Tuple
import numpy as np

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class CorrelationEngine:
    """Engine for correlating energy data with logs"""
    
    def __init__(self, energy_data_dir: str = "data/energy_data",
                 logs_data_dir: str = "data/logs"):
        self.energy_data_dir = energy_data_dir
        self.logs_data_dir = logs_data_dir
        self.correlations = []
        self.anomaly_threshold = 2.0  # Standard deviations
        
    def load_energy_data(self, date: str = None) -> List[Dict]:
        """Load energy data from file"""
        if date is None:
            date = datetime.now().strftime("%Y%m%d")
            
        filename = f"{self.energy_data_dir}/energy_data_{date}.json"
        
        if not os.path.exists(filename):
            return []
            
        with open(filename, 'r') as f:
            try:
                return json.load(f)
            except json.JSONDecodeError as e:
                logger.warning(f"Failed to decode JSON from {filename}: {e}")
                return []
    
    def load_logs(self, date: str = None) -> List[Dict]:
        """Load logs from file"""
        if date is None:
            date = datetime.now().strftime("%Y%m%d")
            
        filename = f"{self.logs_data_dir}/iot_logs_{date}.json"
        
        if not os.path.exists(filename):
            return []
            
        with open(filename, 'r') as f:
            try:
                return json.load(f)
            except json.JSONDecodeError as e:
                logger.warning(f"Failed to decode JSON from {filename}: {e}")
                return []
    
    def correlate_by_device(self, device_id: str, 
                           time_window: int = 60) -> List[Dict]:
        """
        Correlate energy data and logs for a specific device within a time window
        
        Args:
            device_id: Device to correlate
            time_window: Time window in seconds
        """
        energy_data = self.load_energy_data()
        logs = self.load_logs()
        
        # Filter by device
        device_energy = [e for e in energy_data if e['device_id'] == device_id]
        device_logs = [l for l in logs if l['device_id'] == device_id]
        
        correlations = []
        
        for energy_point in device_energy:
            energy_time = datetime.fromisoformat(energy_point['timestamp'])
            
            # Find logs within time window
            related_logs = []
            for log in device_logs:
                log_time = datetime.fromisoformat(log['timestamp'])
                time_diff = abs((energy_time - log_time).total_seconds())
                
                if time_diff <= time_window:
                    related_logs.append(log)
            
            if related_logs:
                correlation = {
                    'timestamp': energy_point['timestamp'],
                    'device_id': device_id,
                    'energy_data': energy_point,
                    'related_logs': related_logs,
                    'correlation_score': self._calculate_correlation_score(
                        energy_point, related_logs
                    )
                }
                correlations.append(correlation)
        
        return correlations
    
    def correlate_all_devices(self, time_window: int = 60) -> Dict[str, List[Dict]]:
        """Correlate data for all devices"""
        energy_data = self.load_energy_data()
        
        # Get unique device IDs
        device_ids = set(e['device_id'] for e in energy_data)
        
        all_correlations = {}
        for device_id in device_ids:
            correlations = self.correlate_by_device(device_id, time_window)
            all_correlations[device_id] = correlations
        
        return all_correlations
    
    def _calculate_correlation_score(self, energy_data: Dict, 
                                     logs: List[Dict]) -> float:
        """
        Calculate correlation score between energy data and logs
        Higher score indicates stronger correlation/anomaly
        """
        score = 0.0
        
        # Factor 1: Power consumption level
        power = energy_data.get('power_consumption', 0)
        base_power = 10.0  # Average baseline
        power_deviation = abs(power - base_power) / base_power
        score += power_deviation * 10
        
        # Factor 2: Critical/Error logs
        critical_logs = sum(1 for log in logs if log['level'] in ['ERROR', 'CRITICAL'])
        score += critical_logs * 5
        
        # Factor 3: Suspicious events
        suspicious_keywords = ['failed', 'unauthorized', 'unusual', 'attack', 
                              'malformed', 'scanning']
        for log in logs:
            event = log.get('event', '').lower()
            if any(keyword in event for keyword in suspicious_keywords):
                score += 3
        
        return round(score, 2)
    
    def detect_anomalies(self, correlations: Dict[str, List[Dict]], 
                        threshold: float = None) -> List[Dict]:
        """
        Detect anomalies based on correlation scores
        
        Args:
            correlations: Correlation data from correlate_all_devices()
            threshold: Custom threshold for anomaly detection
        """
        if threshold is None:
            threshold = self.anomaly_threshold
        
        anomalies = []
        
        for device_id, device_correlations in correlations.items():
            if not device_correlations:
                continue
                
            # Calculate statistics
            scores = [c['correlation_score'] for c in device_correlations]
            mean_score = np.mean(scores)
            std_score = np.std(scores)
            
            # Detect anomalies (scores beyond threshold standard deviations)
            for correlation in device_correlations:
                score = correlation['correlation_score']
                
                if std_score > 0:
                    z_score = (score - mean_score) / std_score
                else:
                    # When all scores are identical, check absolute threshold
                    z_score = 0
                    if score < 20:  # No anomaly if score is low and uniform
                        continue
                
                if abs(z_score) > threshold or score > 20:
                    anomaly = {
                        'timestamp': correlation['timestamp'],
                        'device_id': device_id,
                        'correlation_score': score,
                        'z_score': round(z_score, 2),
                        'energy_data': correlation['energy_data'],
                        'related_logs': correlation['related_logs'],
                        'severity': self._determine_severity(score, z_score)
                    }
                    anomalies.append(anomaly)
        
        return anomalies
    
    def _determine_severity(self, score: float, z_score: float) -> str:
        """Determine severity level of anomaly"""
        if score > 30 or abs(z_score) > 3:
            return "CRITICAL"
        elif score > 20 or abs(z_score) > 2.5:
            return "HIGH"
        elif score > 10 or abs(z_score) > 2:
            return "MEDIUM"
        else:
            return "LOW"
    
    def generate_correlation_report(self, anomalies: List[Dict]) -> str:
        """Generate a report of detected anomalies"""
        report = []
        report.append("=" * 80)
        report.append("IoT ENERGY-LOG CORRELATION REPORT")
        report.append(f"Generated: {datetime.now().isoformat()}")
        report.append("=" * 80)
        report.append("")
        
        if not anomalies:
            report.append("No anomalies detected.")
        else:
            report.append(f"Total Anomalies Detected: {len(anomalies)}")
            report.append("")
            
            # Group by severity
            severity_counts = {}
            for anomaly in anomalies:
                severity = anomaly['severity']
                severity_counts[severity] = severity_counts.get(severity, 0) + 1
            
            report.append("Anomalies by Severity:")
            for severity in ['CRITICAL', 'HIGH', 'MEDIUM', 'LOW']:
                if severity in severity_counts:
                    report.append(f"  {severity}: {severity_counts[severity]}")
            report.append("")
            
            # Detailed anomalies
            report.append("Detailed Anomaly List:")
            report.append("-" * 80)
            
            for i, anomaly in enumerate(anomalies, 1):
                report.append(f"\n{i}. [{anomaly['severity']}] {anomaly['device_id']}")
                report.append(f"   Timestamp: {anomaly['timestamp']}")
                report.append(f"   Correlation Score: {anomaly['correlation_score']}")
                report.append(f"   Z-Score: {anomaly['z_score']}")
                report.append(f"   Power Consumption: {anomaly['energy_data']['power_consumption']} W")
                
                # Related suspicious logs
                suspicious_logs = [
                    log for log in anomaly['related_logs']
                    if log['level'] in ['ERROR', 'CRITICAL', 'WARNING']
                ]
                if suspicious_logs:
                    report.append(f"   Suspicious Logs:")
                    for log in suspicious_logs[:3]:  # Show first 3
                        report.append(f"     - [{log['level']}] {log['event']}")
        
        report.append("\n" + "=" * 80)
        return "\n".join(report)
    
    def save_anomalies(self, anomalies: List[Dict], 
                      filename: str = "data/logs/anomalies.json"):
        """Save detected anomalies to file"""
        os.makedirs(os.path.dirname(filename), exist_ok=True)
        
        with open(filename, 'w') as f:
            json.dump(anomalies, f, indent=2)
        
        return filename


if __name__ == "__main__":
    engine = CorrelationEngine()
    
    print("Running correlation analysis...")
    correlations = engine.correlate_all_devices(time_window=60)
    
    print("Detecting anomalies...")
    anomalies = engine.detect_anomalies(correlations)
    
    print(f"\nFound {len(anomalies)} anomalies")
    
    if anomalies:
        report = engine.generate_correlation_report(anomalies)
        print(report)
        
        filename = engine.save_anomalies(anomalies)
        print(f"\nAnomalies saved to: {filename}")
