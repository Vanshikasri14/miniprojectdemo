"""Main FastAPI application."""

from contextlib import asynccontextmanager
import time
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from src.api.routes import problem_statement, data
from src.config import settings
from src.utils.metrics import http_requests_total, http_request_duration, metrics_endpoint
from src.utils.logging import setup_logging


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager."""
    # Startup
    setup_logging()
    print("🚀 Starting Agentic AutoML Platform...")
    print(f"Environment: {settings.APP_ENV}")
    print(f"Debug Mode: {settings.APP_DEBUG}")
    
    yield
    
    # Shutdown
    print("👋 Shutting down Agentic AutoML Platform...")


# Create FastAPI app
app = FastAPI(
    title="Agentic AutoML Platform",
    description="No-code AutoML platform with LLM-powered agents",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# Metrics middleware
@app.middleware("http")
async def metrics_middleware(request: Request, call_next):
    """Track HTTP metrics."""
    start_time = time.time()
    
    response = await call_next(request)
    
    duration = time.time() - start_time
    
    # Record metrics
    http_requests_total.labels(
        method=request.method,
        endpoint=request.url.path,
        status=response.status_code
    ).inc()
    
    http_request_duration.labels(
        method=request.method,
        endpoint=request.url.path
    ).observe(duration)
    
    return response

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(problem_statement.router, prefix="/api/v1")
app.include_router(data.router, prefix="/api/v1")

# Import runs router
from src.api.routes import runs
app.include_router(runs.router, prefix="/api/v1")

# Import approvals router
from src.api.routes import approvals
app.include_router(approvals.router, prefix="/api/v1")


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "Welcome to Agentic AutoML Platform",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    """Basic health check."""
    return {
        "status": "healthy",
        "service": "automl-platform"
    }


@app.get("/health/ready")
async def readiness_check():
    """Readiness check with dependency validation."""
    from src.models.connection import check_database_connection
    from src.services.llm import llm_service
    
    checks = {
        "database": await check_database_connection(),
        "llm": await llm_service.check_connection(),
    }
    
    all_ready = all(checks.values())
    status_code = 200 if all_ready else 503
    
    return JSONResponse(
        status_code=status_code,
        content={
            "status": "ready" if all_ready else "not_ready",
            "checks": checks
        }
    )


@app.get("/health/live")
async def liveness_check():
    """Liveness check."""
    return {"status": "alive"}


@app.get("/metrics")
async def metrics():
    """Prometheus metrics endpoint."""
    return metrics_endpoint()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "src.api.main:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=settings.APP_DEBUG
    )
