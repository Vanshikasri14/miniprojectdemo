/**
 * TypeScript type definitions
 */

export interface Run {
  run_id: string;
  user_id: string;
  status: string;
  problem_statement?: string;
  task_type?: string;
  domain?: string;
  created_at: string;
  updated_at: string;
  completed_at?: string;
}

export interface RunRequest {
  user_id: string;
  mode: 'ps_provided' | 'ps_generate';
  problem_statement?: string;
  domain?: string;
  goal?: string;
  preferences?: Record<string, any>;
  user_dataset_uri?: string;
}

export interface DatasetCandidate {
  name: string;
  source: string;
  uri: string;
  license: string;
  est_rows: number;
  n_features: number;
  quality_score: number;
  schema: Record<string, string>;
}

export interface ProblemStatementOption {
  title: string;
  statement: string;
  task_type: string;
  metrics: string[];
}
