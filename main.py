"""
Main Application - IoT Energy and Log Correlation with SIEM
Integrates all components for hybrid attack detection
"""

import sys
import os
import time
import argparse
import threading
from datetime import datetime

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from energy_monitor import EnergyMonitor, initialize_demo_devices
from log_generator import LogGenerator
from correlation_engine import CorrelationEngine
from anomaly_detection import HybridDetector
from siem_integration import LocalSIEMSimulator


class IoTSecuritySystem:
    """Main IoT Security System integrating all components"""
    
    def __init__(self):
        self.energy_monitor = EnergyMonitor()
        self.log_generator = LogGenerator()
        self.correlation_engine = CorrelationEngine()
        self.anomaly_detector = HybridDetector()
        self.siem = LocalSIEMSimulator()
        
        self.devices = []
        self.running = False
        
    def initialize_devices(self):
        """Initialize IoT devices"""
        # Add devices to energy monitor
        initialize_demo_devices(self.energy_monitor)
        
        # Create device list for log generator
        self.devices = [
            {"device_id": "sensor_001", "device_type": "temperature_sensor"},
            {"device_id": "sensor_002", "device_type": "humidity_sensor"},
            {"device_id": "sensor_003", "device_type": "motion_sensor"},
            {"device_id": "actuator_001", "device_type": "smart_light"},
            {"device_id": "actuator_002", "device_type": "smart_thermostat"},
            {"device_id": "camera_001", "device_type": "security_camera"}
        ]
        
        print(f"Initialized {len(self.devices)} IoT devices")
    
    def collect_data(self):
        """Collect energy data and generate logs"""
        # Collect energy data
        energy_data = self.energy_monitor.collect_energy_data()
        self.energy_monitor.save_energy_data(energy_data)
        
        # Generate logs
        logs = self.log_generator.generate_logs_for_devices(self.devices)
        self.log_generator.save_logs(logs, format="json")
        self.log_generator.save_logs(logs, format="text")
        
        # Send logs to SIEM
        for log in logs:
            alert = self.siem.process_event(log)
            if alert:
                print(f"  [SIEM ALERT] {alert['alert_id']}: {alert['reason']}")
        
        return len(energy_data), len(logs)
    
    def analyze_correlations(self):
        """Analyze correlations and detect anomalies"""
        print("\n" + "="*80)
        print("RUNNING CORRELATION ANALYSIS")
        print("="*80)
        
        # Get correlations
        correlations = self.correlation_engine.correlate_all_devices(time_window=300)
        
        total_correlations = sum(len(corr) for corr in correlations.values())
        print(f"Generated {total_correlations} correlation points")
        
        # Detect anomalies using correlation scores
        correlation_anomalies = self.correlation_engine.detect_anomalies(correlations)
        print(f"Correlation-based anomalies: {len(correlation_anomalies)}")
        
        # Detect anomalies using hybrid detector (rules only for now)
        all_correlation_list = []
        for device_id, device_correlations in correlations.items():
            all_correlation_list.extend(device_correlations)
        
        hybrid_results = self.anomaly_detector.detect_anomalies(
            all_correlation_list,
            use_ml=False,  # Skip ML if not trained
            use_rules=True
        )
        
        rule_anomalies = hybrid_results['rule_anomalies']
        print(f"Rule-based anomalies: {len(rule_anomalies)}")
        
        # Combine all anomalies
        all_anomalies = correlation_anomalies + rule_anomalies
        
        if all_anomalies:
            report = self.correlation_engine.generate_correlation_report(all_anomalies)
            print("\n" + report)
            
            # Save anomalies
            filename = self.correlation_engine.save_anomalies(all_anomalies)
            print(f"\nAnomalies saved to: {filename}")
        
        return all_anomalies
    
    def simulate_attack(self, device_id: str = "camera_001", duration: int = 60):
        """Simulate an attack on a device"""
        print(f"\n[SIMULATION] Starting attack simulation on {device_id} for {duration}s")
        
        # Enable anomaly mode on device
        device = self.energy_monitor.get_device(device_id)
        if device:
            device.set_anomaly_mode(True)
        
        # Enable anomalous logs
        self.log_generator.set_device_anomaly(device_id, True)
        
        # Wait for duration
        time.sleep(duration)
        
        # Disable anomaly mode
        if device:
            device.set_anomaly_mode(False)
        self.log_generator.set_device_anomaly(device_id, False)
        
        print(f"[SIMULATION] Attack simulation ended on {device_id}")
    
    def monitoring_loop(self, interval: int = 10, analysis_interval: int = 60):
        """Main monitoring loop"""
        self.running = True
        iteration = 0
        
        print(f"\n{'='*80}")
        print("STARTING IoT SECURITY MONITORING SYSTEM")
        print(f"{'='*80}")
        print(f"Data collection interval: {interval}s")
        print(f"Analysis interval: {analysis_interval}s")
        print(f"{'='*80}\n")
        
        try:
            while self.running:
                iteration += 1
                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                
                # Collect data
                energy_count, log_count = self.collect_data()
                print(f"[{timestamp}] Iteration {iteration}: Collected {energy_count} energy readings, {log_count} logs")
                
                # Run analysis periodically
                if iteration % (analysis_interval // interval) == 0:
                    self.analyze_correlations()
                
                time.sleep(interval)
                
        except KeyboardInterrupt:
            print("\n\nStopping monitoring...")
            self.running = False
    
    def run_demo(self):
        """Run a demonstration of the system"""
        print("\n" + "="*80)
        print("IoT ENERGY AND LOG CORRELATION DEMO")
        print("="*80 + "\n")
        
        # Initialize devices
        self.initialize_devices()
        
        # Start monitoring in background
        monitor_thread = threading.Thread(
            target=self.monitoring_loop,
            args=(10, 60),
            daemon=True
        )
        monitor_thread.start()
        
        # Wait a bit for initial data collection
        time.sleep(15)
        
        # Simulate attack
        attack_thread = threading.Thread(
            target=self.simulate_attack,
            args=("camera_001", 45),
            daemon=True
        )
        attack_thread.start()
        
        # Run for 2 minutes total
        try:
            time.sleep(120)
        except KeyboardInterrupt:
            pass
        
        self.running = False
        print("\nDemo completed!")


def main():
    parser = argparse.ArgumentParser(
        description='IoT Energy and Log Correlation with SIEM'
    )
    parser.add_argument(
        '--mode',
        choices=['demo', 'monitor', 'analyze'],
        default='demo',
        help='Operation mode'
    )
    parser.add_argument(
        '--interval',
        type=int,
        default=10,
        help='Data collection interval in seconds'
    )
    parser.add_argument(
        '--analysis-interval',
        type=int,
        default=60,
        help='Analysis interval in seconds'
    )
    
    args = parser.parse_args()
    
    system = IoTSecuritySystem()
    
    if args.mode == 'demo':
        system.run_demo()
    elif args.mode == 'monitor':
        system.initialize_devices()
        system.monitoring_loop(args.interval, args.analysis_interval)
    elif args.mode == 'analyze':
        print("Running one-time analysis...")
        system.analyze_correlations()


if __name__ == "__main__":
    main()
