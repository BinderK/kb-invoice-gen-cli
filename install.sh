#!/bin/bash

# KB Invoice Generator CLI Installation Script

echo "🚀 Installing KB Invoice Generator CLI..."

# Check if conda is available
if ! command -v conda &> /dev/null; then
    echo "❌ Conda is not installed. Please install Anaconda or Miniconda first."
    exit 1
fi

# Create conda environment if it doesn't exist
if ! conda env list | grep -q "kb-freelance"; then
    echo "📦 Creating conda environment 'kb-freelance'..."
    conda create -n kb-freelance python=3.9 -y
fi

# Activate environment and install dependencies
echo "🔧 Activating environment and installing dependencies..."
eval "$(conda shell.bash hook)"
conda activate kb-freelance

# Install Python dependencies
pip install -r requirements.txt

# Install the CLI tool
pip install -e .

echo "✅ Installation complete!"
echo ""
echo "🎉 KB Invoice Generator CLI is ready to use!"
echo ""
echo "Next steps:"
echo "1. Activate the environment: conda activate kb-freelance"
echo "2. Run setup: kb-invoice --setup"
echo "3. Generate your first invoice: kb-invoice"
echo ""
echo "For help: kb-invoice --help"
