SELECT
  predicted_passed,
  predicted_passed_probs
FROM ML.PREDICT(
  MODEL `cloud-video-analyzer-499718.burcu_ml_app.student_success_model`,
  (
    SELECT
      'Computer Engineering' AS department,
      12.0 AS study_hours_per_week,
      88.0 AS attendance_rate,
      75.0 AS previous_score,
      82.0 AS assignment_score,
      78.0 AS quiz_average,
      6.0 AS online_platform_hours,
      7.0 AS sleep_hours,
      1 AS internet_access,
      85.0 AS project_score,
      80.0 AS participation_score
  )
);
