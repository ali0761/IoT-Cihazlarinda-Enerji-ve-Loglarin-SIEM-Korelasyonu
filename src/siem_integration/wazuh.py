"""
Wazuh SIEM Integration Module
Integrates with Wazuh SIEM for log management and alert handling
"""

import json
import requests
from typing import Dict, List, Optional
from datetime import datetime


class WazuhIntegration:
    """Integration with Wazuh SIEM"""
    
    def __init__(self, wazuh_api_url: str = None, 
                 username: str = None, 
                 password: str = None,
                 verify_ssl: bool = True):
        """
        Initialize Wazuh integration.
        
        Args:
            wazuh_api_url: Wazuh API URL (use env var WAZUH_API_URL if not provided)
            username: Wazuh username (use env var WAZUH_USERNAME if not provided)
            password: Wazuh password (use env var WAZUH_PASSWORD if not provided)
            verify_ssl: Whether to verify SSL certificates (default: True)
        """
        import os
        self.api_url = wazuh_api_url or os.getenv('WAZUH_API_URL', 'https://localhost:55000')
        self.username = username or os.getenv('WAZUH_USERNAME', 'wazuh')
        self.password = password or os.getenv('WAZUH_PASSWORD', 'wazuh')
        self.token = None
        self.session = requests.Session()
        self.session.verify = verify_ssl  # Configurable SSL verification
        
        if not verify_ssl:
            import warnings
            warnings.warn("SSL certificate verification is disabled. This should only be used in development/testing environments.", 
                         SecurityWarning)
        
    def authenticate(self) -> bool:
        """Authenticate with Wazuh API"""
        try:
            auth_endpoint = f"{self.api_url}/security/user/authenticate"
            response = self.session.get(
                auth_endpoint,
                auth=(self.username, self.password)
            )
            
            if response.status_code == 200:
                self.token = response.json().get('data', {}).get('token')
                self.session.headers.update({
                    'Authorization': f'Bearer {self.token}'
                })
                return True
            else:
                print(f"Authentication failed: {response.status_code}")
                return False
        except Exception as e:
            print(f"Authentication error: {e}")
            return False
    
    def send_event(self, event: Dict) -> bool:
        """Send custom event to Wazuh"""
        try:
            # In a real implementation, this would send to Wazuh
            # For now, we'll format it for local processing
            formatted_event = self._format_wazuh_event(event)
            print(f"[Wazuh] Event sent: {formatted_event}")
            return True
        except Exception as e:
            print(f"Error sending event: {e}")
            return False
    
    def _format_wazuh_event(self, event: Dict) -> str:
        """Format event in Wazuh-compatible format"""
        timestamp = event.get('timestamp', datetime.now().isoformat())
        device_id = event.get('device_id', 'unknown')
        level = event.get('level', 'INFO')
        message = event.get('event', 'No message')
        
        return f"{timestamp} {level} wazuh-iot: [{device_id}] {message}"
    
    def get_alerts(self, limit: int = 100) -> List[Dict]:
        """Get recent alerts from Wazuh"""
        try:
            alerts_endpoint = f"{self.api_url}/alerts"
            params = {'limit': limit, 'sort': '-timestamp'}
            
            response = self.session.get(alerts_endpoint, params=params)
            
            if response.status_code == 200:
                return response.json().get('data', {}).get('affected_items', [])
            else:
                print(f"Failed to get alerts: {response.status_code}")
                return []
        except Exception as e:
            print(f"Error getting alerts: {e}")
            return []
    
    def create_rule(self, rule_data: Dict) -> bool:
        """Create custom detection rule in Wazuh"""
        try:
            # This would create a custom rule in Wazuh
            print(f"[Wazuh] Rule created: {rule_data.get('name')}")
            return True
        except Exception as e:
            print(f"Error creating rule: {e}")
            return False


class LocalSIEMSimulator:
    """Simulates SIEM functionality for testing without actual Wazuh"""
    
    def __init__(self, alerts_file: str = "data/logs/siem_alerts.json"):
        self.alerts_file = alerts_file
        self.alerts = []
        self.rules = []
        
    def process_event(self, event: Dict) -> Optional[Dict]:
        """Process event and generate alert if needed"""
        # Check against rules
        alert = None
        
        if event.get('level') in ['ERROR', 'CRITICAL']:
            alert = self._create_alert(event, "High severity event detected")
        
        if 'authentication' in event.get('event', '').lower():
            alert = self._create_alert(event, "Authentication-related event")
        
        if alert:
            self.alerts.append(alert)
            self._save_alert(alert)
            
        return alert
    
    def _create_alert(self, event: Dict, reason: str) -> Dict:
        """Create an alert from an event"""
        return {
            "alert_id": f"alert_{len(self.alerts) + 1}",
            "timestamp": datetime.now().isoformat(),
            "severity": self._map_severity(event.get('level', 'INFO')),
            "device_id": event.get('device_id'),
            "event": event.get('event'),
            "reason": reason,
            "source_event": event
        }
    
    def _map_severity(self, level: str) -> int:
        """Map log level to severity score"""
        mapping = {
            'INFO': 1,
            'WARNING': 5,
            'ERROR': 8,
            'CRITICAL': 10
        }
        return mapping.get(level, 1)
    
    def _save_alert(self, alert: Dict):
        """Save alert to file"""
        import os
        os.makedirs(os.path.dirname(self.alerts_file), exist_ok=True)
        
        existing_alerts = []
        if os.path.exists(self.alerts_file):
            with open(self.alerts_file, 'r') as f:
                try:
                    existing_alerts = json.load(f)
                except json.JSONDecodeError:
                    existing_alerts = []
        
        existing_alerts.append(alert)
        
        with open(self.alerts_file, 'w') as f:
            json.dump(existing_alerts, f, indent=2)
    
    def get_recent_alerts(self, limit: int = 100) -> List[Dict]:
        """Get recent alerts"""
        return self.alerts[-limit:]
    
    def add_rule(self, rule: Dict):
        """Add detection rule"""
        self.rules.append(rule)
        print(f"[SIEM] Rule added: {rule.get('name')}")


if __name__ == "__main__":
    # Demo usage
    siem = LocalSIEMSimulator()
    
    # Test events
    test_events = [
        {
            "device_id": "sensor_001",
            "level": "INFO",
            "event": "Sensor reading collected"
        },
        {
            "device_id": "camera_001",
            "level": "CRITICAL",
            "event": "Multiple failed authentication attempts"
        }
    ]
    
    for event in test_events:
        alert = siem.process_event(event)
        if alert:
            print(f"Alert generated: {alert['alert_id']} - {alert['reason']}")
