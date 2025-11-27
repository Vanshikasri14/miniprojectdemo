UPDATE runs 
SET 
  task_type = 'regression',
  domain = 'real-estate',
  run_metadata = '{"best_model": "XGBoost", "rmse": 45000, "r2": 0.89}'::jsonb
WHERE run_id = 'ed036344-9060-4333-bcd9-e530e2781a06';
