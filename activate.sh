#!/bin/bash
# Quick activation script for ASIS:ANRIL virtual environment

VENV_PATH="$HOME/.asis_anril_venv"

if [ -d "$VENV_PATH" ]; then
    source "$VENV_PATH/bin/activate"
    echo "✓ ASIS:ANRIL virtual environment activated"
    echo ""
    echo "You can now run:"
    echo "  python main.py --help"
    echo "  python main.py mission \"Your mission here\""
else
    echo "❌ Virtual environment not found at $VENV_PATH"
    echo "Please run ./setup.sh first"
    exit 1
fi
