"""
CLI Interface for handling user interactions and input collection.
"""

import sys
from typing import List, Dict


class CLIInterface:
    @staticmethod
    def get_line_items_interactive() -> List[Dict]:
        """Get line items through interactive prompts."""
        line_items = []
        
        while True:
            print("\n--- Line Item ---")
            description = input("Description (or 'done' to finish): ").strip()
            if description.lower() == 'done':
                break
            
            try:
                hours = float(input("Hours: "))
                rate = float(input("Rate per hour: $"))
                
                line_items.append({
                    "description": description,
                    "hours": hours,
                    "rate": rate
                })
                
                print(f"Added: {description} - {hours}h @ ${rate}/h = ${hours * rate:.2f}")
                
            except ValueError:
                print("Invalid input. Please enter numeric values for hours and rate.")
        
        return line_items
    
    @staticmethod
    def get_client_info_interactive() -> tuple[str, str]:
        """Get client information through interactive prompts."""
        client_name = input("Client Name: ").strip()
        client_email = input("Client Email: ").strip()
        return client_name, client_email
    
    @staticmethod
    def get_notes_interactive() -> str:
        """Get additional notes through interactive prompts."""
        return input("Additional notes (optional): ").strip()
    
    @staticmethod
    def validate_required_fields(client_name: str, client_email: str, line_items: List[Dict]) -> bool:
        """Validate that all required fields are provided."""
        if not client_name or not client_email:
            print("Error: Client name and email are required.")
            return False
        
        if not line_items:
            print("Error: At least one line item is required.")
            return False
        
        return True
    
    @staticmethod
    def print_success_message(output_path: str, invoice_data: Dict):
        """Print success message after invoice generation."""
        print(f"\n✅ Invoice generated successfully!")
        print(f"📄 File: {output_path}")
        print(f"📊 Invoice #{invoice_data['invoice_number']} - Total: ${invoice_data['total']:.2f}")
    
    @staticmethod
    def print_error_message(error: str):
        """Print error message and exit."""
        print(f"Error generating invoice: {error}")
        sys.exit(1)
