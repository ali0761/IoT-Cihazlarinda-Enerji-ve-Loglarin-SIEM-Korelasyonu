"""
Energy Monitor Module for IoT Devices
Simulates and monitors energy consumption of IoT devices
"""

import time
import random
import json
import os
from datetime import datetime
from typing import Dict, List
import psutil


class IoTDevice:
    """Represents an IoT device with energy monitoring capabilities"""
    
    def __init__(self, device_id: str, device_type: str, base_power: float):
        self.device_id = device_id
        self.device_type = device_type
        self.base_power = base_power  # in watts
        self.is_active = True
        self.anomaly_mode = False
        
    def get_current_power(self) -> float:
        """Get current power consumption with some variance"""
        variance = random.uniform(-0.1, 0.1)
        power = self.base_power * (1 + variance)
        
        # Simulate anomaly - sudden spike in power consumption
        if self.anomaly_mode:
            power *= random.uniform(2.0, 4.0)
            
        return round(power, 2)
    
    def set_anomaly_mode(self, enabled: bool):
        """Enable/disable anomaly simulation"""
        self.anomaly_mode = enabled


class EnergyMonitor:
    """Monitors energy consumption of multiple IoT devices"""
    
    def __init__(self, data_dir: str = "data/energy_data"):
        self.devices: List[IoTDevice] = []
        self.data_dir = data_dir
        self.ensure_data_dir()
        
    def ensure_data_dir(self):
        """Ensure data directory exists"""
        os.makedirs(self.data_dir, exist_ok=True)
        
    def add_device(self, device_id: str, device_type: str, base_power: float):
        """Add a new IoT device to monitor"""
        device = IoTDevice(device_id, device_type, base_power)
        self.devices.append(device)
        return device
        
    def get_device(self, device_id: str) -> IoTDevice:
        """Get device by ID"""
        for device in self.devices:
            if device.device_id == device_id:
                return device
        return None
        
    def collect_energy_data(self) -> List[Dict]:
        """Collect energy data from all devices"""
        timestamp = datetime.now().isoformat()
        energy_data = []
        
        for device in self.devices:
            if device.is_active:
                data = {
                    "timestamp": timestamp,
                    "device_id": device.device_id,
                    "device_type": device.device_type,
                    "power_consumption": device.get_current_power(),
                    "cpu_usage": psutil.cpu_percent(interval=0.1),
                    "memory_usage": psutil.virtual_memory().percent
                }
                energy_data.append(data)
                
        return energy_data
    
    def save_energy_data(self, data: List[Dict]):
        """Save energy data to file"""
        timestamp = datetime.now().strftime("%Y%m%d")
        filename = f"{self.data_dir}/energy_data_{timestamp}.json"
        
        # Append to existing file or create new
        existing_data = []
        if os.path.exists(filename):
            with open(filename, 'r') as f:
                try:
                    existing_data = json.load(f)
                except json.JSONDecodeError:
                    existing_data = []
        
        existing_data.extend(data)
        
        with open(filename, 'w') as f:
            json.dump(existing_data, f, indent=2)
            
        return filename
    
    def start_monitoring(self, interval: int = 5):
        """Start continuous monitoring (blocking)"""
        print(f"Starting energy monitoring for {len(self.devices)} devices...")
        try:
            while True:
                data = self.collect_energy_data()
                filename = self.save_energy_data(data)
                print(f"[{datetime.now()}] Collected energy data: {len(data)} readings -> {filename}")
                time.sleep(interval)
        except KeyboardInterrupt:
            print("\nMonitoring stopped.")


def initialize_demo_devices(monitor: EnergyMonitor):
    """Initialize demo IoT devices"""
    # Smart sensors
    monitor.add_device("sensor_001", "temperature_sensor", 2.5)
    monitor.add_device("sensor_002", "humidity_sensor", 2.0)
    monitor.add_device("sensor_003", "motion_sensor", 1.5)
    
    # Smart actuators
    monitor.add_device("actuator_001", "smart_light", 10.0)
    monitor.add_device("actuator_002", "smart_thermostat", 5.0)
    
    # Smart cameras
    monitor.add_device("camera_001", "security_camera", 15.0)
    
    return monitor


if __name__ == "__main__":
    monitor = EnergyMonitor()
    initialize_demo_devices(monitor)
    
    # Simulate an anomaly on one device after 30 seconds
    import threading
    def trigger_anomaly():
        time.sleep(30)
        device = monitor.get_device("camera_001")
        if device:
            device.set_anomaly_mode(True)
            print("\n[ALERT] Anomaly triggered on camera_001")
    
    threading.Thread(target=trigger_anomaly, daemon=True).start()
    
    monitor.start_monitoring(interval=5)
