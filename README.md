# Kişisel AI Finans ve Borç Yönetimi Asistanı

Python ve Streamlit ile geliştirilmiş çok dosyalı banka ekstresi analiz, borç takibi ve AI destekli ödeme planı uygulamasıdır.

## Özellikler

- PNG, JPG, JPEG, PDF, Excel ve CSV belgelerinden veri çıkarma
- EasyOCR, pdfplumber ve pandas kullanımı
- DeepSeek API ile banka verilerini yapılandırma
- SQLite ile kart borcu ve işlem kayıtları
- Borç, asgari ödeme ve gecikmiş borç metrikleri
- Çığ/Kartopu borç kapatma stratejileri ve 30 günlük plan

## Kurulum

Python 3.10 veya üzeri önerilir.

```bash
python -m venv .venv
```

Windows için sanal ortamı etkinleştirin:

```bash
.venv\Scripts\activate
```

macOS/Linux için:

```bash
source .venv/bin/activate
```

Bağımlılıkları kurun:

```bash
pip install -r requirements.txt
```

`.env.example` dosyasını `.env` olarak kopyalayın ve API anahtarınızı girin:

```text
DEEPSEEK_API_KEY=sk-buraya-api-anahtari-gelecek
```

Uygulamayı çalıştırın:

```bash
streamlit run app.py
```

Tarayıcıda `http://localhost:8501` adresini açın.
