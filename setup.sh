#!/bin/bash

# ASIS:ANRIL Setup Script
# This script sets up the ASIS:ANRIL environment

set -e

echo "========================================="
echo "  ASIS:ANRIL Setup"
echo "========================================="
echo ""

# Check Python version
echo "[1/6] Checking Python version..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
required_version="3.10"

if [ "$(printf '%s\n' "$required_version" "$python_version" | sort -V | head -n1)" != "$required_version" ]; then
    echo "Error: Python 3.10+ required. Found: $python_version"
    exit 1
fi
echo "✓ Python $python_version found"

# Create virtual environment
echo ""
echo "[2/6] Creating virtual environment..."
# Use a safe path for venv to avoid PATH separator issues
VENV_PATH="$HOME/.asis_anril_venv"
if [ ! -d "$VENV_PATH" ]; then
    python3 -m venv "$VENV_PATH"
    echo "✓ Virtual environment created at $VENV_PATH"
else
    echo "✓ Virtual environment already exists at $VENV_PATH"
fi

# Activate virtual environment
echo ""
echo "[3/6] Activating virtual environment..."
source "$VENV_PATH/bin/activate"
echo "✓ Virtual environment activated"

# Install dependencies
echo ""
echo "[4/6] Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt
echo "✓ Dependencies installed"

# Create .env file if it doesn't exist
echo ""
echo "[5/6] Setting up environment configuration..."
if [ ! -f ".env" ]; then
    cp .env.example .env
    echo "✓ .env file created from template"
    echo ""
    echo "⚠️  IMPORTANT: Edit .env file and add your XAI API key!"
    echo "   The default key is already set, but verify it's correct."
else
    echo "✓ .env file already exists"
fi

# Create data directories
echo ""
echo "[6/6] Creating data directories..."
mkdir -p data/memos
mkdir -p data/missions
echo "✓ Data directories created"

# Check Docker
echo ""
echo "Checking Docker installation..."
if command -v docker &> /dev/null; then
    echo "✓ Docker is installed"
    
    # Check for BlackArch container
    if docker ps -a --format '{{.Names}}' | grep -q "blackarch-full"; then
        echo "✓ BlackArch container found"
    else
        echo "⚠️  BlackArch container 'blackarch-full' not found"
        echo ""
        echo "To set up BlackArch Docker container:"
        echo "  1. Pull the image: docker pull blackarch/blackarch"
        echo "  2. Create container: docker run -it --name blackarch-full blackarch/blackarch"
        echo "  3. Add alias to ~/.zshrc: echo \"alias blackarch='docker start -ai blackarch-full'\" >> ~/.zshrc"
    fi
else
    echo "⚠️  Docker not found. Please install Docker to use BlackArch tools."
fi

echo ""
echo "========================================="
echo "  Setup Complete!"
echo "========================================="
echo ""
echo "Next steps:"
echo "  1. Edit .env file with your XAI API key (if not already set)"
echo "  2. Set up BlackArch Docker container (if not already done)"
echo "  3. Activate virtual environment: source $VENV_PATH/bin/activate"
echo "  4. Run: python main.py --help"
echo ""
echo "Quick start:"
echo "  source $VENV_PATH/bin/activate"
echo "  python main.py mission \"Gather information about example.com\""
echo ""

