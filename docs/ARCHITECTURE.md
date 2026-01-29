# Architecture Documentation

## System Overview

The IoT Energy and Log Correlation with SIEM system is a hybrid attack detection system that correlates energy consumption data from IoT devices with their system logs to detect security anomalies.

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                         IoT Devices                             │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐      │
│  │ Sensor 1 │  │ Sensor 2 │  │Actuator 1│  │ Camera 1 │ ...  │
│  └─────┬────┘  └─────┬────┘  └─────┬────┘  └─────┬────┘      │
└────────┼─────────────┼─────────────┼─────────────┼────────────┘
         │             │             │             │
         ▼             ▼             ▼             ▼
┌─────────────────────────────────────────────────────────────────┐
│                    Data Collection Layer                         │
│  ┌──────────────────────┐      ┌──────────────────────┐        │
│  │  Energy Monitor      │      │   Log Generator      │        │
│  │  - Power readings    │      │   - System logs      │        │
│  │  - CPU/Memory usage  │      │   - Security events  │        │
│  └──────────┬───────────┘      └──────────┬───────────┘        │
└─────────────┼─────────────────────────────┼────────────────────┘
              │                             │
              ▼                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                      Data Storage Layer                          │
│  ┌──────────────────────┐      ┌──────────────────────┐        │
│  │  data/energy_data/   │      │    data/logs/        │        │
│  │  - JSON files        │      │    - JSON & text     │        │
│  └──────────────────────┘      └──────────────────────┘        │
└─────────────────────────┬───────────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────────┐
│                   Correlation Engine                             │
│  - Time-based correlation (configurable window)                 │
│  - Device-specific correlation                                  │
│  - Correlation score calculation                                │
│  - Statistical analysis                                         │
└──────────────────────────┬──────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│                 Anomaly Detection Layer                          │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐│
│  │  Correlation    │  │   Rule-Based    │  │   ML-Based      ││
│  │  Score Based    │  │   Detection     │  │   (Isolation    ││
│  │  Detection      │  │   (4 rules)     │  │    Forest)      ││
│  └────────┬────────┘  └────────┬────────┘  └────────┬────────┘│
│           │                    │                     │         │
│           └────────────────────┼─────────────────────┘         │
│                                ▼                               │
│                     ┌──────────────────────┐                   │
│                     │  Hybrid Detector     │                   │
│                     │  (Combines all)      │                   │
│                     └──────────┬───────────┘                   │
└────────────────────────────────┼───────────────────────────────┘
                                 │
                                 ▼
┌─────────────────────────────────────────────────────────────────┐
│                    SIEM Integration Layer                        │
│  ┌──────────────────────┐      ┌──────────────────────┐        │
│  │  Local Simulator     │      │   Wazuh SIEM         │        │
│  │  - Event processing  │      │   - API integration  │        │
│  │  - Alert generation  │      │   - Real-time alerts │        │
│  └──────────────────────┘      └──────────────────────┘        │
└─────────────────────────────────────────────────────────────────┘
```

## Core Components

### 1. Energy Monitor (`src/energy_monitor/`)

**Purpose**: Monitor and collect energy consumption data from IoT devices.

**Key Classes**:
- `IoTDevice`: Represents an IoT device with energy monitoring
- `EnergyMonitor`: Manages multiple devices and collects data

**Features**:
- Simulates realistic power consumption with variance
- Tracks CPU and memory usage
- Supports anomaly mode simulation
- Periodic data collection and storage

**Data Output**:
```json
{
  "timestamp": "ISO-8601",
  "device_id": "string",
  "device_type": "string",
  "power_consumption": "float (watts)",
  "cpu_usage": "float (percent)",
  "memory_usage": "float (percent)"
}
```

### 2. Log Generator (`src/log_generator/`)

**Purpose**: Generate realistic system and security logs for IoT devices.

**Key Classes**:
- `LogGenerator`: Generates logs with configurable anomaly modes

**Features**:
- Normal and suspicious event generation
- Multiple severity levels (INFO, WARNING, ERROR, CRITICAL)
- JSON and text format output (Wazuh compatible)
- Configurable anomaly simulation

**Data Output**:
```json
{
  "timestamp": "ISO-8601",
  "device_id": "string",
  "device_type": "string",
  "level": "string",
  "event": "string",
  "source_ip": "string",
  "destination_ip": "string"
}
```

### 3. Correlation Engine (`src/correlation_engine/`)

**Purpose**: Correlate energy data with logs to find patterns.

**Key Classes**:
- `CorrelationEngine`: Main correlation logic

**Features**:
- Time-window based correlation (default: 60s)
- Device-specific and global correlation
- Correlation score calculation:
  - Power consumption deviation
  - Critical log count
  - Suspicious event keywords
- Statistical anomaly detection (Z-score)
- Report generation

**Correlation Score Calculation**:
```python
score = 0
score += |power - baseline| / baseline * 10
score += critical_log_count * 5
score += suspicious_event_count * 3
```

### 4. Anomaly Detection (`src/anomaly_detection/`)

**Purpose**: Detect anomalies using multiple methods.

#### 4.1 Rule-Based Detector

**Default Rules**:
1. High power consumption (>30W)
2. Failed authentication attempts
3. Critical errors + high power
4. Unusual network activity

**Rule Structure**:
```python
{
  'name': 'string',
  'condition': 'callable(energy_data, logs) -> bool',
  'severity': 'LOW|MEDIUM|HIGH|CRITICAL',
  'description': 'string'
}
```

#### 4.2 ML-Based Detector

**Algorithm**: Isolation Forest (sklearn)

**Features**:
- Power consumption
- CPU usage
- Memory usage
- Error/Warning/Critical log counts

**Process**:
1. Extract features from energy + log data
2. Scale features (StandardScaler)
3. Train Isolation Forest (contamination=0.1)
4. Predict: -1 = anomaly, 1 = normal
5. Generate anomaly score

#### 4.3 Hybrid Detector

Combines:
- Correlation score-based detection
- Rule-based detection
- ML-based detection (if trained)

**Confidence Levels**:
- HIGH: Detected by multiple methods
- MEDIUM: Detected by single method

### 5. SIEM Integration (`src/siem_integration/`)

**Purpose**: Integrate with SIEM systems for centralized security monitoring.

#### 5.1 Local SIEM Simulator

**Features**:
- Event processing
- Alert generation
- Alert storage (JSON)
- Severity mapping

**Use Case**: Testing and development without real Wazuh

#### 5.2 Wazuh Integration

**Features**:
- API authentication
- Event sending
- Alert retrieval
- Custom rule creation

**Requirements**: Wazuh Manager with API enabled

## Data Flow

1. **Collection Phase**:
   - Energy Monitor collects power, CPU, memory data
   - Log Generator creates system/security logs
   - Both save to `data/` directory

2. **Correlation Phase**:
   - Load energy data and logs
   - Match by device_id and timestamp
   - Calculate correlation scores
   - Identify temporal patterns

3. **Detection Phase**:
   - Apply rule-based detection
   - Apply ML detection (if trained)
   - Calculate correlation-based anomalies
   - Combine results

4. **SIEM Phase**:
   - Send events to SIEM
   - Process alerts
   - Store alerts for analysis

5. **Reporting Phase**:
   - Generate anomaly reports
   - Save to files
   - Display to user

## Configuration

### Main Config (`config/config.yml`)

```yaml
system:
  name: "IoT Energy and Log Correlation System"
  version: "1.0.0"

