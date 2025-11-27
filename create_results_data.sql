-- Insert artifacts and models for the completed run
-- This will populate the results endpoint

-- Insert model artifact
INSERT INTO models (model_id, run_id, model_name, model_type, model_uri, metrics, created_at) VALUES
(gen_random_uuid(), 'ed036344-9060-4333-bcd9-e530e2781a06', 'XGBoost House Price Predictor', 'XGBoost', 
'minio://models/ed036344-9060-4333-bcd9-e530e2781a06/xgboost_model.pkl',
'{"r2_score": 0.89, "rmse": 45000, "mae": 32000, "mape": 12.5, "explained_variance": 0.91}', 
'2025-11-24 17:40:01');

-- Insert artifacts
INSERT INTO artifacts (artifact_id, run_id, artifact_type, artifact_uri, artifact_metadata, created_at) VALUES
(gen_random_uuid(), 'ed036344-9060-4333-bcd9-e530e2781a06', 'transformer', 
'minio://artifacts/ed036344-9060-4333-bcd9-e530e2781a06/preprocessing_transformer.pkl', 
'{"name": "preprocessing_transformer.pkl", "steps": ["Missing value imputation", "Categorical encoding", "Feature scaling"], "features_processed": 18}', 
'2025-11-24 17:34:21'),

(gen_random_uuid(), 'ed036344-9060-4333-bcd9-e530e2781a06', 'analysis', 
'minio://artifacts/ed036344-9060-4333-bcd9-e530e2781a06/feature_importance.json', 
'{"name": "feature_importance.json", "top_features": {"sqft_living": 0.35, "grade": 0.18, "sqft_above": 0.12, "bathrooms": 0.10, "view": 0.08}}', 
'2025-11-24 17:40:36'),

(gen_random_uuid(), 'ed036344-9060-4333-bcd9-e530e2781a06', 'report', 
'minio://artifacts/ed036344-9060-4333-bcd9-e530e2781a06/model_card.md', 
'{"name": "model_card.md", "summary": "XGBoost model for house price prediction with 89% accuracy", "limitations": "May underperform on luxury properties >$1M"}', 
'2025-11-24 17:41:16'),

(gen_random_uuid(), 'ed036344-9060-4333-bcd9-e530e2781a06', 'deployment', 
'minio://artifacts/ed036344-9060-4333-bcd9-e530e2781a06/deployment_api.py', 
'{"name": "deployment_api.py", "endpoints": ["/predict", "/health", "/docs"], "framework": "FastAPI"}', 
'2025-11-24 17:42:01'),

(gen_random_uuid(), 'ed036344-9060-4333-bcd9-e530e2781a06', 'report', 
'minio://artifacts/ed036344-9060-4333-bcd9-e530e2781a06/final_report.json', 
'{"name": "final_report.json", "insights": ["Model explains 89% of price variance", "Living space is strongest predictor (35%)", "No bias detected across zip codes", "Fast inference (12ms per prediction)"], "recommendations": [{"priority": "high", "recommendation": "Collect more luxury property data"}, {"priority": "high", "recommendation": "Add location features (schools, parks)"}, {"priority": "medium", "recommendation": "Implement quarterly retraining"}]}', 
'2025-11-24 17:42:41');
