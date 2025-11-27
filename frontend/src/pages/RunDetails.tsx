/**
 * Run Details page with real-time agent progress
 */

import { useEffect, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { getRunStatus, getRunLogs, getRunResults } from '../services/api';

interface AgentProgress {
  name: string;
  status: 'pending' | 'running' | 'completed' | 'failed';
  icon: string;
}

export default function RunDetails() {
  const { runId } = useParams<{ runId: string }>();
  const navigate = useNavigate();
  const [selectedAgent, setSelectedAgent] = useState<string | null>(null);

  // Poll run status every 2 seconds
  const { data: statusData, isLoading: statusLoading } = useQuery({
    queryKey: ['runStatus', runId],
    queryFn: () => getRunStatus(runId!),
    refetchInterval: 2000,
    enabled: !!runId,
  });

  // Fetch logs for selected agent or all logs
  const { data: logsData } = useQuery({
    queryKey: ['runLogs', runId, selectedAgent],
    queryFn: () => getRunLogs(runId!, selectedAgent || undefined),
    refetchInterval: 2000,
    enabled: !!runId,
  });

  // Fetch results if run is completed
  const { data: resultsData } = useQuery({
    queryKey: ['runResults', runId],
    queryFn: () => getRunResults(runId!),
    enabled: !!runId && statusData?.status === 'completed',
  });

  // Map agent names to display info
  const getAgentInfo = (agentName: string): { displayName: string; icon: string; description: string } => {
    const agentMap: Record<string, { displayName: string; icon: string; description: string }> = {
      ProblemStatementAgent: {
        displayName: 'Problem Understanding',
        icon: '🎯',
        description: 'Analyzing and understanding your problem statement'
      },
      DataCollectionAgent: {
        displayName: 'Data Collection',
        icon: '📊',
        description: 'Searching and collecting datasets from multiple sources'
      },
      PreprocessingAgent: {
        displayName: 'Data Preprocessing',
        icon: '🧹',
        description: 'Cleaning and preparing data for training'
      },
      FeatureEngineeringAgent: {
        displayName: 'Feature Engineering',
        icon: '⚙️',
        description: 'Creating and selecting optimal features'
      },
      TrainingAgent: {
        displayName: 'Model Training',
        icon: '🤖',
        description: 'Training and optimizing machine learning models'
      },
      EvaluationAgent: {
        displayName: 'Model Evaluation',
        icon: '📈',
        description: 'Evaluating model performance and generating insights'
      },
      DeploymentAgent: {
        displayName: 'Deployment Preparation',
        icon: '🚀',
        description: 'Preparing model for deployment'
      },
      ReportGenerationAgent: {
        displayName: 'Report Generation',
        icon: '📝',
        description: 'Generating comprehensive report and recommendations'
      }
    };
    return agentMap[agentName] || { displayName: agentName, icon: '⚡', description: 'Processing...' };
  };

  // Determine agent status
  const getAgentStatus = (agentName: string): 'pending' | 'running' | 'completed' | 'failed' => {
    if (!statusData) return 'pending';
    
    if (statusData.completed_agents?.includes(agentName)) {
      return 'completed';
    }
    
    if (statusData.current_agent === agentName) {
      return 'running';
    }
    
    const agentIndex = statusData.agent_sequence?.indexOf(agentName) || 0;
    const currentIndex = statusData.agent_sequence?.indexOf(statusData.current_agent) || 0;
    
    if (agentIndex < currentIndex) {
      return 'completed';
    }
    
    return 'pending';
  };

  // Get status color
  const getStatusColor = (status: string) => {
    switch (status) {
      case 'completed':
        return 'bg-green-100 text-green-800 border-green-300';
      case 'running':
      case 'in_progress':
        return 'bg-blue-100 text-blue-800 border-blue-300';
      case 'failed':
        return 'bg-red-100 text-red-800 border-red-300';
      default:
        return 'bg-gray-100 text-gray-800 border-gray-300';
    }
  };

  // Get log level color
  const getLogLevelColor = (level: string) => {
    switch (level) {
      case 'ERROR':
        return 'text-red-600 bg-red-50';
      case 'WARNING':
        return 'text-yellow-600 bg-yellow-50';
      case 'INFO':
        return 'text-blue-600 bg-blue-50';
      default:
        return 'text-gray-600 bg-gray-50';
    }
  };

  if (statusLoading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-16 w-16 border-b-2 border-indigo-600 mx-auto"></div>
          <p className="mt-4 text-gray-600">Loading run details...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50 py-8">
      <div className="max-w-7xl mx-auto px-4">
        {/* Header */}
        <div className="mb-8">
          <button
            onClick={() => navigate('/')}
            className="text-indigo-600 hover:text-indigo-800 mb-4 flex items-center"
          >
            ← Back to Runs
          </button>
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-3xl font-bold text-gray-900">Run Details</h1>
              <p className="text-gray-600 mt-1">Run ID: {runId}</p>
            </div>
            <div className={`px-4 py-2 rounded-lg border-2 ${getStatusColor(statusData?.status || 'pending')}`}>
              <span className="font-semibold">{statusData?.status?.toUpperCase() || 'PENDING'}</span>
            </div>
          </div>
        </div>

        {/* Progress Bar */}
        <div className="bg-white rounded-lg shadow-md p-6 mb-6">
          <div className="flex items-center justify-between mb-2">
            <h2 className="text-lg font-semibold text-gray-900">Overall Progress</h2>
            <span className="text-sm font-medium text-gray-600">
              {statusData?.progress_percentage || 0}%
            </span>
          </div>
          <div className="w-full bg-gray-200 rounded-full h-3">
            <div
              className="bg-indigo-600 h-3 rounded-full transition-all duration-500"
              style={{ width: `${statusData?.progress_percentage || 0}%` }}
            ></div>
          </div>
          <p className="text-sm text-gray-600 mt-2">
            {statusData?.completed_agents?.length || 0} of {statusData?.total_agents || 8} agents completed
          </p>
        </div>

        {/* Agent Pipeline */}
        <div className="bg-white rounded-lg shadow-md p-6 mb-6">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">Agent Pipeline</h2>
          <div className="space-y-3">
            {statusData?.agent_sequence?.map((agentName: string, index: number) => {
              const agentInfo = getAgentInfo(agentName);
              const agentStatus = getAgentStatus(agentName);
              
              return (
                <div
                  key={agentName}
                  className={`p-4 rounded-lg border-2 cursor-pointer transition-all ${
                    selectedAgent === agentName
                      ? 'border-indigo-500 bg-indigo-50'
                      : 'border-gray-200 hover:border-gray-300'
                  } ${agentStatus === 'running' ? 'animate-pulse' : ''}`}
                  onClick={() => setSelectedAgent(agentName)}
                >
                  <div className="flex items-center justify-between">
                    <div className="flex items-center space-x-3">
                      <span className="text-2xl">{agentInfo.icon}</span>
                      <div>
                        <h3 className="font-semibold text-gray-900">{agentInfo.displayName}</h3>
                        <p className="text-sm text-gray-600">{agentInfo.description}</p>
                      </div>
                    </div>
                    <div className="flex items-center space-x-3">
                      {agentStatus === 'completed' && (
                        <span className="text-green-600">✓</span>
                      )}
                      {agentStatus === 'running' && (
                        <div className="animate-spin rounded-full h-5 w-5 border-b-2 border-indigo-600"></div>
                      )}
                      {agentStatus === 'pending' && (
                        <span className="text-gray-400">○</span>
                      )}
                      <span className={`px-3 py-1 rounded-full text-xs font-medium ${
                        agentStatus === 'completed' ? 'bg-green-100 text-green-800' :
                        agentStatus === 'running' ? 'bg-blue-100 text-blue-800' :
                        'bg-gray-100 text-gray-600'
                      }`}>
                        {agentStatus}
                      </span>
                    </div>
                  </div>
                </div>
              );
            })}
          </div>
        </div>

        {/* Logs Section */}
        <div className="bg-white rounded-lg shadow-md p-6 mb-6">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-lg font-semibold text-gray-900">Agent Logs</h2>
            {selectedAgent && (
              <button
                onClick={() => setSelectedAgent(null)}
                className="text-sm text-indigo-600 hover:text-indigo-800"
              >
                Show All Logs
              </button>
            )}
          </div>
          <div className="bg-gray-900 rounded-lg p-4 max-h-96 overflow-y-auto font-mono text-sm">
            {logsData?.logs?.length > 0 ? (
              logsData.logs.map((log: any) => (
                <div key={log.id} className="mb-2 flex items-start space-x-2">
                  <span className="text-gray-500 text-xs whitespace-nowrap">
                    {new Date(log.timestamp).toLocaleTimeString()}
                  </span>
                  <span className={`px-2 py-0.5 rounded text-xs font-semibold ${getLogLevelColor(log.level)}`}>
                    {log.level}
                  </span>
                  <span className="text-indigo-400 text-xs">[{getAgentInfo(log.agent_name).displayName}]</span>
                  <span className="text-gray-300 flex-1">{log.message}</span>
                </div>
              ))
            ) : (
              <p className="text-gray-500">No logs available yet...</p>
            )}
          </div>
        </div>

        {/* Results Section (only show when completed) */}
        {statusData?.status === 'completed' && resultsData && (
          <div className="space-y-6">
            {/* Model Performance */}
            <div className="bg-white rounded-lg shadow-md p-6">
              <h2 className="text-lg font-semibold text-gray-900 mb-4">Model Performance</h2>
              <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                {Object.entries(resultsData.model?.metrics || {}).map(([metric, value]: [string, any]) => (
                  <div key={metric} className="bg-gray-50 rounded-lg p-4">
                    <p className="text-sm text-gray-600 uppercase">{metric}</p>
                    <p className="text-2xl font-bold text-gray-900">{(value * 100).toFixed(2)}%</p>
                  </div>
                ))}
              </div>
            </div>

            {/* Recommendations */}
            {resultsData.report?.recommendations && resultsData.report.recommendations.length > 0 && (
              <div className="bg-white rounded-lg shadow-md p-6">
                <h2 className="text-lg font-semibold text-gray-900 mb-4">💡 Recommendations</h2>
                <div className="space-y-4">
                  {resultsData.report.recommendations.map((rec: any, index: number) => (
                    <div
                      key={index}
                      className={`p-4 rounded-lg border-l-4 ${
                        rec.priority === 'high' ? 'border-red-500 bg-red-50' :
                        rec.priority === 'medium' ? 'border-yellow-500 bg-yellow-50' :
                        'border-blue-500 bg-blue-50'
                      }`}
                    >
                      <div className="flex items-start justify-between">
                        <div className="flex-1">
                          <div className="flex items-center space-x-2 mb-2">
                            <span className={`px-2 py-1 rounded text-xs font-semibold ${
                              rec.priority === 'high' ? 'bg-red-200 text-red-800' :
                              rec.priority === 'medium' ? 'bg-yellow-200 text-yellow-800' :
                              'bg-blue-200 text-blue-800'
                            }`}>
                              {rec.priority?.toUpperCase()}
                            </span>
                            <span className="text-sm font-semibold text-gray-700">{rec.category}</span>
                          </div>
                          <p className="text-gray-900 mb-2">{rec.recommendation}</p>
                          <p className="text-sm text-gray-600 italic">Expected Impact: {rec.expected_impact}</p>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Key Insights */}
            {resultsData.report?.insights && resultsData.report.insights.length > 0 && (
              <div className="bg-white rounded-lg shadow-md p-6">
                <h2 className="text-lg font-semibold text-gray-900 mb-4">🔍 Key Insights</h2>
                <ul className="space-y-2">
                  {resultsData.report.insights.map((insight: string, index: number) => (
                    <li key={index} className="flex items-start space-x-2">
                      <span className="text-indigo-600 mt-1">•</span>
                      <span className="text-gray-700">{insight}</span>
                    </li>
                  ))}
                </ul>
              </div>
            )}

            {/* Deployment Info */}
            {resultsData.deployment?.status === 'prepared' && (
              <div className="bg-white rounded-lg shadow-md p-6">
                <h2 className="text-lg font-semibold text-gray-900 mb-4">🚀 Deployment</h2>
                <p className="text-gray-700 mb-4">Your model is ready for deployment!</p>
                <div className="bg-gray-900 rounded-lg p-4 font-mono text-sm text-gray-300">
                  <code>{resultsData.deployment.instructions}</code>
                </div>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