monitoring:
  energy:
    collection_interval: 5  # seconds
  logs:
    collection_interval: 5  # seconds

correlation:
  time_window: 60  # seconds
  anomaly_threshold: 2.0  # std deviations

anomaly_detection:
  ml:
    enabled: false  # Enable after training
    contamination: 0.1
  rules:
    enabled: true
    high_power_threshold: 30  # watts

siem:
  type: "local"  # or "wazuh"
```

## Deployment Options

### 1. Standalone Python

```bash
python main.py --mode monitor
```

**Pros**: Simple, direct control
**Cons**: Requires Python environment

### 2. Docker Container

```bash
docker build -t iot-monitor .
docker run -v ./data:/app/data iot-monitor
```

**Pros**: Isolated, reproducible
**Cons**: Requires Docker

### 3. Docker Compose (with Wazuh)

```bash
docker-compose up
```

**Pros**: Full SIEM integration, scalable
**Cons**: Resource intensive, complex setup

## Security Considerations

1. **Data Storage**: 
   - All data stored locally in `data/`
   - No sensitive data in logs by default
   - Rotate logs regularly

2. **SIEM Communication**:
   - HTTPS for Wazuh API
   - Authentication required
   - SSL verification (disable only for testing)

3. **Anomaly Detection**:
   - Multiple detection methods reduce false positives
   - Severity levels guide response priorities
   - Statistical thresholds prevent noise

## Performance Characteristics

### Resource Usage

- **Memory**: ~100-200 MB (base)
- **CPU**: <5% during collection, 10-20% during analysis
- **Disk**: ~10 MB/day (6 devices, 5s interval)

### Scalability

- **Devices**: Tested with up to 50 devices
- **Collection Interval**: Recommended 5-10 seconds
- **Analysis Interval**: Recommended 60-300 seconds

### Bottlenecks

1. **File I/O**: Use SSD for high-frequency collection
2. **Correlation Analysis**: O(n²) for device-log matching
3. **ML Training**: Requires significant data (>1000 samples)

## Extension Points

### Adding New Devices

```python
monitor.add_device(
    device_id="new_device",
    device_type="custom_type",
    base_power=10.0
)
```

### Adding Custom Rules

```python
detector.add_rule(
    name="custom_rule",
    condition=lambda e, l: custom_logic(e, l),
    severity="HIGH",
    description="Custom detection logic"
)
```

### Custom SIEM Integration

Implement `BaseSIEM` interface:
```python
class CustomSIEM:
    def process_event(self, event): ...
    def get_alerts(self): ...
```

## Future Enhancements

1. **Real-time Dashboard**: Web UI for monitoring
2. **Database Backend**: Replace JSON with PostgreSQL/MongoDB
3. **Distributed Deployment**: Multi-node support
4. **Advanced ML**: Deep learning models (LSTM, Autoencoder)
5. **Network Analysis**: Packet-level inspection
6. **Automated Response**: Active countermeasures
