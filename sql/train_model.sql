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
