# Student Performance Dataset - Data Dictionary

Bu veri seti, Proje 3: Akıllı Veri Analitiği ve Makine Öğrenmesi Uygulaması için sentetik olarak hazırlanmıştır. Amaç, Google Cloud BigQuery ve BigQuery ML üzerinde öğrenci başarı tahmini modeli geliştirmektir.

## Veri Seti Özeti

- Satır sayısı: 500 öğrenci kaydı
- Hedef değişken: `passed`
- Problem tipi: İkili sınıflandırma
- Model önerisi: Logistic Regression
- Bulut ortamı: Google Cloud BigQuery / BigQuery ML

## Kolon Açıklamaları

| Kolon | Tip | Açıklama |
|---|---|---|
| student_id | STRING | Öğrenciye ait anonim kimlik numarası. |
| department | STRING | Öğrencinin bölümü. Kategorik değişkendir. |
| study_hours_per_week | FLOAT | Öğrencinin haftalık ortalama çalışma saati. |
| attendance_rate | FLOAT | Öğrencinin derse devam oranı. 0-100 arası yüzdelik değerdir. |
| previous_score | FLOAT | Öğrencinin önceki sınav/başarı notu. |
| assignment_score | FLOAT | Ödevlerden aldığı ortalama puan. |
| quiz_average | FLOAT | Kısa sınav ortalaması. |
| online_platform_hours | FLOAT | Haftalık online eğitim platformu kullanım süresi. |
| sleep_hours | FLOAT | Günlük ortalama uyku süresi. |
| internet_access | INTEGER | İnternet erişimi var mı? 1 = Var, 0 = Yok. |
| project_score | FLOAT | Proje/uygulama ödevi skoru. |
| participation_score | FLOAT | Derse katılım ve aktiflik puanı. |
| passed | INTEGER | Hedef değişken. 1 = Geçti, 0 = Kaldı. |

## Modelleme Notu

Model eğitilirken `student_id` kullanılmamalıdır. Bu kolon sadece kayıt takibi içindir. `passed` hedef değişken olarak kullanılır. Diğer kolonlar modelin öğrenci başarısını tahmin etmesi için giriş değişkenleri olarak kullanılabilir.

Örnek BigQuery ML modeli:

```sql
CREATE OR REPLACE MODEL `burcu_ml_app.student_success_model`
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
FROM `burcu_ml_app.student_performance`;
```
