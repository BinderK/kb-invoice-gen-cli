"""
Unit tests for InvoiceGenerator class
"""

import json
import os
import tempfile
import pytest
from unittest.mock import patch, mock_open
from src.invoice_generator import InvoiceGenerator


class TestInvoiceGenerator:
    """Test cases for InvoiceGenerator class"""
    
    def setup_method(self):
        """Set up test fixtures before each test method"""
        self.temp_dir = tempfile.mkdtemp()
        self.config_file = os.path.join(self.temp_dir, "test_config.json")
        self.generator = InvoiceGenerator(self.config_file)
    
    def teardown_method(self):
        """Clean up after each test method"""
        # Clean up temp files
        if os.path.exists(self.config_file):
            os.remove(self.config_file)
        os.rmdir(self.temp_dir)
    
    def test_init_creates_default_config(self):
        """Test that initialization creates default config when file doesn't exist"""
        # Config file should be created with default values
        assert os.path.exists(self.config_file)
        
        with open(self.config_file, 'r') as f:
            config = json.load(f)
        
        assert config["business_name"] == "Your Business Name"
        assert config["business_address"] == "Your Address"
        assert config["business_email"] == "your.email@example.com"
        assert config["business_phone"] == "Your Phone"
        assert config["next_invoice_number"] == 1
        assert config["currency"] == "USD"
        assert config["payment_terms"] == "Net 30"
    
    def test_init_loads_existing_config(self):
        """Test that initialization loads existing config file"""
        # Create a custom config file
        custom_config = {
            "business_name": "Test Business",
            "business_address": "123 Test St",
            "business_email": "test@business.com",
            "business_phone": "555-0123",
            "next_invoice_number": 5,
            "currency": "EUR",
            "payment_terms": "Net 15"
        }
        
        with open(self.config_file, 'w') as f:
            json.dump(custom_config, f)
        
        # Create new generator instance
        generator = InvoiceGenerator(self.config_file)
        
        assert generator.config == custom_config
    
    def test_get_next_invoice_number(self):
        """Test invoice number auto-increment"""
        # First call should return 1 and increment to 2
        number1 = self.generator.get_next_invoice_number()
        assert number1 == 1
        
        # Second call should return 2 and increment to 3
        number2 = self.generator.get_next_invoice_number()
        assert number2 == 2
        
        # Verify config was updated
        assert self.generator.config["next_invoice_number"] == 3
    
    def test_reset_invoice_number(self):
        """Test resetting invoice number counter"""
        # First increment to 2
        self.generator.get_next_invoice_number()
        assert self.generator.config["next_invoice_number"] == 2
        
        # Reset to 100
        self.generator.reset_invoice_number(100)
        assert self.generator.config["next_invoice_number"] == 100
        
        # Next call should return 100
        number = self.generator.get_next_invoice_number()
        assert number == 100
        assert self.generator.config["next_invoice_number"] == 101
    
    def test_create_invoice_data_basic(self):
        """Test creating basic invoice data"""
        line_items = [
            {"description": "Web development", "hours": 40, "rate": 75.0},
            {"description": "Testing", "hours": 10, "rate": 50.0}
        ]
        
        invoice_data = self.generator.create_invoice_data(
            client_name="Test Client",
            client_email="client@test.com",
            line_items=line_items
        )
        
        # Check basic structure
        assert invoice_data["invoice_number"] == 1  # First invoice
        assert invoice_data["client_info"]["name"] == "Test Client"
        assert invoice_data["client_info"]["email"] == "client@test.com"
        assert len(invoice_data["line_items"]) == 2
        
        # Check calculations
        expected_subtotal = (40 * 75.0) + (10 * 50.0)  # 3000 + 500 = 3500
        assert invoice_data["subtotal"] == expected_subtotal
        assert invoice_data["tax_rate"] == 0.0
        assert invoice_data["tax_amount"] == 0.0
        assert invoice_data["total"] == expected_subtotal
        
        # Check business info from config
        assert invoice_data["business_info"]["name"] == "Your Business Name"
        assert invoice_data["currency"] == "USD"
        assert invoice_data["payment_terms"] == "Net 30"
    
    def test_create_invoice_data_with_custom_values(self):
        """Test creating invoice data with custom values"""
        line_items = [{"description": "Consulting", "hours": 5, "rate": 100.0}]
        
        invoice_data = self.generator.create_invoice_data(
            client_name="Custom Client",
            client_email="custom@test.com",
            line_items=line_items,
            invoice_number=999,
            date="2024-01-15",
            notes="Rush job"
        )
        
        assert invoice_data["invoice_number"] == 999
        assert invoice_data["date"] == "2024-01-15"
        assert invoice_data["notes"] == "Rush job"
        assert invoice_data["subtotal"] == 500.0
        assert invoice_data["total"] == 500.0
    
    def test_create_invoice_data_auto_date(self):
        """Test that date is auto-generated when not provided"""
        line_items = [{"description": "Work", "hours": 1, "rate": 50.0}]
        
        with patch('src.invoice_generator.datetime') as mock_datetime:
            mock_datetime.now.return_value.strftime.return_value = "2024-12-25"
            
            invoice_data = self.generator.create_invoice_data(
                client_name="Client",
                client_email="client@test.com",
                line_items=line_items
            )
            
            assert invoice_data["date"] == "2024-12-25"
    
    def test_save_config(self):
        """Test saving configuration"""
        # Modify config
        self.generator.config["business_name"] = "Modified Business"
        self.generator.config["next_invoice_number"] = 42
        
        # Save config
        self.generator.save_config()
        
        # Verify it was saved
        with open(self.config_file, 'r') as f:
            saved_config = json.load(f)
        
        assert saved_config["business_name"] == "Modified Business"
        assert saved_config["next_invoice_number"] == 42
    
    def test_create_invoice_data_empty_line_items(self):
        """Test that empty line items result in zero totals"""
        invoice_data = self.generator.create_invoice_data(
            client_name="Client",
            client_email="client@test.com",
            line_items=[]
        )
        
        assert invoice_data["subtotal"] == 0.0
        assert invoice_data["total"] == 0.0
    
    def test_create_invoice_data_with_tax(self):
        """Test invoice data creation with tax (future enhancement)"""
        # This test documents current behavior - tax is hardcoded to 0
        line_items = [{"description": "Work", "hours": 100, "rate": 10.0}]
        
        invoice_data = self.generator.create_invoice_data(
            client_name="Client",
            client_email="client@test.com",
            line_items=line_items
        )
        
        assert invoice_data["tax_rate"] == 0.0
        assert invoice_data["tax_amount"] == 0.0
        assert invoice_data["total"] == 1000.0  # No tax added
