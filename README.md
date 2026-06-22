# Burcu ML App

Bu proje, Google Cloud BigQuery ve BigQuery ML kullanarak öğrenci başarı tahmini yapan bulut tabanlı bir makine öğrenmesi uygulamasıdır.

## Proje Amacı

Uygulamanın amacı, öğrenci performans verilerinden yararlanarak öğrencinin dersten geçip geçmeyeceğini tahmin etmektir. Bu kapsamda veri Google Cloud BigQuery üzerinde saklanmış, model BigQuery ML ile bulut üzerinde eğitilmiş ve Flask web arayüzü ile kullanıcıdan alınan değerler üzerinden tahmin yapılmıştır.

## Kullanılan Teknolojiler

- Python
- Flask
- Google Cloud BigQuery
- BigQuery ML
- Logistic Regression
- HTML / CSS
- Google Cloud Service Account

## Proje Yapısı

```text
burcu-ml-app/
├── app.py
├── requirements.txt
├── .env.example
├── .gitignore
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── analytics.html
│   ├── train.html
│   ├── evaluate.html
│   ├── predict.html
│   └── sample_sql.html
└── static/
    └── style.css
```

## Kurulum

Önce proje klasörüne girin:

```powershell
cd "C:\Users\Hakan\Desktop\APP1\burcu-ml-app"
```

Sanal ortam oluşturun:

```powershell
python -m venv venv
```

Sanal ortamı aktif edin:

```powershell
venv\Scripts\activate
```

Gerekli paketleri kurun:

```powershell
pip install -r requirements.txt
```

`.env.example` dosyasını `.env` olarak kopyalayın:

```powershell
copy .env.example .env
```

`.env` dosyasını kendi Google Cloud bilgilerinize göre düzenleyin:

```env
GOOGLE_APPLICATION_CREDENTIALS=service-account.json
GCP_PROJECT_ID=cloud-video-analyzer-499718
BQ_DATASET=burcu_ml_app
BQ_TABLE=student_performance
BQ_MODEL=student_success_model
BQ_LOCATION=EU
FLASK_SECRET_KEY=burcu-ml-app-secret
PORT=5001
```

Service account JSON dosyasını proje klasörüne koyun:

```text
service-account.json
```

Uygulamayı çalıştırın:

```powershell
python app.py
```

Tarayıcıdan açın:

```text
http://localhost:5001
```

## Güvenlik Notu

Aşağıdaki dosyalar GitHub'a yüklenmemelidir:

```text
.env
service-account.json
venv/
__pycache__/
```

Bunlar `.gitignore` dosyasına eklenmiştir.

## BigQuery ML Model Eğitimi

Model BigQuery ML üzerinde logistic regression algoritması ile eğitilir. Hedef değişken `passed` kolonudur.

```sql
CREATE OR REPLACE MODEL `cloud-video-analyzer-499718.burcu_ml_app.student_success_model`
OPTIONS(
  model_type = 'logistic_reg',
  input_label_cols = ['passed'],
  data_split_method = 'AUTO_SPLIT'
) AS
SELECT
  department,
  study_hours_per_week,
  attendance_rate,
  previous_score,
  assignment_score,
  quiz_average,
  online_platform_hours,
  sleep_hours,
  internet_access,
  project_score,
  participation_score,
  passed
FROM `cloud-video-analyzer-499718.burcu_ml_app.student_performance`;
```
