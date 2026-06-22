import os
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, flash
from dotenv import load_dotenv
from google.cloud import bigquery
from google.api_core.exceptions import GoogleAPIError

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "burcu-ml-app-secret")

PROJECT_ID = os.getenv("GCP_PROJECT_ID")
DATASET = os.getenv("BQ_DATASET", "burcu_ml_app")
TABLE = os.getenv("BQ_TABLE", "student_performance")
MODEL = os.getenv("BQ_MODEL", "student_success_model")
BQ_LOCATION = os.getenv("BQ_LOCATION", "EU")

def get_client():
    if not PROJECT_ID:
        raise RuntimeError("GCP_PROJECT_ID .env içinde tanımlı değil.")
    return bigquery.Client(project=PROJECT_ID)

def table_ref():
    return f"`{PROJECT_ID}.{DATASET}.{TABLE}`"

def model_ref():
    return f"`{PROJECT_ID}.{DATASET}.{MODEL}`"

def run_query(sql, params=None):
    client = get_client()
    job_config = bigquery.QueryJobConfig()
    if params:
        job_config.query_parameters = params
    query_job = client.query(sql, job_config=job_config, location=BQ_LOCATION)
    return list(query_job.result())

@app.route("/")
def index():
    config = {
        "project_id": PROJECT_ID,
        "dataset": DATASET,
        "table": TABLE,
        "model": MODEL,
        "location": BQ_LOCATION,
    }
    return render_template("index.html", config=config)

@app.route("/analytics")
def analytics():
    try:
        summary_sql = f"""
        SELECT
          COUNT(*) AS total_students,
          SUM(CASE WHEN passed = 1 THEN 1 ELSE 0 END) AS passed_students,
          SUM(CASE WHEN passed = 0 THEN 1 ELSE 0 END) AS failed_students,
          ROUND(AVG(study_hours_per_week), 2) AS avg_study_hours,
          ROUND(AVG(attendance_rate), 2) AS avg_attendance_rate,
          ROUND(AVG(previous_score), 2) AS avg_previous_score,
          ROUND(AVG(assignment_score), 2) AS avg_assignment_score,
          ROUND(AVG(quiz_average), 2) AS avg_quiz_average,
          ROUND(AVG(project_score), 2) AS avg_project_score,
          ROUND(AVG(participation_score), 2) AS avg_participation_score
        FROM {table_ref()}
        """
        summary = run_query(summary_sql)[0]

        dept_sql = f"""
        SELECT
          department,
          COUNT(*) AS student_count,
          ROUND(100 * AVG(passed), 2) AS pass_rate_percent,
          ROUND(AVG(study_hours_per_week), 2) AS avg_study_hours,
          ROUND(AVG(attendance_rate), 2) AS avg_attendance_rate
        FROM {table_ref()}
        GROUP BY department
        ORDER BY pass_rate_percent DESC
        """
        departments = run_query(dept_sql)

        correlation_sql = f"""
        SELECT
          ROUND(CORR(study_hours_per_week, passed), 3) AS corr_study_hours,
          ROUND(CORR(attendance_rate, passed), 3) AS corr_attendance,
          ROUND(CORR(previous_score, passed), 3) AS corr_previous_score,
          ROUND(CORR(assignment_score, passed), 3) AS corr_assignment,
          ROUND(CORR(quiz_average, passed), 3) AS corr_quiz,
          ROUND(CORR(project_score, passed), 3) AS corr_project,
          ROUND(CORR(participation_score, passed), 3) AS corr_participation
        FROM {table_ref()}
        """
        correlations = run_query(correlation_sql)[0]

        return render_template(
            "analytics.html",
            summary=summary,
            departments=departments,
            correlations=correlations
        )
    except Exception as e:
        flash(f"Veri analizi sırasında hata oluştu: {e}", "error")
        return redirect(url_for("index"))

@app.route("/train", methods=["GET", "POST"])
def train():
    if request.method == "POST":
        try:
            train_sql = f"""
            CREATE OR REPLACE MODEL {model_ref()}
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
            FROM {table_ref()}
            """
            client = get_client()
            query_job = client.query(train_sql, location=BQ_LOCATION)
            query_job.result()
            flash("Model başarıyla BigQuery ML üzerinde eğitildi.", "success")
        except Exception as e:
            flash(f"Model eğitimi sırasında hata oluştu: {e}", "error")
        return redirect(url_for("train"))

    return render_template("train.html", model_name=f"{PROJECT_ID}.{DATASET}.{MODEL}")

