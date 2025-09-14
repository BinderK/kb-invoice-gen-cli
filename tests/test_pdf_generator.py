"""
Unit tests for PDFGenerator class
"""

import os
import tempfile
import pytest
from unittest.mock import patch, MagicMock
from src.pdf_generator import PDFGenerator


class TestPDFGenerator:
    """Test cases for PDFGenerator class"""
    
    def setup_method(self):
        """Set up test fixtures before each test method"""
        self.temp_dir = tempfile.mkdtemp()
        self.pdf_generator = PDFGenerator(self.temp_dir)
    
    def teardown_method(self):
        """Clean up after each test method"""
        # Clean up temp files
        import shutil
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)
    
    def test_init_creates_output_directory(self):
        """Test that initialization creates output directory"""
        assert os.path.exists(self.temp_dir)
        assert os.path.isdir(self.temp_dir)
    
    def test_init_creates_nonexistent_directory(self):
        """Test that initialization creates directory if it doesn't exist"""
        new_dir = os.path.join(self.temp_dir, "new_output")
        pdf_gen = PDFGenerator(new_dir)
        
        assert os.path.exists(new_dir)
        assert os.path.isdir(new_dir)
    
    def test_generate_pdf_basic(self):
        """Test basic PDF generation"""
        invoice_data = {
            "invoice_number": 1,
            "date": "2024-01-15",
            "business_info": {
                "name": "Test Business",
                "address": "123 Test St",
                "email": "test@business.com",
                "phone": "555-0123"
            },
            "client_info": {
                "name": "Test Client",
                "email": "client@test.com"
            },
            "line_items": [
                {"description": "Web development", "hours": 40, "rate": 75.0},
                {"description": "Testing", "hours": 10, "rate": 50.0}
            ],
            "subtotal": 3500.0,
            "tax_rate": 0.0,
            "tax_amount": 0.0,
            "total": 3500.0,
            "currency": "USD",
            "payment_terms": "Net 30",
            "notes": "Test invoice"
        }
        
        output_path = self.pdf_generator.generate_pdf(invoice_data, "test_invoice.pdf")
        
        # Check that file was created
        assert os.path.exists(output_path)
        assert output_path.endswith("test_invoice.pdf")
        assert os.path.getsize(output_path) > 0  # File has content
    
    def test_generate_pdf_adds_extension(self):
        """Test that PDF extension is added if not provided"""
        invoice_data = self._create_minimal_invoice_data()
        
        output_path = self.pdf_generator.generate_pdf(invoice_data, "test_invoice")
        
        assert output_path.endswith("test_invoice.pdf")
        assert os.path.exists(output_path)
    
    def test_generate_pdf_with_tax(self):
        """Test PDF generation with tax"""
        invoice_data = {
            "invoice_number": 2,
            "date": "2024-01-15",
            "business_info": {
                "name": "Test Business",
                "address": "123 Test St",
                "email": "test@business.com",
                "phone": "555-0123"
            },
            "client_info": {
                "name": "Test Client",
                "email": "client@test.com"
            },
            "line_items": [
                {"description": "Work", "hours": 100, "rate": 10.0}
            ],
            "subtotal": 1000.0,
            "tax_rate": 0.1,  # 10% tax
            "tax_amount": 100.0,
            "total": 1100.0,
            "currency": "USD",
            "payment_terms": "Net 15",
            "notes": ""
        }
        
        output_path = self.pdf_generator.generate_pdf(invoice_data, "taxed_invoice.pdf")
        
        assert os.path.exists(output_path)
        assert os.path.getsize(output_path) > 0
    
    def test_generate_pdf_empty_notes(self):
        """Test PDF generation with empty notes"""
        invoice_data = self._create_minimal_invoice_data()
        invoice_data["notes"] = ""
        
        output_path = self.pdf_generator.generate_pdf(invoice_data, "empty_notes.pdf")
        
        assert os.path.exists(output_path)
        assert os.path.getsize(output_path) > 0
    
    def test_generate_pdf_empty_payment_terms(self):
        """Test PDF generation with empty payment terms"""
        invoice_data = self._create_minimal_invoice_data()
        invoice_data["payment_terms"] = ""
        
        output_path = self.pdf_generator.generate_pdf(invoice_data, "empty_terms.pdf")
        
        assert os.path.exists(output_path)
        assert os.path.getsize(output_path) > 0
    
    def test_generate_pdf_multiple_line_items(self):
        """Test PDF generation with multiple line items"""
        invoice_data = {
            "invoice_number": 3,
            "date": "2024-01-15",
            "business_info": {
                "name": "Test Business",
                "address": "123 Test St",
                "email": "test@business.com",
                "phone": "555-0123"
            },
            "client_info": {
                "name": "Test Client",
                "email": "client@test.com"
            },
            "line_items": [
                {"description": "Frontend Development", "hours": 20, "rate": 80.0},
                {"description": "Backend Development", "hours": 30, "rate": 90.0},
                {"description": "Database Design", "hours": 10, "rate": 100.0},
                {"description": "Testing & QA", "hours": 15, "rate": 70.0}
            ],
            "subtotal": 2000.0 + 2700.0 + 1000.0 + 1050.0,  # 6750.0
            "tax_rate": 0.0,
            "tax_amount": 0.0,
            "total": 6750.0,
            "currency": "USD",
            "payment_terms": "Net 30",
            "notes": "Multi-phase project"
        }
        
        output_path = self.pdf_generator.generate_pdf(invoice_data, "multi_items.pdf")
        
        assert os.path.exists(output_path)
        assert os.path.getsize(output_path) > 0
    
    def test_generate_pdf_special_characters(self):
        """Test PDF generation with special characters in text"""
        invoice_data = self._create_minimal_invoice_data()
        invoice_data["business_info"]["name"] = "Test & Associates, LLC"
        invoice_data["client_info"]["name"] = "Client's Company"
        invoice_data["line_items"][0]["description"] = "Web Development & Testing"
        invoice_data["notes"] = "Special characters: <>&\"'"
        
        output_path = self.pdf_generator.generate_pdf(invoice_data, "special_chars.pdf")
        
        assert os.path.exists(output_path)
        assert os.path.getsize(output_path) > 0
    
    def test_generate_pdf_large_numbers(self):
        """Test PDF generation with large monetary values"""
        invoice_data = self._create_minimal_invoice_data()
        invoice_data["line_items"] = [
            {"description": "Enterprise Development", "hours": 1000, "rate": 150.0}
        ]
        invoice_data["subtotal"] = 150000.0
        invoice_data["total"] = 150000.0
        
        output_path = self.pdf_generator.generate_pdf(invoice_data, "large_amounts.pdf")
        
        assert os.path.exists(output_path)
        assert os.path.getsize(output_path) > 0
    
    def _create_minimal_invoice_data(self):
        """Helper method to create minimal invoice data for testing"""
        return {
            "invoice_number": 1,
            "date": "2024-01-15",
            "business_info": {
                "name": "Test Business",
                "address": "123 Test St",
                "email": "test@business.com",
                "phone": "555-0123"
            },
            "client_info": {
                "name": "Test Client",
                "email": "client@test.com"
            },
            "line_items": [
                {"description": "Test Work", "hours": 10, "rate": 50.0}
            ],
            "subtotal": 500.0,
            "tax_rate": 0.0,
            "tax_amount": 0.0,
            "total": 500.0,
            "currency": "USD",
            "payment_terms": "Net 30",
            "notes": "Test invoice"
        }
