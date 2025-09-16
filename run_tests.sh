#!/bin/bash

# Test runner script for KB Invoice Generator CLI

echo "🧪 Running KB Invoice Generator CLI Tests..."
echo "=============================================="

# Check if conda environment is activated
if [[ "$CONDA_DEFAULT_ENV" != "kb-freelance" ]]; then
    echo "⚠️  Warning: kb-freelance conda environment not activated."
    echo "   Please run: conda activate kb-freelance"
    echo ""
fi

# Run tests with coverage
echo "Running unit tests and integration tests..."
python -m pytest tests/ -v --cov=src --cov-report=term-missing --cov-report=html:htmlcov

# Check if tests passed
if [ $? -eq 0 ]; then
    echo ""
    echo "✅ All tests passed!"
    echo "📊 Coverage report generated in htmlcov/index.html"
    echo ""
    echo "To run specific tests:"
    echo "  python -m pytest tests/test_invoice_generator.py -v"
    echo "  python -m pytest tests/test_pdf_generator.py -v"
    echo "  python -m pytest tests/test_cli_interface.py -v"
    echo "  python -m pytest tests/test_main_integration.py -v"
    echo "  python -m pytest tests/test_json_line_items.py -v"
else
    echo ""
    echo "❌ Some tests failed. Please check the output above."
    exit 1
fi