@app.route("/evaluate")
def evaluate():
    try:
        eval_sql = f"""
        SELECT *
        FROM ML.EVALUATE(MODEL {model_ref()})
        """
        rows = run_query(eval_sql)
        metrics = rows[0] if rows else None
        return render_template("evaluate.html", metrics=metrics)
    except Exception as e:
        flash(f"Model değerlendirme sırasında hata oluştu: {e}", "error")
        return redirect(url_for("index"))

@app.route("/predict", methods=["GET", "POST"])
def predict():
    result = None
    form_data = {
        "department": "Computer Engineering",
        "study_hours_per_week": 10,
        "attendance_rate": 85,
        "previous_score": 70,
        "assignment_score": 75,
        "quiz_average": 70,
        "online_platform_hours": 5,
        "sleep_hours": 7,
        "internet_access": 1,
        "project_score": 80,
        "participation_score": 75,
    }

    if request.method == "POST":
        try:
            form_data = {
                "department": request.form.get("department", "Computer Engineering"),
                "study_hours_per_week": float(request.form.get("study_hours_per_week", 0)),
                "attendance_rate": float(request.form.get("attendance_rate", 0)),
                "previous_score": float(request.form.get("previous_score", 0)),
                "assignment_score": float(request.form.get("assignment_score", 0)),
                "quiz_average": float(request.form.get("quiz_average", 0)),
                "online_platform_hours": float(request.form.get("online_platform_hours", 0)),
                "sleep_hours": float(request.form.get("sleep_hours", 0)),
                "internet_access": int(request.form.get("internet_access", 0)),
                "project_score": float(request.form.get("project_score", 0)),
                "participation_score": float(request.form.get("participation_score", 0)),
            }

            predict_sql = f"""
            SELECT
              predicted_passed,
              (
                SELECT prob
                FROM UNNEST(predicted_passed_probs)
                WHERE CAST(label AS STRING) = '1'
                LIMIT 1
              ) AS pass_probability,
              (
                SELECT prob
                FROM UNNEST(predicted_passed_probs)
                WHERE CAST(label AS STRING) = '0'
                LIMIT 1
              ) AS fail_probability
            FROM ML.PREDICT(
              MODEL {model_ref()},
              (
                SELECT
                  @department AS department,
                  @study_hours_per_week AS study_hours_per_week,
                  @attendance_rate AS attendance_rate,
                  @previous_score AS previous_score,
                  @assignment_score AS assignment_score,
                  @quiz_average AS quiz_average,
                  @online_platform_hours AS online_platform_hours,
                  @sleep_hours AS sleep_hours,
                  @internet_access AS internet_access,
                  @project_score AS project_score,
                  @participation_score AS participation_score
              )
            )
            """

            params = [
                bigquery.ScalarQueryParameter("department", "STRING", form_data["department"]),
                bigquery.ScalarQueryParameter("study_hours_per_week", "FLOAT64", form_data["study_hours_per_week"]),
                bigquery.ScalarQueryParameter("attendance_rate", "FLOAT64", form_data["attendance_rate"]),
                bigquery.ScalarQueryParameter("previous_score", "FLOAT64", form_data["previous_score"]),
                bigquery.ScalarQueryParameter("assignment_score", "FLOAT64", form_data["assignment_score"]),
                bigquery.ScalarQueryParameter("quiz_average", "FLOAT64", form_data["quiz_average"]),
                bigquery.ScalarQueryParameter("online_platform_hours", "FLOAT64", form_data["online_platform_hours"]),
                bigquery.ScalarQueryParameter("sleep_hours", "FLOAT64", form_data["sleep_hours"]),
                bigquery.ScalarQueryParameter("internet_access", "INT64", form_data["internet_access"]),
                bigquery.ScalarQueryParameter("project_score", "FLOAT64", form_data["project_score"]),
                bigquery.ScalarQueryParameter("participation_score", "FLOAT64", form_data["participation_score"]),
            ]

            row = run_query(predict_sql, params=params)[0]
            pass_probability = row.pass_probability or 0
            fail_probability = row.fail_probability or 0

            result = {
                "predicted_passed": row.predicted_passed,
                "label": "Geçer" if int(row.predicted_passed) == 1 else "Kalır",
                "pass_probability": round(pass_probability * 100, 2),
                "fail_probability": round(fail_probability * 100, 2),
                "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
        except Exception as e:
            flash(f"Tahmin sırasında hata oluştu: {e}", "error")

    return render_template("predict.html", form_data=form_data, result=result)

@app.route("/sample-sql")
def sample_sql():
    return render_template("sample_sql.html", project_id=PROJECT_ID, dataset=DATASET, table=TABLE, model=MODEL)

if __name__ == "__main__":
    port = int(os.getenv("PORT", "5001"))
    app.run(host="127.0.0.1", port=port, debug=True)
