# Akıllı Yapay Zeka Destekli Savunma ve Hedefleme İstasyonu

Python, OpenCV ve Bilgisayarlı Görü (Computer Vision) teknikleri kullanılarak geliştirilen 2 kişilik modüler bir otonom savunma ve hedefleme istasyonu simülasyon projesidir.

Sistem, canlı kamera görüntüsünden HSV renk ve kontur analiziyle **Dost–Düşman Ayrımı (IFF)** yapar, sabit öncelik matrisine göre karar üretir, düşman hedeflere sanal lazer kilidi atar, dost unsurlara kamera akışını dondurmadan Türkçe sesli ikaz verir, taretin Pan/Tilt seri haberleşmesini simüle eder ve tüm olayları CSV telemetri dosyasına kaydeder.

---

## Sistem Çalışma Mantığı ve Öncelik Matrisi

| Öncelik | Hedef Sınıfı | Sistem Durumu | Sanal Lazer | Sesli İkaz | Taret (Pan/Tilt) |
| :--- | :--- | :--- | :---: | :---: | :--- |
| **1. Öncelik** | **Mavi Unsur** (Düşman / FPV Dron) | `ENEMY_LOCKED` | **Aktif** (Kırmızı kilit) | Pasif | Hedefe kilitlenir (`0–180°`) |
| **2. Öncelik** | **Kırmızı Unsur** (Dost Unsur) | `FRIENDLY_WARNING` | **Kapalı** (Güvenlik) | **Aktif** (Türkçe TTS) | Merkezde bekler (`90°, 90°`) |
| **3. Durum** | Hedef Yok | `SCANNING` | Pasif | Pasif | Merkezde bekler (`90°, 90°`) |

> **Kritik Kural:** Aynı karede hem Mavi (Düşman) hem Kırmızı (Dost) unsur görünürse sistem her zaman **Düşman** hedefine öncelik verir.

---

## Klasör Yapısı ve Takım Dalı (Branch) Sorumlulukları

```text
Akilli-Yapay-Zeka-Destekli-Savunma-Istasyonu/
├── main.py                  # Ana çalışma döngüsü (Final tam entegrasyon)
├── requirements.txt         # Bağımlılıklar (opencv-python, numpy, pyttsx3)
├── .gitignore
├── README.md
├── src/
│   ├── __init__.py          # [feature/vision] Paket tanımı
│   ├── config.py            # [feature/vision] Sabitler, HSV, PC webcam, seri simülasyon & log ayarları
│   ├── detector.py          # [feature/vision] HSV maskeleme, 5x5 morfoloji, Moving Average
│   ├── calibrator.py        # [feature/vision] Canlı HSV Trackbar kalibrasyon aracı
│   ├── audio_manager.py     # [feature/logic-hud] Thread + Lock + Cooldown'lu TTS yöneticisi
│   ├── tracker.py           # [feature/logic-hud] 0–180° sanal Pan-Tilt takip modülü
│   ├── decision.py          # [feature/logic-hud] Dost/Düşman öncelik ve karar motoru
│   ├── hud.py               # [feature/logic-hud] Taktik HUD, lazer ve telemetri bandı
│   ├── mock_serial.py       # [feature/logic-hud] <PAN:90,TILT:90,LASER:0> seri simülatörü
│   └── logger.py            # [feature/logic-hud] CSV telemetri kayıt modülü
└── tests/
    └── test_logic.py        # [feature/logic-hud] Otomatik unittest birim testleri
```

---

## Kurulum

> **Not (Python 3.14 Uyumluluğu):** `pygame` paketi Python 3.14 ile wheel derleme hatası verdiği için bağımlılıklardan çıkarılmıştır; sesli ikaz tamamen `pyttsx3` ile yapılır.

```bash
# 1. Sanal ortam oluşturun (önerilen)
python -m venv .venv

# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# macOS / Linux:
source .venv/bin/activate

# 2. Bağımlılıkları yükleyin
pip install -r requirements.txt
```

---

## Kullanım

### 1. Ana Uygulamayı Çalıştırma (PC Webcam)
```bash
python main.py
```

Opsiyonel komut satırı parametreleri:
```bash
# Seri haberleşme paketlerini terminalde canlı görmek için:
python main.py --verbose-serial

# Debug HSV maske pencereleri açık başlatmak için:
python main.py --debug

# Harici USB kamera seçmek için (varsayılan 0):
python main.py --camera 1
```

### Klavye Kısayolları
- **`Q`**: Güvenli çıkış (taret merkeze döner, kamera ve pencereler kapanır)
- **`M`**: Sesli ikazı sessize al / aç
- **`D`**: Debug Mavi/Kırmızı HSV maske pencerelerini aç / kapat
- **`S`**: Anlık HUD görüntüsünü `snapshots/` klasörüne PNG olarak kaydet

### 2. Ortam Işığına Göre HSV Kalibrasyonu
```bash
python -m src.calibrator
```
- Kaydırıcılarla (H/S/V Min–Max) hedef rengi izole edin.
- **`P`** tuşuyla `src/config.py` içine yapıştırabileceğiniz NumPy dizilerini terminale yazdırın.
- **`Q`** tuşuyla çıkın.

### 3. Otomatik Birim Testlerini Çalıştırma
```bash
python -m unittest discover -s tests -v
```
