"""Prometheus metrics for monitoring."""

from prometheus_client import Counter, Histogram, Gauge, generate_latest, CONTENT_TYPE_LATEST
from fastapi import Response

# HTTP metrics
http_requests_total = Counter(
    'http_requests_total',
    'Total HTTP requests',
    ['method', 'endpoint', 'status']
)

http_request_duration = Histogram(
    'http_request_duration_seconds',
    'HTTP request duration',
    ['method', 'endpoint']
)

# Agent metrics
agent_executions_total = Counter(
    'agent_executions_total',
    'Total agent executions',
    ['agent_name', 'status']
)

agent_duration = Histogram(
    'agent_duration_seconds',
    'Agent execution duration',
    ['agent_name']
)

# Run metrics
active_runs = Gauge(
    'active_runs',
    'Number of active runs'
)

completed_runs_total = Counter(
    'completed_runs_total',
    'Total completed runs',
    ['status']
)

# LLM metrics
llm_tokens_total = Counter(
    'llm_tokens_total',
    'Total LLM tokens used',
    ['model', 'type']
)

llm_latency = Histogram(
    'llm_latency_seconds',
    'LLM inference latency',
    ['model']
)

# Dataset metrics
datasets_searched_total = Counter(
    'datasets_searched_total',
    'Total dataset searches',
    ['source']
)

datasets_downloaded_total = Counter(
    'datasets_downloaded_total',
    'Total datasets downloaded',
    ['source']
)


def metrics_endpoint() -> Response:
    """Prometheus metrics endpoint."""
    return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)
