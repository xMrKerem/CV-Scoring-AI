# InternGuard AI Engine

InternGuard AI Engine, PDF tabanlı CV ve staj raporu belgelerini analiz eden Python tabanlı mikroservistir.

Bu servis, TÜBİTAK 2209-B kapsamında geliştirilen ve savunma sanayiine yönelik intranet tabanlı staj süreç takip uygulaması olan InternGuard projesinin yapay zeka katmanını oluşturur.

## Amaç

Bu servis şu ihtiyaçları karşılamak için geliştirilmiştir:

- PDF belgelerden metin çıkarma
- Bozuk veya harf harf ayrılmış PDF metnini temizleme
- CV belgelerinde teknik içerik analizi yapma
- Staj raporlarında teknik uyum ve içerik yoğunluğu sinyalleri üretme
- Domain tahmini yapma
- Anahtar kelime çıkarımı yapma
- Açıklamalı skor ve uyarı çıktıları üretme
- CV olmayan belgeleri filtreleme

## Proje Bağlamı

InternGuard, savunma sanayiinde öğrencilerin iş yeri eğitimi ve staj süreçlerini daha izlenebilir, güvenli ve yönetilebilir hale getirmeyi hedefleyen bir sistemdir.

AI Engine bu yapıda:

- yüklenen CV veya rapor PDF'lerini analiz eder
- belge tipine göre teknik sinyalleri çıkarır
- desteklenen alanlar için domain tespiti yapar
- danışmanlara ön değerlendirme sağlayacak açıklamalı çıktılar üretir

## Mimari

```text
Frontend (Svelte)
        ↓
Node.js API
        ↓
AI Engine (FastAPI)
```

## Proje Yapısı

```text
ai-engine
│
├── app
│   ├── main.py
│   ├── schemas.py
│   ├── services
│   │   ├── cv_service.py
│   │   ├── report_service.py
│   │   └── inference_service.py
│   └── utils
│       ├── pdf_parser.py
│       └── text_cleaning.py
│
├── ml
│   ├── data
│   │   ├── cv
│   │   │   ├── generate_synthetic_cv.py
│   │   │   ├── synthetic_cvs.json
│   │   │   └── real_cvs.json
│   │   └── report
│   │       ├── generate_synthetic_rep.py
│   │       ├── synthetic_reports.json
│   │       └── real_reports.json
│   ├── models
│   │   ├── cv
│   │   │   ├── cv_quality_model.pkl
│   │   │   └── cv_domain_model.pkl
│   │   └── report
│   │       ├── report_quality_model.pkl
│   │       └── anomaly_detection.pkl
│   └── train
│       ├── train_cv.py
│       ├── train_report.py
│       ├── train_classifier.py
│       ├── train_regressor.py
│       └── evaluate.py
│
├── requirements.txt
├── train-model.bat
└── README.md
```

## Kurulum

### Gereksinimler

- Python 3.10+
- pip
- sanal ortam önerilir

### Sanal Ortam

```powershell
py -m venv venv
venv\Scripts\activate
```

### Bağımlılıklar

```powershell
pip install -r requirements.txt
```

## Servisi Çalıştırma

```powershell
py -m app.main
```

Alternatif:

```powershell
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

## API Endpointleri

### Sağlık Kontrolü

```http
GET /health
```

### CV Analizi

```http
POST /analyze
POST /analyze/cv
```

Form-data:

```text
file: PDF dosyası
```

### Rapor Analizi

```http
POST /analyze/report
```

Form-data:

```text
file: PDF dosyası
```

## Model ve Analiz Mantığı

Sistem şu genel adımlarla çalışır:

1. PDF’den ham metin çıkarılır
2. Metin temizlenir ve normalize edilir
3. Belge tipi ve teknik sinyaller değerlendirilir
4. İlgili servis CV veya rapor analizi üretir
5. Sonuç açıklamalı JSON olarak döndürülür

### CV Katmanı

- teknik içerik skoru
- domain classifier
- non-CV detection kuralları
- certificate-aware scoring
- project-aware scoring
- explanation generation

### Rapor Katmanı

- rapor içerik yoğunluğu
- teknik alan uyumu
- temel uyarı ve bayraklar
- ileride eklenecek anomali, gecikme ve performans değerlendirme modelleri için hazır yapı

## Model Eğitimi

### Toplu Eğitim

```powershell
train-model.bat
```

### Sadece CV Eğitimi

```powershell
py ml\train\train_cv.py
```

### Sadece Rapor Eğitimi

```powershell
py ml\train\train_report.py
```
