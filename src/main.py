#!/usr/bin/env python3
"""
KB Invoice Generator CLI - Main application entry point.
"""

import click
import sys
from pathlib import Path

# Add src directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from invoice_generator import InvoiceGenerator
from pdf_generator import PDFGenerator
from cli_interface import CLIInterface


@click.command()
@click.option('--client-name', '-c', help='Client name')
@click.option('--client-email', '-e', help='Client email')
@click.option('--description', '-d', help='Work description')
@click.option('--hours', '-h', type=float, help='Hours worked')
@click.option('--rate', '-r', type=float, help='Hourly rate')
@click.option('--invoice-number', '-n', type=int, help='Invoice number (overrides auto-increment)')
@click.option('--date', help='Invoice date (YYYY-MM-DD format)')
@click.option('--notes', help='Additional notes')
@click.option('--output', '-o', default='invoice.pdf', help='Output PDF filename')
@click.option('--config', help='Configuration file path')
@click.option('--reset-counter', type=int, help='Reset invoice number counter to specified value')
@click.option('--setup', is_flag=True, help='Run initial setup to configure business info')
def main(client_name, client_email, description, hours, rate, invoice_number, 
         date, notes, output, config, reset_counter, setup):
    """
    KB Invoice Generator - Create professional invoices from the command line.
    
    Examples:
    # Interactive mode
    kb-invoice
    
    # Quick single line item
    kb-invoice -c "Acme Corp" -e "billing@acme.com" -d "Web development" -h 40 -r 75
    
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
    line_items = []
    
    # If single line item provided via args
    if description and hours is not None and rate is not None:
        line_items.append({
            "description": description,
            "hours": hours,
            "rate": rate
        })
        print(f"Added: {description} - {hours}h @ ${rate}/h = ${hours * rate:.2f}")
    else:
        # Interactive mode for line items
        line_items = cli.get_line_items_interactive()
    
    # Validate required fields
    if not cli.validate_required_fields(client_name, client_email, line_items):
        sys.exit(1)
    
    # Get additional info
    if not notes:
        notes = cli.get_notes_interactive()
    
    # Create and generate invoice
    try:
        invoice_data = generator.create_invoice_data(
            client_name=client_name,
            client_email=client_email,
            line_items=line_items,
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
