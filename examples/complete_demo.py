#!/usr/bin/env python3
"""
Example: Complete system demonstration
Shows all major features of the IoT Energy and Log Correlation system
"""

import sys
import os
import time
from datetime import datetime

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from energy_monitor import EnergyMonitor, initialize_demo_devices
from log_generator import LogGenerator
from correlation_engine import CorrelationEngine
from anomaly_detection import HybridDetector
from siem_integration import LocalSIEMSimulator


def print_section(title):
    """Print section header"""
    print("\n" + "="*80)
    print(f"  {title}")
    print("="*80)


def example_1_basic_monitoring():
    """Example 1: Basic energy monitoring and log generation"""
    print_section("Example 1: Basic Monitoring")
    
    # Initialize energy monitor
    monitor = EnergyMonitor()
    monitor.add_device("temp_sensor_01", "temperature_sensor", 2.5)
    monitor.add_device("camera_01", "security_camera", 15.0)
    
    # Collect energy data
    energy_data = monitor.collect_energy_data()
    print(f"\nCollected energy data from {len(energy_data)} devices:")
    for data in energy_data:
        print(f"  - {data['device_id']}: {data['power_consumption']}W")
    
    # Initialize log generator
    log_gen = LogGenerator()
    devices = [
        {"device_id": "temp_sensor_01", "device_type": "temperature_sensor"},
        {"device_id": "camera_01", "device_type": "security_camera"}
    ]
    
    # Generate logs
    logs = log_gen.generate_logs_for_devices(devices)
    print(f"\nGenerated {len(logs)} log entries:")
    for log in logs:
        print(f"  - {log['device_id']}: [{log['level']}] {log['event']}")


def example_2_correlation():
    """Example 2: Correlation analysis"""
    print_section("Example 2: Correlation Analysis")
    
    # Setup
    monitor = EnergyMonitor()
    initialize_demo_devices(monitor)
    log_gen = LogGenerator()
    
    devices = [
        {"device_id": "sensor_001", "device_type": "temperature_sensor"},
        {"device_id": "camera_001", "device_type": "security_camera"}
    ]
    
    # Collect data
    print("\nCollecting data...")
    energy_data = monitor.collect_energy_data()
    monitor.save_energy_data(energy_data)
    
    logs = log_gen.generate_logs_for_devices(devices)
    log_gen.save_logs(logs, format="json")
    
    # Correlate
    print("Running correlation analysis...")
    engine = CorrelationEngine()
    correlations = engine.correlate_all_devices(time_window=300)
    
    print(f"\nCorrelation Results:")
    for device_id, device_corr in correlations.items():
        if device_corr:
            scores = [c['correlation_score'] for c in device_corr]
            avg_score = sum(scores) / len(scores) if scores else 0
            print(f"  - {device_id}: {len(device_corr)} correlations, avg score: {avg_score:.2f}")


def example_3_anomaly_detection():
    """Example 3: Anomaly detection with rules"""
    print_section("Example 3: Anomaly Detection")
    
    from anomaly_detection import RuleBasedDetector
    
    detector = RuleBasedDetector()
    
    # Test normal scenario
    print("\nTest 1: Normal Operation")
    normal_energy = {
        'power_consumption': 5.0,
        'cpu_usage': 30.0,
        'memory_usage': 40.0
    }
    normal_logs = [
        {'level': 'INFO', 'event': 'Sensor reading collected'}
    ]
    
    triggered = detector.check_rules(normal_energy, normal_logs)
    print(f"  Rules triggered: {len(triggered)}")
    if not triggered:
        print("  ✓ No anomalies detected (as expected)")
    
    # Test anomalous scenario
    print("\nTest 2: Anomalous Activity")
    anomalous_energy = {
        'power_consumption': 40.0,
        'cpu_usage': 95.0,
        'memory_usage': 85.0
    }
    anomalous_logs = [
        {'level': 'CRITICAL', 'event': 'Multiple failed authentication attempts'},
        {'level': 'ERROR', 'event': 'Unauthorized access attempt detected'}
    ]
    
    triggered = detector.check_rules(anomalous_energy, anomalous_logs)
    print(f"  Rules triggered: {len(triggered)}")
    for rule in triggered:
        print(f"    - [{rule['severity']}] {rule['name']}: {rule['description']}")


def example_4_siem_integration():
    """Example 4: SIEM integration"""
    print_section("Example 4: SIEM Integration")
    
    siem = LocalSIEMSimulator()
    
    print("\nProcessing events...")
    
    # Normal event
    event1 = {
        'device_id': 'sensor_001',
        'level': 'INFO',
        'event': 'Device started successfully'
    }
    alert1 = siem.process_event(event1)
    print(f"  Event 1: {'Alert generated' if alert1 else 'No alert'}")
    
    # Critical event
    event2 = {
        'device_id': 'camera_001',
        'level': 'CRITICAL',
        'event': 'Multiple failed authentication attempts'
    }
    alert2 = siem.process_event(event2)
    print(f"  Event 2: Alert generated - {alert2['alert_id']}")
    print(f"    Severity: {alert2['severity']}")
    print(f"    Reason: {alert2['reason']}")
    
    # Get all alerts
    all_alerts = siem.get_recent_alerts()
    print(f"\nTotal alerts in SIEM: {len(all_alerts)}")


def main():
    """Run all examples"""
    print("\n" + "="*80)
    print("  IoT Energy and Log Correlation - Examples")
    print("  Demonstrating system capabilities")
    print("="*80)
    
    try:
        example_1_basic_monitoring()
        time.sleep(1)
        
        example_2_correlation()
        time.sleep(1)
        
        example_3_anomaly_detection()
        time.sleep(1)
        
        example_4_siem_integration()
        
        print("\n" + "="*80)
        print("  All examples completed successfully!")
        print("="*80 + "\n")
        
    except KeyboardInterrupt:
        print("\n\nExamples interrupted by user.")
    except Exception as e:
        print(f"\n\nError: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
