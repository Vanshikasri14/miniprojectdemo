#!/bin/bash

# AutoML Platform - Complete Dependency Installation Script
# This script downloads and installs ALL dependencies needed for the platform

set -e  # Exit on error

# Colors for output
BLUE='\033[0;34m'
GREEN='\033[0;32m'
YELLOW='\033[0;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo -e "${BLUE}╔════════════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║   AutoML Platform - Complete Dependency Installation      ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════════════════════════╝${NC}"
echo ""

# Function to print status
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if running as root
if [ "$EUID" -eq 0 ]; then 
    print_warning "Please do not run as root"
    exit 1
fi

# Detect OS
print_status "Detecting operating system..."
OS="$(uname -s)"
case "${OS}" in
    Linux*)     MACHINE=Linux;;
    Darwin*)    MACHINE=Mac;;
    CYGWIN*)    MACHINE=Cygwin;;
    MINGW*)     MACHINE=MinGw;;
    *)          MACHINE="UNKNOWN:${OS}"
esac
print_success "Detected: ${MACHINE}"

# Check Python version
print_status "Checking Python version..."
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version | cut -d' ' -f2)
    print_success "Python ${PYTHON_VERSION} found"
else
    print_error "Python 3 not found. Please install Python 3.10 or higher"
    exit 1
fi

# Check Node.js version
print_status "Checking Node.js version..."
if command -v node &> /dev/null; then
    NODE_VERSION=$(node --version)
    print_success "Node.js ${NODE_VERSION} found"
else
    print_error "Node.js not found. Please install Node.js 20 or higher"
    exit 1
fi

# Check Docker
print_status "Checking Docker..."
if command -v docker &> /dev/null; then
    DOCKER_VERSION=$(docker --version)
    print_success "${DOCKER_VERSION} found"
else
    print_warning "Docker not found. Docker is recommended but optional"
fi

echo ""
echo -e "${BLUE}╔════════════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║   Installing Backend Dependencies                         ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════════════════════════╝${NC}"
echo ""

# Create virtual environment
print_status "Creating Python virtual environment..."
cd backend
if [ ! -d "venv" ]; then
    python3 -m venv venv
    print_success "Virtual environment created"
else
    print_warning "Virtual environment already exists"
fi

# Activate virtual environment
print_status "Activating virtual environment..."
source venv/bin/activate || . venv/Scripts/activate

# Upgrade pip
print_status "Upgrading pip..."
pip install --upgrade pip setuptools wheel

# Install backend dependencies
print_status "Installing backend dependencies (this may take 5-10 minutes)..."
pip install -r requirements.txt

print_success "Backend dependencies installed"

# List installed packages
print_status "Installed Python packages:"
pip list | head -20
echo "... (and more)"

cd ..

echo ""
echo -e "${BLUE}╔════════════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║   Installing Frontend Dependencies                        ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════════════════════════╝${NC}"
echo ""

# Install frontend dependencies
print_status "Installing frontend dependencies (this may take 3-5 minutes)..."
cd frontend
npm install

print_success "Frontend dependencies installed"

# List installed packages
print_status "Installed npm packages:"
npm list --depth=0 | head -20
echo "... (and more)"

cd ..

echo ""
echo -e "${BLUE}╔════════════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║   Downloading Docker Images                                ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════════════════════════╝${NC}"
echo ""

if command -v docker &> /dev/null; then
    print_status "Pulling Docker images (this may take 10-15 minutes)..."
    
    # Pull all images
    docker pull postgres:15 &
    docker pull redis:7 &
    docker pull minio/minio &
    docker pull ollama/ollama &
    docker pull prom/prometheus &
    docker pull grafana/grafana &
    
    # Wait for all pulls to complete
    wait
    
    print_success "Docker images downloaded"
    
    # Show downloaded images
    print_status "Downloaded Docker images:"
    docker images | grep -E "postgres|redis|minio|ollama|prometheus|grafana"
else
    print_warning "Skipping Docker images (Docker not installed)"
fi

echo ""
echo -e "${BLUE}╔════════════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║   Downloading Ollama Model                                 ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════════════════════════╝${NC}"
echo ""

if command -v ollama &> /dev/null; then
    print_status "Pulling Ollama llama2 model (this may take 5-10 minutes)..."
    ollama pull llama2
    print_success "Ollama model downloaded"
else
    print_warning "Ollama not installed. You'll need to install it separately"
    print_warning "Visit: https://ollama.ai/download"
fi

echo ""
echo -e "${BLUE}╔════════════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║   Creating Configuration Files                             ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════════════════════════╝${NC}"
echo ""

# Create .env file if it doesn't exist
if [ ! -f ".env" ]; then
    print_status "Creating .env file..."
    cp .env.example .env
    print_success ".env file created"
else
    print_warning ".env file already exists"
fi

# Create necessary directories
print_status "Creating necessary directories..."
mkdir -p backend/logs
mkdir -p backend/data
mkdir -p frontend/dist
print_success "Directories created"

echo ""
echo -e "${GREEN}╔════════════════════════════════════════════════════════════╗${NC}"
echo -e "${GREEN}║   Installation Complete!                                   ║${NC}"
echo -e "${GREEN}╚════════════════════════════════════════════════════════════╝${NC}"
echo ""

print_success "All dependencies have been installed successfully!"
echo ""
echo -e "${YELLOW}Next Steps:${NC}"
echo ""
echo "1. Start the platform:"
echo -e "   ${BLUE}make start${NC}  (or)  ${BLUE}docker-compose up -d${NC}"
echo ""
echo "2. Access the platform:"
echo -e "   Frontend:  ${BLUE}http://localhost:3000${NC}"
echo -e "   Backend:   ${BLUE}http://localhost:8000${NC}"
echo -e "   API Docs:  ${BLUE}http://localhost:8000/docs${NC}"
echo ""
echo "3. View logs:"
echo -e "   ${BLUE}make logs${NC}  (or)  ${BLUE}docker-compose logs -f${NC}"
echo ""
echo "4. Run tests:"
echo -e "   ${BLUE}make test${NC}"
echo ""
echo -e "${YELLOW}For more information, see:${NC}"
echo "  - QUICK_START.md"
echo "  - RUN_GUIDE.md"
echo "  - README.md"
echo ""
echo -e "${GREEN}Happy ML-ing! 🚀${NC}"
echo ""
