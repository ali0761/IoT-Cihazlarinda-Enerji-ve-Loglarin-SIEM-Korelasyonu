# Kullanım Kılavuzu / Usage Guide

## Hızlı Başlangıç / Quick Start

### 1. Bağımlılıkları Yükleyin / Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Demo Modunu Çalıştırın / Run Demo Mode

En basit kullanım, sistem yeteneklerini görmek için demo modunu çalıştırmaktır:

```bash
python main.py --mode demo
```

Demo modu:
- 6 IoT cihazını başlatır (sensörler, aktüatörler, kamera)
- Her 10 saniyede bir enerji ve log verisi toplar
- 30 saniye sonra bir cihazda saldırı simülasyonu başlatır
- 60 saniyede bir korelasyon analizi yapar
- Toplam 2 dakika çalışır

### 3. Sürekli İzleme Modu / Continuous Monitoring

Gerçek zamanlı izleme için:

```bash
python main.py --mode monitor --interval 10 --analysis-interval 60
```

Bu mod:
- Sürekli çalışır (Ctrl+C ile durdurun)
- Belirtilen aralıklarla veri toplar ve analiz yapar
- Tüm verileri `data/` dizinine kaydeder

### 4. Sadece Analiz / Analysis Only

Mevcut verileri analiz etmek için:

```bash
python main.py --mode analyze
```

## Modül Bazlı Kullanım / Module Usage

### Enerji İzleme / Energy Monitoring

```python
from src.energy_monitor import EnergyMonitor, initialize_demo_devices

# Monitor oluştur
monitor = EnergyMonitor()

# Demo cihazları ekle
initialize_demo_devices(monitor)

# Manuel cihaz ekleme
monitor.add_device("custom_001", "custom_sensor", base_power=5.0)

# Veri toplama
data = monitor.collect_energy_data()
monitor.save_energy_data(data)

# Sürekli izleme (blocking)
monitor.start_monitoring(interval=5)
```

### Log Üretimi / Log Generation

```python
from src.log_generator import LogGenerator

# Generator oluştur
log_gen = LogGenerator()

# Cihaz listesi
devices = [
    {"device_id": "sensor_001", "device_type": "temperature_sensor"}
]

# Log üretimi
logs = log_gen.generate_logs_for_devices(devices)

# Kaydetme
log_gen.save_logs(logs, format="json")  # JSON formatında
log_gen.save_logs(logs, format="text")  # Text formatında (Wazuh uyumlu)

# Anomali simülasyonu
log_gen.set_device_anomaly("sensor_001", enabled=True)
```

### Korelasyon Analizi / Correlation Analysis

```python
from src.correlation_engine import CorrelationEngine

# Engine oluştur
engine = CorrelationEngine()

# Tek cihaz için korelasyon
correlations = engine.correlate_by_device(
    device_id="sensor_001",
    time_window=60  # saniye
)

# Tüm cihazlar için
all_correlations = engine.correlate_all_devices(time_window=60)

# Anomali tespiti
anomalies = engine.detect_anomalies(all_correlations)

# Rapor oluşturma
report = engine.generate_correlation_report(anomalies)
print(report)

# Anomalileri kaydetme
engine.save_anomalies(anomalies)
```

### Anomali Tespiti / Anomaly Detection

#### Kural Tabanlı / Rule-Based

```python
from src.anomaly_detection import RuleBasedDetector

detector = RuleBasedDetector()

# Kural kontrolü
energy_data = {'power_consumption': 35.0}
logs = [{'level': 'CRITICAL', 'event': 'Security breach'}]

triggered_rules = detector.check_rules(energy_data, logs)

for rule in triggered_rules:
    print(f"Rule: {rule['name']}")
    print(f"Severity: {rule['severity']}")
    print(f"Description: {rule['description']}")
```

#### Makine Öğrenmesi / Machine Learning

```python
from src.anomaly_detection import MLAnomalyDetector
import numpy as np

detector = MLAnomalyDetector()

# Eğitim verisi hazırlama
training_correlations = [...]  # Korelasyon verileri
training_data = detector.prepare_training_data(training_correlations)

# Model eğitimi
detector.train(training_data, contamination=0.1)

# Model kaydetme
detector.save_model()

# Model yükleme
detector.load_model()

# Tahmin
energy_data = {'power_consumption': 40.0, 'cpu_usage': 90, 'memory_usage': 85}
logs = [...]
features = detector.extract_features(energy_data, logs)
prediction, score = detector.predict(features)

if prediction == -1:
    print(f"Anomaly detected! Score: {score}")
```

#### Hibrit Tespit / Hybrid Detection

```python
from src.anomaly_detection import HybridDetector

detector = HybridDetector()

# ML model eğitimi (opsiyonel)
# detector.train_ml_model(training_data)

# Her iki yöntemle tespit
correlations = [...]  # Korelasyon verileri
results = detector.detect_anomalies(
    correlations,
    use_ml=False,  # ML kullan (eğitilmişse)
    use_rules=True  # Kuralları kullan
)

print(f"ML Anomalies: {len(results['ml_anomalies'])}")
print(f"Rule Anomalies: {len(results['rule_anomalies'])}")
print(f"Combined: {len(results['combined_anomalies'])}")
```

### SIEM Entegrasyonu / SIEM Integration

#### Yerel Simülatör / Local Simulator

