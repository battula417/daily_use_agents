#!/bin/bash

# Quick Start Script for Daily Use AI Agents
# This script helps you set up the application quickly

echo "=================================="
echo "Daily Use AI Agents - Setup Script"
echo "=================================="
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check Python version
echo "Checking Python version..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
required_version="3.10"

if [ -z "$python_version" ]; then
    echo -e "${RED}✗ Python 3 not found. Please install Python 3.10 or higher.${NC}"
    exit 1
fi

echo -e "${GREEN}✓ Python $python_version found${NC}"
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
    echo -e "${GREEN}✓ Virtual environment created${NC}"
else
    echo -e "${YELLOW}! Virtual environment already exists${NC}"
fi
echo ""

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate
echo -e "${GREEN}✓ Virtual environment activated${NC}"
echo ""

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip --quiet
echo -e "${GREEN}✓ pip upgraded${NC}"
echo ""

# Install dependencies
echo "Installing dependencies (this may take a few minutes)..."
pip install -r requirements.txt --quiet
echo -e "${GREEN}✓ Dependencies installed${NC}"
echo ""

# Check for .env file
if [ ! -f ".env" ]; then
    echo "Creating .env file from template..."
    cp .env.example .env
    echo -e "${YELLOW}! Please edit .env and add your OpenAI API key${NC}"
    echo ""
    echo "Open .env file and add your API key:"
    echo "OPENAI_API_KEY=sk-your-api-key-here"
    echo ""
    read -p "Press Enter after you've added your API key..."
else
    echo -e "${GREEN}✓ .env file exists${NC}"
fi
echo ""

# Check Ghostscript
echo "Checking for Ghostscript..."
if command -v gs &> /dev/null; then
    gs_version=$(gs --version 2>&1)
    echo -e "${GREEN}✓ Ghostscript $gs_version found${NC}"
else
    echo -e "${YELLOW}! Ghostscript not found${NC}"
    echo "Install with: brew install ghostscript (macOS)"
    echo "or: sudo apt-get install ghostscript (Linux)"
fi
echo ""

# Create output directories
echo "Creating output directories..."
mkdir -p uploads
mkdir -p outputs/images
mkdir -p outputs/compressed
mkdir -p outputs/split
mkdir -p outputs/extracted
echo -e "${GREEN}✓ Output directories created${NC}"
echo ""

# Initialize Reflex
echo "Initializing Reflex..."
reflex init --loglevel warning
echo -e "${GREEN}✓ Reflex initialized${NC}"
echo ""

echo "=================================="
echo -e "${GREEN}Setup Complete!${NC}"
echo "=================================="
echo ""
echo "To start the application, run:"
echo "  source venv/bin/activate"
echo "  reflex run"
echo ""
echo "Then open your browser to: http://localhost:3000"
echo ""
echo "For help, see:"
echo "  - README.md (overview and features)"
echo "  - SETUP.md (detailed setup instructions)"
echo "  - EXAMPLES.md (usage examples)"
echo ""
