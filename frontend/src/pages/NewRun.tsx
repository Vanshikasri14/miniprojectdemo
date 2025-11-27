/**
 * New Run creation page
 */

import { useState } from 'react';
import { useMutation } from '@tanstack/react-query';
import { useNavigate } from 'react-router-dom';
import { createRun } from '../services/api';
import type { RunRequest } from '../types';

export default function NewRun() {
  const navigate = useNavigate();
  const [problemStatement, setProblemStatement] = useState('');
  const [hasDataset, setHasDataset] = useState(false);
  const [datasetFile, setDatasetFile] = useState<File | null>(null);
  const [preferences, setPreferences] = useState({
    auto_select_dataset: true,
    training_budget_minutes: 20,
  });

  const createRunMutation = useMutation({
    mutationFn: createRun,
    onSuccess: (data) => {
      // Navigate to run details page to show real-time progress
      navigate(`/runs/${data.run_id}`);
    },
    onError: (error: any) => {
      alert(`Error: ${error.response?.data?.detail || error.message}`);
    },
  });

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    
    let userDatasetUri = undefined;
    
    // If user has a dataset, upload it first
    if (hasDataset && datasetFile) {
      try {
        const formData = new FormData();
        formData.append('file', datasetFile);
        
        const uploadResponse = await fetch('http://localhost:8000/api/v1/data/upload', {
          method: 'POST',
          body: formData,
        });
        
        if (!uploadResponse.ok) {
          throw new Error('Dataset upload failed');
        }
        
        const uploadData = await uploadResponse.json();
        userDatasetUri = uploadData.dataset_uri;
      } catch (error) {
        alert('Failed to upload dataset. Please try again.');
        return;
      }
    }
    
    const request: RunRequest = {
      user_id: 'demo-user',
      mode: 'ps_provided',
      problem_statement: problemStatement,
      preferences: {
        ...preferences,
        auto_select_dataset: !hasDataset, // Only auto-select if user doesn't have dataset
      },
      user_dataset_uri: userDatasetUri,
    };

    createRunMutation.mutate(request);
  };

  return (
    <div className="min-h-screen bg-gray-50 py-12">
      <div className="max-w-3xl mx-auto px-4">
        <h1 className="text-3xl font-bold text-gray-900 mb-8">Create New ML Run</h1>

        <form onSubmit={handleSubmit} className="bg-white rounded-lg shadow-md p-8 space-y-6">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Problem Statement
            </label>
            <textarea
              value={problemStatement}
              onChange={(e) => setProblemStatement(e.target.value)}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-transparent"
              rows={6}
              placeholder="Describe your machine learning problem... e.g., 'Predict customer churn based on usage patterns'"
              required
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Training Budget (minutes)
            </label>
            <input
              type="number"
              value={preferences.training_budget_minutes}
              onChange={(e) => setPreferences({ ...preferences, training_budget_minutes: parseInt(e.target.value) })}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-transparent"
              min={1}
              max={120}
            />
          </div>

          <div className="border-t border-gray-200 pt-6">
            <h3 className="text-lg font-semibold text-gray-900 mb-4">Dataset</h3>
            
            <div className="flex items-center mb-4">
              <input
                type="checkbox"
                checked={hasDataset}
                onChange={(e) => setHasDataset(e.target.checked)}
                className="h-4 w-4 text-indigo-600 focus:ring-indigo-500 border-gray-300 rounded"
              />
              <label className="ml-2 block text-sm text-gray-700">
                I have my own dataset
              </label>
            </div>

            {hasDataset ? (
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Upload Dataset (CSV, Excel, Parquet, or JSON)
                </label>
                <input
                  type="file"
                  accept=".csv,.xlsx,.xls,.parquet,.json"
                  onChange={(e) => setDatasetFile(e.target.files?.[0] || null)}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-transparent"
                  required={hasDataset}
                />
                {datasetFile && (
                  <p className="mt-2 text-sm text-gray-600">
                    Selected: {datasetFile.name} ({(datasetFile.size / 1024 / 1024).toFixed(2)} MB)
                  </p>
                )}
              </div>
            ) : (
              <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
                <p className="text-sm text-blue-800">
                  ✨ We'll automatically search and select the best dataset from Kaggle, HuggingFace, and UCI repositories based on your problem statement.
                </p>
              </div>
            )}
          </div>

          <button
            type="submit"
            disabled={createRunMutation.isPending}
            className="w-full bg-indigo-600 text-white py-3 rounded-lg font-semibold hover:bg-indigo-700 transition disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {createRunMutation.isPending ? 'Creating Run...' : 'Create Run'}
          </button>
        </form>
      </div>
    </div>
  );
}
