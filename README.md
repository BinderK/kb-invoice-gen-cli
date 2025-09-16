# KB Invoice Generator CLI

A simple command-line tool for generating professional invoices for freelancers, contractors, and small businesses.

## Features

- 🚀 **Quick & Easy**: Generate invoices in seconds from the terminal
- 📄 **Professional PDFs**: Clean, professional invoice layouts
- ⚡ **Flexible Input**: Command-line arguments or interactive prompts
- 🔢 **Auto-numbering**: Automatic invoice numbering with manual override
- 💼 **Configurable Branding**: Customize your business information
- 📊 **Multiple Line Items**: Support for different tasks with varying rates
- 🎯 **Zero Dependencies**: Single executable after installation

## Installation

1. **Clone the repository:**
   ```bash
   git clone <repository-url>
   cd kb-invoice-gen-cli
   ```

2. **Create and activate conda environment:**
   ```bash
   conda create -n kb-freelance python=3.9
   conda activate kb-freelance
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Install the CLI tool:**
   ```bash
   pip install -e .
   ```

## Quick Start

### 1. Initial Setup
First, configure your business information:
```bash
kb-invoice --setup
```

### 2. Generate Your First Invoice

**Interactive Mode:**
```bash
kb-invoice
```

**Quick Single Line Item:**
```bash
kb-invoice -c "Acme Corp" -e "billing@acme.com" -d "Web development" -h 40 -r 75
```

**Multiple Line Items from JSON File:**
```bash
kb-invoice -c "Acme Corp" -e "billing@acme.com" --line-items items.json
```

**Multiple Line Items (Interactive):**
```bash
kb-invoice -c "Acme Corp" -e "billing@acme.com"
# Then add line items interactively
```

## Usage Examples

### Basic Usage
```bash
# Interactive mode - prompts for all information
kb-invoice

# Quick invoice with command-line arguments
kb-invoice -c "Client Name" -e "client@email.com" -d "Project work" -h 20 -r 50
```

### Advanced Usage
```bash
# Custom invoice number
kb-invoice -c "Client" -e "client@email.com" -d "Work" -h 10 -r 100 -n 2024-001

# Custom date and notes
kb-invoice -c "Client" -e "client@email.com" -d "Work" -h 10 -r 100 --date "2024-01-15" --notes "Rush job"

# Custom output filename
kb-invoice -c "Client" -e "client@email.com" -d "Work" -h 10 -r 100 -o "client_invoice.pdf"

# Multiple line items from JSON file
kb-invoice -c "Client" -e "client@email.com" --line-items project_items.json
```

### JSON Line Items Format
Create a JSON file with your line items:
```json
[
  {
    "description": "Frontend Development",
    "hours": 20,
    "rate": 80
  },
  {
    "description": "Backend Development", 
    "hours": 30,
    "rate": 90
  },
  {
    "description": "Testing & QA",
    "hours": 15,
    "rate": 70
  }
]
```

### Management Commands
```bash
# Reset invoice counter
kb-invoice --reset-counter 1

# Update business configuration
kb-invoice --setup
```

## Command Line Options

| Option | Short | Description |
|--------|-------|-------------|
| `--client-name` | `-c` | Client name |
| `--client-email` | `-e` | Client email |
| `--description` | `-d` | Work description |
| `--hours` | `-h` | Hours worked |
| `--rate` | `-r` | Hourly rate |
| `--invoice-number` | `-n` | Invoice number (overrides auto-increment) |
| `--date` | | Invoice date (YYYY-MM-DD format) |
| `--notes` | | Additional notes |
| `--line-items` | | JSON file containing line items array |
| `--output` | `-o` | Output PDF filename (default: invoice.pdf) |
| `--config` | | Configuration file path |
| `--reset-counter` | | Reset invoice number counter |
| `--setup` | | Run initial setup |

## Configuration

The tool creates a `invoice_config.json` file to store:
- Business information (name, address, email, phone)
- Invoice numbering counter
- Currency and payment terms
- Default settings

## File Structure

```
kb-invoice-gen-cli/
├── src/                    # Source code directory
│   ├── __init__.py        # Package initialization
│   ├── main.py            # Main CLI application entry point
│   ├── invoice_generator.py # Invoice data management
│   ├── pdf_generator.py   # PDF generation logic
│   └── cli_interface.py   # CLI interaction handling
├── tests/                  # Test suite
│   ├── __init__.py        # Test package initialization
│   ├── conftest.py        # Pytest configuration and fixtures
│   ├── test_invoice_generator.py # Unit tests for invoice generation
│   ├── test_pdf_generator.py # Unit tests for PDF generation
│   ├── test_cli_interface.py # Unit tests for CLI interface
│   └── test_main_integration.py # Integration tests
├── output/                 # Generated invoices (auto-created)
├── requirements.txt        # Python dependencies
├── setup.py               # Installation script
├── install.sh             # Easy installation script
├── run_tests.sh           # Test runner script
├── pytest.ini            # Pytest configuration
├── README.md              # This file
└── invoice_config.json    # Configuration (created on first run)
```

## Testing

The project includes comprehensive unit tests and integration tests with 97% code coverage.

### Running Tests

**Quick test run:**
```bash
./run_tests.sh
```

**Manual test execution:**
```bash
# Run all tests
python -m pytest tests/ -v

# Run with coverage
python -m pytest tests/ --cov=src --cov-report=term-missing

# Run specific test files
python -m pytest tests/test_invoice_generator.py -v
python -m pytest tests/test_pdf_generator.py -v
python -m pytest tests/test_cli_interface.py -v
python -m pytest tests/test_main_integration.py -v
```

**Test Structure:**
- `tests/test_invoice_generator.py` - Unit tests for invoice data management
- `tests/test_pdf_generator.py` - Unit tests for PDF generation
- `tests/test_cli_interface.py` - Unit tests for CLI interactions
- `tests/test_main_integration.py` - Integration tests for full CLI workflow

## Requirements

- Python 3.7+
- reportlab (for PDF generation)
- click (for CLI interface)
- pytest (for testing)
- pytest-cov (for coverage reporting)

## License

MIT License - feel free to use and modify as needed.

## Contributing

Contributions are welcome! Please feel free to submit issues and pull requests.

### Development Setup

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Ensure all tests pass: `./run_tests.sh`
6. Submit a pull request