```python
from src.siem_integration import LocalSIEMSimulator

siem = LocalSIEMSimulator()

# Event işleme
event = {
    'device_id': 'camera_001',
    'level': 'CRITICAL',
    'event': 'Security breach detected'
}

alert = siem.process_event(event)
if alert:
    print(f"Alert ID: {alert['alert_id']}")
    print(f"Severity: {alert['severity']}")
    print(f"Reason: {alert['reason']}")

# Alarmları görüntüleme
recent_alerts = siem.get_recent_alerts(limit=10)
```

#### Wazuh SIEM

```python
from src.siem_integration import WazuhIntegration

# Wazuh bağlantısı
wazuh = WazuhIntegration(
    wazuh_api_url="https://localhost:55000",
    username="wazuh",
    password="wazuh"
)

# Kimlik doğrulama
if wazuh.authenticate():
    # Event gönderme
    event = {
        'timestamp': '2026-01-29T10:00:00',
        'device_id': 'sensor_001',
        'level': 'WARNING',
        'event': 'Unusual activity detected'
    }
    wazuh.send_event(event)
    
    # Alarmları al
    alerts = wazuh.get_alerts(limit=100)
```

## Docker Kullanımı / Docker Usage

### Docker Build

```bash
docker build -t iot-energy-monitor .
```

### Docker Run

```bash
docker run -it --rm \
  -v $(pwd)/data:/app/data \
  -v $(pwd)/models:/app/models \
  iot-energy-monitor \
  python main.py --mode demo
```

### Docker Compose

```bash
# Başlatma
docker-compose up -d

# Logları görüntüleme
docker-compose logs -f

# Durdurma
docker-compose down
```

## Yapılandırma / Configuration

`config/config.yml` dosyasını düzenleyerek sistemi yapılandırabilirsiniz:

```yaml
# Cihaz ekleme
devices:
  sensors:
    - id: "new_sensor_001"
      type: "pressure_sensor"
      base_power: 3.5

# İzleme aralıkları
monitoring:
  energy:
    collection_interval: 10  # saniye
  logs:
    collection_interval: 10  # saniye

# Korelasyon ayarları
correlation:
  time_window: 120  # saniye
  anomaly_threshold: 2.5  # std sapma

# Anomali tespiti
anomaly_detection:
  ml:
    enabled: true
    contamination: 0.15
```

## Veri Formatları / Data Formats

### Enerji Verisi / Energy Data

```json
{
  "timestamp": "2026-01-29T10:00:00",
  "device_id": "sensor_001",
  "device_type": "temperature_sensor",
  "power_consumption": 2.5,
  "cpu_usage": 45.2,
  "memory_usage": 62.8
}
```

### Log Verisi / Log Data

```json
{
  "timestamp": "2026-01-29T10:00:00",
  "device_id": "sensor_001",
  "device_type": "temperature_sensor",
  "level": "INFO",
  "event": "Sensor reading collected",
  "source_ip": "192.168.1.100",
  "destination_ip": "10.0.0.50"
}
```

### Anomali / Anomaly

```json
{
  "timestamp": "2026-01-29T10:00:00",
  "device_id": "camera_001",
  "severity": "CRITICAL",
  "correlation_score": 35.5,
  "z_score": 3.2,
  "energy_data": {...},
  "related_logs": [...]
}
```

## Sorun Giderme / Troubleshooting

### Bağımlılık Hataları

```bash
# Tüm bağımlılıkları yeniden yükle
pip install --upgrade -r requirements.txt
```

### Veri Dizini İzinleri

```bash
# Dizinleri oluştur ve izinleri ayarla
mkdir -p data/logs data/energy_data models
chmod 755 data/logs data/energy_data models
```

### Port Çakışmaları (Docker)

Docker Compose'da Wazuh kullanıyorsanız ve portlar çakışıyorsa:
- `docker-compose.yml` dosyasında port numaralarını değiştirin

## İleri Düzey Kullanım / Advanced Usage

### Özel Tespit Kuralı Ekleme

```python
detector = RuleBasedDetector()

# Özel kural ekle
detector.add_rule(
    name="custom_rule",
    condition=lambda e, l: (
        e.get('power_consumption', 0) > 50 and
        e.get('cpu_usage', 0) > 90
    ),
    severity="HIGH",
    description="High power and CPU usage"
)
```

### ML Model Eğitimi

```python
# 1. Veri toplama (normal çalışma)
# Sistemi birkaç gün normal modda çalıştırın

# 2. Eğitim verisi hazırlama
from src.correlation_engine import CorrelationEngine
from src.anomaly_detection import MLAnomalyDetector

engine = CorrelationEngine()
correlations = engine.correlate_all_devices()

# Tüm korelasyonları listeye dönüştür
all_corr = []
for device_corr in correlations.values():
    all_corr.extend(device_corr)

# 3. Model eğitimi
detector = MLAnomalyDetector()
training_data = detector.prepare_training_data(all_corr)
detector.train(training_data, contamination=0.1)
detector.save_model()

# 4. config.yml'de ML'i aktifleştir
# anomaly_detection.ml.enabled: true
```

## Performans İpuçları / Performance Tips

1. **Veri Toplama Aralığı**: Yüksek frekanslı toplama (< 5 saniye) için SSD kullanın
2. **Analiz Aralığı**: Büyük veri setleri için analiz aralığını artırın (> 300 saniye)
3. **Veri Temizliği**: Eski verileri periyodik olarak arşivleyin
4. **ML Eğitimi**: Model eğitimini offline yapın ve sadece modeli yükleyin
