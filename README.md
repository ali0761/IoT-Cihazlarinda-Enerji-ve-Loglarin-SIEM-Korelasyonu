# IoT Cihazlarında Enerji Tüketimi ve Logların SIEM ile Korelasyonu

IoT cihazlarının enerji tüketim verileri ile sistem loglarını Wazuh SIEM üzerinde korele ederek anormallikleri tespit eden hibrit saldırı tespit sistemi.

## 🎯 Özellikler

- **Enerji Tüketimi İzleme**: IoT cihazlarının gerçek zamanlı enerji tüketimini izleme
- **Log Üretimi ve Toplama**: Sistem ve güvenlik loglarının otomatik üretimi
- **SIEM Entegrasyonu**: Wazuh SIEM ile entegrasyon (veya yerel simülatör)
- **Korelasyon Motoru**: Enerji verileri ile logları korele eden akıllı motor
- **Hibrit Anomali Tespiti**: 
  - Makine öğrenmesi tabanlı tespit (Isolation Forest)
  - Kural tabanlı tespit
  - Korelasyon skorlarına dayalı tespit
- **Docker Desteği**: Kolay dağıtım için Docker ve Docker Compose

## 📋 Gereksinimler

- Python 3.8+
- Docker ve Docker Compose (opsiyonel)
- Wazuh SIEM (opsiyonel, yerel simülatör mevcut)

## 🚀 Kurulum

### Manuel Kurulum

```bash
# Depoyu klonlayın
git clone https://github.com/ali0761/IoT-Cihazlarinda-Enerji-ve-Loglarin-SIEM-Korelasyonu.git
cd IoT-Cihazlarinda-Enerji-ve-Loglarin-SIEM-Korelasyonu

# Sanal ortam oluşturun
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Bağımlılıkları yükleyin
pip install -r requirements.txt
```

### Docker ile Kurulum

```bash
# Docker imajını oluşturun
docker build -t iot-energy-monitor .

# Docker Compose ile çalıştırın
docker-compose up -d
```

## 💻 Kullanım

### Demo Modu

Sistemi demo modunda çalıştırın (otomatik saldırı simülasyonu içerir):

```bash
python main.py --mode demo
```

### İzleme Modu

Sürekli izleme modunda çalıştırın:

```bash
python main.py --mode monitor --interval 10 --analysis-interval 60
```

Parametreler:
- `--interval`: Veri toplama aralığı (saniye)
- `--analysis-interval`: Analiz aralığı (saniye)

### Analiz Modu

Mevcut verileri analiz edin:

```bash
python main.py --mode analyze
```

### Modül Bazlı Kullanım

#### Enerji İzleme

```bash
python src/energy_monitor/monitor.py
```

#### Log Üretimi

```bash
python src/log_generator/generator.py
```

#### Korelasyon Analizi

```bash
python src/correlation_engine/correlator.py
```

## 🏗️ Proje Yapısı

```
├── src/
│   ├── energy_monitor/      # Enerji tüketimi izleme modülü
│   ├── log_generator/        # Log üretim modülü
│   ├── siem_integration/     # Wazuh SIEM entegrasyonu
│   ├── correlation_engine/   # Korelasyon motoru
│   └── anomaly_detection/    # Anomali tespit modülleri
├── data/
│   ├── logs/                 # Log dosyaları
│   └── energy_data/          # Enerji verileri
├── config/                   # Yapılandırma dosyaları
├── models/                   # ML modelleri
├── tests/                    # Test dosyaları
├── docs/                     # Dokümantasyon
├── main.py                   # Ana uygulama
├── requirements.txt          # Python bağımlılıkları
├── Dockerfile               # Docker yapılandırması
└── docker-compose.yml       # Docker Compose yapılandırması
```

## 🔍 Nasıl Çalışır?

1. **Veri Toplama**: Sistem, IoT cihazlarından enerji tüketimi verilerini toplar ve sistem loglarını üretir.

2. **Korelasyon**: Korelasyon motoru, aynı zaman penceresindeki enerji verileri ile logları eşleştirir.

3. **Anomali Tespiti**: Üç farklı yöntem kullanılır:
   - **Korelasyon Skorları**: Enerji tüketimi ve kritik logların birlikte değerlendirilmesi
   - **Kural Tabanlı**: Önceden tanımlanmış güvenlik kuralları
   - **Makine Öğrenmesi**: Isolation Forest algoritması ile anormal davranış tespiti

4. **SIEM Entegrasyonu**: Tespit edilen anomaliler SIEM sistemine gönderilir ve alarm üretilir.

## 📊 Örnekler

### Tespit Edilen Anomali Türleri

- Yüksek enerji tüketimi + kritik güvenlik logları
- Başarısız kimlik doğrulama denemeleri
- Anormal ağ trafiği
- Port tarama aktiviteleri
- Yetkisiz erişim denemeleri

### Örnek Çıktı

```
================================================================================
IoT ENERGY-LOG CORRELATION REPORT
Generated: 2026-01-29T10:30:00
================================================================================

Total Anomalies Detected: 3

Anomalies by Severity:
  CRITICAL: 2
  HIGH: 1

Detailed Anomaly List:
--------------------------------------------------------------------------------

1. [CRITICAL] camera_001
   Timestamp: 2026-01-29T10:29:45
   Correlation Score: 35.5
   Z-Score: 3.2
   Power Consumption: 45.2 W
   Suspicious Logs:
     - [CRITICAL] Multiple failed authentication attempts
     - [ERROR] Unauthorized access attempt detected
```

## 🧪 Testler

Testleri çalıştırmak için:

```bash
# Tüm testleri çalıştır
python -m pytest tests/

# Belirli bir modülü test et
python -m pytest tests/test_energy_monitor.py
```

## 🔒 Güvenlik

Bu sistem, IoT cihazlarında güvenlik anomalilerini tespit etmek için tasarlanmıştır:

- Enerji tüketimi anomalileri (kötü amaçlı yazılım, kripto madenciliği)
- Kimlik doğrulama saldırıları
- Ağ tabanlı saldırılar
- Cihaz manipülasyonu

## 🤝 Katkıda Bulunma

Katkılarınızı bekliyoruz! Lütfen bir pull request gönderin veya issue açın.

## 📝 Lisans

Bu proje MIT lisansı altında lisanslanmıştır. Detaylar için [LICENSE](LICENSE) dosyasına bakın.

## 👥 Yazar

ali0761

## 🙏 Teşekkürler

- Wazuh SIEM ekibine
- Scikit-learn topluluğuna
- Tüm katkıda bulunanlara

## 📚 Referanslar

- [Wazuh Dokümantasyonu](https://documentation.wazuh.com/)
- [Isolation Forest Algoritması](https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.IsolationForest.html)
- [IoT Güvenlik En İyi Uygulamaları](https://www.iotsecurityfoundation.org/)
