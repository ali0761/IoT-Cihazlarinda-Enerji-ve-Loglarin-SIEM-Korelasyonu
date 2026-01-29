#!/usr/bin/env python3
"""
Quick functional test for the IoT Energy and Log Correlation System
"""

import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from energy_monitor import EnergyMonitor, initialize_demo_devices
from log_generator import LogGenerator
from correlation_engine import CorrelationEngine
from anomaly_detection import HybridDetector, RuleBasedDetector
from siem_integration import LocalSIEMSimulator


def test_energy_monitor():
    """Test energy monitoring functionality"""
    print("\n[TEST] Energy Monitor...")
    monitor = EnergyMonitor()
    monitor.add_device("test_001", "test_sensor", 5.0)
    
    data = monitor.collect_energy_data()
    assert len(data) == 1
    assert data[0]['device_id'] == "test_001"
    assert 'power_consumption' in data[0]
    print("  ✓ Energy monitor working correctly")


def test_log_generator():
    """Test log generation functionality"""
    print("\n[TEST] Log Generator...")
    log_gen = LogGenerator()
    
    devices = [{"device_id": "test_001", "device_type": "test_sensor"}]
    logs = log_gen.generate_logs_for_devices(devices)
    
    assert len(logs) == 1
    assert logs[0]['device_id'] == "test_001"
    assert 'event' in logs[0]
    print("  ✓ Log generator working correctly")


def test_correlation_engine():
    """Test correlation engine"""
    print("\n[TEST] Correlation Engine...")
    
    # Create test data
    monitor = EnergyMonitor()
    monitor.add_device("test_001", "test_sensor", 5.0)
    energy_data = monitor.collect_energy_data()
    monitor.save_energy_data(energy_data)
    
    log_gen = LogGenerator()
    devices = [{"device_id": "test_001", "device_type": "test_sensor"}]
    logs = log_gen.generate_logs_for_devices(devices)
    log_gen.save_logs(logs, format="json")
    
    # Test correlation
    engine = CorrelationEngine()
    correlations = engine.correlate_by_device("test_001", time_window=300)
    
    assert isinstance(correlations, list)
    print(f"  ✓ Correlation engine created {len(correlations)} correlations")


def test_anomaly_detection():
    """Test anomaly detection"""
    print("\n[TEST] Anomaly Detection...")
    
    detector = RuleBasedDetector()
    
    # Test with normal data
    normal_energy = {'power_consumption': 5.0}
    normal_logs = [{'level': 'INFO', 'event': 'Normal event'}]
    
    triggered = detector.check_rules(normal_energy, normal_logs)
    assert isinstance(triggered, list)
    print(f"  ✓ Normal data: {len(triggered)} rules triggered (expected: 0)")
    
    # Test with anomalous data
    anomalous_energy = {'power_consumption': 35.0}
    anomalous_logs = [
        {'level': 'CRITICAL', 'event': 'Multiple failed authentication attempts'}
    ]
    
    triggered = detector.check_rules(anomalous_energy, anomalous_logs)
    assert len(triggered) > 0
    print(f"  ✓ Anomalous data: {len(triggered)} rules triggered (expected: >0)")


def test_siem_integration():
    """Test SIEM integration"""
    print("\n[TEST] SIEM Integration...")
    
    siem = LocalSIEMSimulator()
    
    # Test normal event
    normal_event = {
        'device_id': 'test_001',
        'level': 'INFO',
        'event': 'Normal operation'
    }
    
    alert = siem.process_event(normal_event)
    print(f"  ✓ Normal event processed (alert: {alert is not None})")
    
    # Test critical event
    critical_event = {
        'device_id': 'test_001',
        'level': 'CRITICAL',
        'event': 'Security breach detected'
    }
    
    alert = siem.process_event(critical_event)
    assert alert is not None
    print(f"  ✓ Critical event generated alert: {alert['alert_id']}")


def run_all_tests():
    """Run all tests"""
    print("="*80)
    print("IoT Energy and Log Correlation System - Functional Tests")
    print("="*80)
    
    try:
        test_energy_monitor()
        test_log_generator()
        test_correlation_engine()
        test_anomaly_detection()
        test_siem_integration()
        
        print("\n" + "="*80)
        print("ALL TESTS PASSED ✓")
        print("="*80)
        return True
        
    except AssertionError as e:
        print(f"\n✗ TEST FAILED: {e}")
        return False
    except Exception as e:
        print(f"\n✗ ERROR: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
