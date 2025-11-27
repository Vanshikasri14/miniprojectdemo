#!/bin/bash

echo "🚀 Starting AutoML Platform..."
echo "================================"

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    echo "📝 Creating .env file from .env.example..."
    cp .env.example .env
fi

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker first."
    exit 1
fi

echo "✅ Docker is running"

# Stop any existing containers
echo "🛑 Stopping existing containers..."
docker-compose down

# Start all services
echo "🐳 Starting all services with Docker Compose..."
docker-compose up -d

# Wait for services to be healthy
echo "⏳ Waiting for services to be ready..."
sleep 10

# Check service health
echo ""
echo "🔍 Checking service health..."
echo "================================"

# Check PostgreSQL
if docker-compose exec -T postgres pg_isready -U automl > /dev/null 2>&1; then
    echo "✅ PostgreSQL is ready"
else
    echo "⚠️  PostgreSQL is starting..."
fi

# Check Redis
if docker-compose exec -T redis redis-cli ping > /dev/null 2>&1; then
    echo "✅ Redis is ready"
else
    echo "⚠️  Redis is starting..."
fi

# Check MinIO
if curl -s http://localhost:9000/minio/health/live > /dev/null 2>&1; then
    echo "✅ MinIO is ready"
else
    echo "⚠️  MinIO is starting..."
fi

# Check Ollama
if curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
    echo "✅ Ollama is ready"
else
    echo "⚠️  Ollama is starting..."
fi

# Wait a bit more for backend to start
sleep 5

# Check Backend
if curl -s http://localhost:8000/health > /dev/null 2>&1; then
    echo "✅ Backend API is ready"
else
    echo "⚠️  Backend API is starting..."
fi

# Check Frontend
if curl -s http://localhost:3000 > /dev/null 2>&1; then
    echo "✅ Frontend is ready"
else
    echo "⚠️  Frontend is starting..."
fi

echo ""
echo "🎉 AutoML Platform is starting!"
echo "================================"
echo ""
echo "📊 Service URLs:"
echo "  Frontend:    http://localhost:3000"
echo "  Backend API: http://localhost:8000"
echo "  API Docs:    http://localhost:8000/docs"
echo "  MinIO:       http://localhost:9001 (admin/minioadmin)"
echo "  Prometheus:  http://localhost:9090"
echo "  Grafana:     http://localhost:3001 (admin/admin)"
echo ""
echo "📝 View logs:"
echo "  All services: docker-compose logs -f"
echo "  Backend only: docker-compose logs -f backend"
echo "  Frontend only: docker-compose logs -f frontend"
echo ""
echo "🛑 Stop platform:"
echo "  docker-compose down"
echo ""
echo "⏳ Services may take 1-2 minutes to fully start..."
echo "   Check status: docker-compose ps"
echo ""
