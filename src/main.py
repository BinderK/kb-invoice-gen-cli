#!/usr/bin/env python3
"""
KB Invoice Generator CLI - Main application entry point.
"""

import click
import json
import os
import sys
from pathlib import Path

# Add src directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from invoice_generator import InvoiceGenerator
from pdf_generator import PDFGenerator
from cli_interface import CLIInterface


def load_line_items_from_json(file_path: str) -> list:
    """Load and validate line items from JSON file."""
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Line items file not found: {file_path}")
    
    try:
        with open(file_path, 'r') as f:
            data = json.load(f)
    except json.JSONDecodeError as e:
        raise ValueError(f"Invalid JSON in line items file: {e}")
    
    # Validate that data is a list
    if not isinstance(data, list):
        raise ValueError("Line items file must contain a JSON array")
    
    # Validate each line item
    validated_items = []
    for i, item in enumerate(data):
        if not isinstance(item, dict):
            raise ValueError(f"Line item {i+1} must be a JSON object")
        
        required_fields = ['description', 'hours', 'rate']
        for field in required_fields:
            if field not in item:
                raise ValueError(f"Line item {i+1} missing required field: {field}")
        
        try:
            hours = float(item['hours'])
            rate = float(item['rate'])
        except (ValueError, TypeError):
            raise ValueError(f"Line item {i+1}: hours and rate must be numbers")
        
        if hours < 0 or rate < 0:
            raise ValueError(f"Line item {i+1}: hours and rate must be positive")
        
        validated_items.append({
            'description': str(item['description']),
            'hours': hours,
            'rate': rate
        })
    
    if not validated_items:
        raise ValueError("Line items file must contain at least one item")
    
    return validated_items


@click.command()
@click.option('--client-name', '-c', help='Client name')
@click.option('--client-email', '-e', help='Client email')
@click.option('--description', '-d', help='Work description')
@click.option('--hours', '-h', type=float, help='Hours worked')
@click.option('--rate', '-r', type=float, help='Hourly rate')
@click.option('--invoice-number', '-n', type=int, help='Invoice number (overrides auto-increment)')
@click.option('--date', help='Invoice date (YYYY-MM-DD format)')
@click.option('--notes', help='Additional notes')
@click.option('--line-items', help='JSON file containing line items array')
@click.option('--output', '-o', default='invoice.pdf', help='Output PDF filename')
@click.option('--config', help='Configuration file path')
@click.option('--reset-counter', type=int, help='Reset invoice number counter to specified value')
@click.option('--setup', is_flag=True, help='Run initial setup to configure business info')
def main(client_name, client_email, description, hours, rate, invoice_number, 
         date, notes, line_items, output, config, reset_counter, setup):
    """
    KB Invoice Generator - Create professional invoices from the command line.
    
    Examples:
    # Interactive mode
    kb-invoice
    
    # Quick single line item
    kb-invoice -c "Acme Corp" -e "billing@acme.com" -d "Web development" -h 40 -r 75
    
    # Multiple line items from JSON file
    kb-invoice -c "Acme Corp" -e "billing@acme.com" --line-items items.json
    
    # Multiple line items (interactive)
    kb-invoice -c "Acme Corp" -e "billing@acme.com"
    
    # Setup business info
    kb-invoice --setup
    """
    
    # Initialize components
    config_file = config if config else "invoice_config.json"
    generator = InvoiceGenerator(config_file)
    pdf_generator = PDFGenerator()
    cli = CLIInterface()
    
    # Handle setup
    if setup:
        print("=== Business Information Setup ===")
        generator.config["business_name"] = input("Business Name: ").strip() or generator.config["business_name"]
        generator.config["business_address"] = input("Business Address: ").strip() or generator.config["business_address"]
        generator.config["business_email"] = input("Business Email: ").strip() or generator.config["business_email"]
        generator.config["business_phone"] = input("Business Phone: ").strip() or generator.config["business_phone"]
        generator.config["currency"] = input("Currency (USD): ").strip() or "USD"
        generator.config["payment_terms"] = input("Payment Terms (Net 30): ").strip() or "Net 30"
        generator.save_config()
        print("Configuration saved!")
        return
    
    # Handle counter reset
    if reset_counter is not None:
        generator.reset_invoice_number(reset_counter)
        print(f"Invoice counter reset to {reset_counter}")
        return
    
    # Get client info
    if not client_name or not client_email:
        if not client_name:
            client_name = input("Client Name: ").strip()
        if not client_email:
            client_email = input("Client Email: ").strip()
    
    # Get line items
    invoice_line_items = []
    
    # If JSON line items file provided
    if line_items:
        try:
            invoice_line_items = load_line_items_from_json(line_items)
            print(f"Loaded {len(invoice_line_items)} line items from JSON file")
            for item in invoice_line_items:
                total = item['hours'] * item['rate']
                print(f"  - {item['description']}: {item['hours']}h @ ${item['rate']}/h = ${total:.2f}")
        except (FileNotFoundError, ValueError) as e:
            print(f"Error loading line items: {e}")
            sys.exit(1)
    # If single line item provided via args
    elif description and hours is not None and rate is not None:
        invoice_line_items.append({
            "description": description,
            "hours": hours,
            "rate": rate
        })
        print(f"Added: {description} - {hours}h @ ${rate}/h = ${hours * rate:.2f}")
    else:
        # Interactive mode for line items
        invoice_line_items = cli.get_line_items_interactive()
    
    # Validate required fields
    if not cli.validate_required_fields(client_name, client_email, invoice_line_items):
        sys.exit(1)
    
    # Get additional info
    if not notes:
        notes = cli.get_notes_interactive()
    
    # Create and generate invoice
    try:
        invoice_data = generator.create_invoice_data(
            client_name=client_name,
            client_email=client_email,
            line_items=invoice_line_items,
            invoice_number=invoice_number,
            date=date,
            notes=notes
        )
        
        output_path = pdf_generator.generate_pdf(invoice_data, output)
        cli.print_success_message(output_path, invoice_data)
        
    except Exception as e:
        cli.print_error_message(str(e))


if __name__ == "__main__":
    main()
