"""
Log Generator Module for IoT Devices
Generates system and security logs for IoT devices
"""

import time
import random
import json
import os
from datetime import datetime
from typing import Dict, List


class LogGenerator:
    """Generates logs for IoT devices"""
    
    LOG_LEVELS = ["INFO", "WARNING", "ERROR", "CRITICAL"]
    
    NORMAL_EVENTS = [
        "Device started successfully",
        "Sensor reading collected",
        "Data transmitted to gateway",
        "Device configuration updated",
        "Heartbeat signal sent",
        "Firmware check completed",
        "Network connection established",
        "Battery status checked"
    ]
    
    SUSPICIOUS_EVENTS = [
        "Multiple failed authentication attempts",
        "Unauthorized access attempt detected",
        "Unusual network traffic pattern",
        "Configuration change from unknown source",
        "Repeated connection failures",
        "Port scanning detected",
        "Malformed packet received",
        "Firmware modification attempt"
    ]
    
    def __init__(self, data_dir: str = "data/logs"):
        self.data_dir = data_dir
        self.ensure_data_dir()
        self.anomaly_devices = set()
        
    def ensure_data_dir(self):
        """Ensure data directory exists"""
        os.makedirs(self.data_dir, exist_ok=True)
        
    def set_device_anomaly(self, device_id: str, enabled: bool):
        """Set device to generate anomalous logs"""
        if enabled:
            self.anomaly_devices.add(device_id)
        else:
            self.anomaly_devices.discard(device_id)
    
    def generate_log(self, device_id: str, device_type: str) -> Dict:
        """Generate a log entry for a device"""
        timestamp = datetime.now().isoformat()
        
        # Check if device should generate anomalous logs
        is_anomalous = device_id in self.anomaly_devices
        
        if is_anomalous and random.random() < 0.7:
            # 70% chance of suspicious event if in anomaly mode
            event = random.choice(self.SUSPICIOUS_EVENTS)
            level = random.choice(["WARNING", "ERROR", "CRITICAL"])
        else:
            # Normal event
            event = random.choice(self.NORMAL_EVENTS)
            level = random.choice(["INFO", "INFO", "INFO", "WARNING"])
        
        log_entry = {
            "timestamp": timestamp,
            "device_id": device_id,
            "device_type": device_type,
            "level": level,
            "event": event,
            "source_ip": f"192.168.1.{random.randint(10, 250)}",
            "destination_ip": f"10.0.0.{random.randint(1, 100)}"
        }
        
        return log_entry
    
    def generate_logs_for_devices(self, devices: List[Dict]) -> List[Dict]:
        """Generate logs for multiple devices"""
        logs = []
        for device in devices:
            log = self.generate_log(device['device_id'], device['device_type'])
            logs.append(log)
        return logs
    
    def save_logs(self, logs: List[Dict], format: str = "json"):
        """Save logs to file"""
        timestamp = datetime.now().strftime("%Y%m%d")
        
        if format == "json":
            filename = f"{self.data_dir}/iot_logs_{timestamp}.json"
            self._save_json_logs(filename, logs)
        else:
            filename = f"{self.data_dir}/iot_logs_{timestamp}.log"
            self._save_text_logs(filename, logs)
            
        return filename
    
    def _save_json_logs(self, filename: str, logs: List[Dict]):
        """Save logs in JSON format"""
        existing_logs = []
        if os.path.exists(filename):
            with open(filename, 'r') as f:
                try:
                    existing_logs = json.load(f)
                except json.JSONDecodeError:
                    existing_logs = []
        
        existing_logs.extend(logs)
        
        with open(filename, 'w') as f:
            json.dump(existing_logs, f, indent=2)
    
    def _save_text_logs(self, filename: str, logs: List[Dict]):
        """Save logs in text format (Wazuh compatible)"""
        with open(filename, 'a') as f:
            for log in logs:
                log_line = f"{log['timestamp']} {log['level']} [{log['device_id']}] {log['event']} src={log['source_ip']} dst={log['destination_ip']}\n"
                f.write(log_line)


def start_log_generation(devices: List[Dict], interval: int = 5):
    """Start continuous log generation"""
    log_gen = LogGenerator()
    
    print(f"Starting log generation for {len(devices)} devices...")
    
    try:
        while True:
            logs = log_gen.generate_logs_for_devices(devices)
            
            # Save in both formats
            json_file = log_gen.save_logs(logs, format="json")
            text_file = log_gen.save_logs(logs, format="text")
            
            print(f"[{datetime.now()}] Generated {len(logs)} logs -> {json_file}, {text_file}")
            time.sleep(interval)
    except KeyboardInterrupt:
        print("\nLog generation stopped.")


if __name__ == "__main__":
    # Demo devices
    devices = [
        {"device_id": "sensor_001", "device_type": "temperature_sensor"},
        {"device_id": "sensor_002", "device_type": "humidity_sensor"},
        {"device_id": "sensor_003", "device_type": "motion_sensor"},
        {"device_id": "actuator_001", "device_type": "smart_light"},
        {"device_id": "actuator_002", "device_type": "smart_thermostat"},
        {"device_id": "camera_001", "device_type": "security_camera"}
    ]
    
    start_log_generation(devices, interval=5)
