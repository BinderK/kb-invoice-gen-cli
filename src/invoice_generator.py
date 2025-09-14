"""
Invoice Generator class for creating and managing invoices.
"""

import json
import os
from datetime import datetime
from typing import Dict, List, Optional


class InvoiceGenerator:
    def __init__(self, config_file: str = "invoice_config.json"):
        self.config_file = config_file
        self.config = self.load_config()
    
    def load_config(self) -> Dict:
        """Load configuration from file or create default."""
        if os.path.exists(self.config_file):
            with open(self.config_file, 'r') as f:
                return json.load(f)
        else:
            return self.create_default_config()
    
    def create_default_config(self) -> Dict:
        """Create default configuration."""
        config = {
            "business_name": "Your Business Name",
            "business_address": "Your Address",
            "business_email": "your.email@example.com",
            "business_phone": "Your Phone",
            "next_invoice_number": 1,
            "currency": "USD",
            "payment_terms": "Net 30"
        }
        self.save_config(config)
        return config
    
    def save_config(self, config: Dict = None):
        """Save configuration to file."""
        if config is None:
            config = self.config
        with open(self.config_file, 'w') as f:
            json.dump(config, f, indent=2)
    
    def get_next_invoice_number(self) -> int:
        """Get the next invoice number and increment it."""
        number = self.config["next_invoice_number"]
        self.config["next_invoice_number"] = number + 1
        self.save_config()
        return number
    
    def reset_invoice_number(self, new_number: int):
        """Reset the invoice number counter."""
        self.config["next_invoice_number"] = new_number
        self.save_config()
    
    def create_invoice_data(self, client_name: str, client_email: str, 
                          line_items: List[Dict], invoice_number: Optional[int] = None,
                          date: Optional[str] = None, notes: str = "") -> Dict:
        """Create invoice data structure."""
        if invoice_number is None:
            invoice_number = self.get_next_invoice_number()
        
        if date is None:
            date = datetime.now().strftime("%Y-%m-%d")
        
        # Calculate totals
        subtotal = sum(item["hours"] * item["rate"] for item in line_items)
        tax_rate = 0.0  # Can be made configurable later
        tax_amount = subtotal * tax_rate
        total = subtotal + tax_amount
        
        return {
            "invoice_number": invoice_number,
            "date": date,
            "business_info": {
                "name": self.config["business_name"],
                "address": self.config["business_address"],
                "email": self.config["business_email"],
                "phone": self.config["business_phone"]
            },
            "client_info": {
                "name": client_name,
                "email": client_email
            },
            "line_items": line_items,
            "subtotal": subtotal,
            "tax_rate": tax_rate,
            "tax_amount": tax_amount,
            "total": total,
            "currency": self.config["currency"],
            "payment_terms": self.config["payment_terms"],
            "notes": notes
        }
