"""
Integration tests for main CLI functionality
"""

import os
import tempfile
import pytest
from unittest.mock import patch, MagicMock
from click.testing import CliRunner
from src.main import main


class TestMainIntegration:
    """Integration test cases for main CLI functionality"""
    
    def setup_method(self):
        """Set up test fixtures before each test method"""
        self.temp_dir = tempfile.mkdtemp()
        self.config_file = os.path.join(self.temp_dir, "test_config.json")
        self.runner = CliRunner()
    
    def teardown_method(self):
        """Clean up after each test method"""
        import shutil
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)
    
    def test_help_command(self):
        """Test that help command works"""
        result = self.runner.invoke(main, ['--help'])
        
        assert result.exit_code == 0
        assert "KB Invoice Generator" in result.output
        assert "--client-name" in result.output
        assert "--setup" in result.output
    
    def test_setup_command(self):
        """Test setup command with input"""
        with patch('builtins.input') as mock_input:
            mock_input.side_effect = [
                "Test Business",
                "123 Test St",
                "test@business.com",
                "555-0123",
                "USD",
                "Net 30"
            ]
            
            result = self.runner.invoke(main, ['--setup', '--config', self.config_file])
        
        assert result.exit_code == 0
        assert "Configuration saved!" in result.output
        
        # Verify config file was created with correct values
        assert os.path.exists(self.config_file)
        import json
        with open(self.config_file, 'r') as f:
            config = json.load(f)
        
        assert config["business_name"] == "Test Business"
        assert config["business_address"] == "123 Test St"
        assert config["business_email"] == "test@business.com"
        assert config["business_phone"] == "555-0123"
        assert config["currency"] == "USD"
        assert config["payment_terms"] == "Net 30"
    
    def test_reset_counter_command(self):
        """Test reset counter command"""
        # First create a config file
        with patch('builtins.input') as mock_input:
            mock_input.side_effect = ["Test Business", "123 Test St", "test@business.com", "555-0123", "USD", "Net 30"]
            self.runner.invoke(main, ['--setup', '--config', self.config_file])
        
        # Test reset counter
        result = self.runner.invoke(main, ['--reset-counter', '100', '--config', self.config_file])
        
        assert result.exit_code == 0
        assert "Invoice counter reset to 100" in result.output
        
        # Verify counter was reset
        import json
        with open(self.config_file, 'r') as f:
            config = json.load(f)
        assert config["next_invoice_number"] == 100
    
    def test_quick_invoice_generation(self):
        """Test quick invoice generation with command line arguments"""
        # First create a config file
        with patch('builtins.input') as mock_input:
            mock_input.side_effect = ["Test Business", "123 Test St", "test@business.com", "555-0123", "USD", "Net 30"]
            self.runner.invoke(main, ['--setup', '--config', self.config_file])
        
        # Generate invoice with command line arguments
        with patch('builtins.input') as mock_input:
            mock_input.return_value = ""  # Empty notes
            result = self.runner.invoke(main, [
                '--client-name', 'Test Client',
                '--client-email', 'client@test.com',
                '--description', 'Web development',
                '--hours', '40',
                '--rate', '75',
                '--output', 'test_invoice.pdf',
                '--config', self.config_file
            ])
        
        assert result.exit_code == 0
        assert "Invoice generated successfully!" in result.output
        assert "test_invoice.pdf" in result.output
        assert "Invoice #1" in result.output
        assert "$3000.00" in result.output
        
        # Verify PDF was created in output directory
        pdf_path = os.path.join("output", "test_invoice.pdf")
        assert os.path.exists(pdf_path)
        assert os.path.getsize(pdf_path) > 0
    
    def test_interactive_invoice_generation(self):
        """Test interactive invoice generation"""
        # First create a config file
        with patch('builtins.input') as mock_input:
            mock_input.side_effect = ["Test Business", "123 Test St", "test@business.com", "555-0123", "USD", "Net 30"]
            self.runner.invoke(main, ['--setup', '--config', self.config_file])
        
        # Generate invoice interactively
        with patch('builtins.input') as mock_input:
            mock_input.side_effect = [
                "Interactive Client",
                "interactive@test.com",
                "Frontend work",
                "20",
                "80",
                "Backend work",
                "30",
                "90",
                "done",
                "Test notes"
            ]
            
            result = self.runner.invoke(main, ['--config', self.config_file])
        
        assert result.exit_code == 0
        assert "Invoice generated successfully!" in result.output
        assert "Invoice #1" in result.output
        
        # Verify PDF was created in output directory
        pdf_path = os.path.join("output", "invoice.pdf")
        assert os.path.exists(pdf_path)
        assert os.path.getsize(pdf_path) > 0
    
    def test_mixed_mode_invoice_generation(self):
        """Test mixed mode - some args provided, some interactive"""
        # First create a config file
        with patch('builtins.input') as mock_input:
            mock_input.side_effect = ["Test Business", "123 Test St", "test@business.com", "555-0123", "USD", "Net 30"]
            self.runner.invoke(main, ['--setup', '--config', self.config_file])
        
        # Provide client info via args, but use interactive for line items
        with patch('builtins.input') as mock_input:
            mock_input.side_effect = [
                "Mixed work",
                "25",
                "100",
                "done",
                "Mixed mode test"
            ]
            
            result = self.runner.invoke(main, [
                '--client-name', 'Mixed Client',
                '--client-email', 'mixed@test.com',
                '--config', self.config_file
            ])
        
        assert result.exit_code == 0
        assert "Invoice generated successfully!" in result.output
    
    def test_custom_invoice_number(self):
        """Test custom invoice number override"""
        # First create a config file
        with patch('builtins.input') as mock_input:
            mock_input.side_effect = ["Test Business", "123 Test St", "test@business.com", "555-0123", "USD", "Net 30"]
            self.runner.invoke(main, ['--setup', '--config', self.config_file])
        
        # Generate invoice with custom number
        with patch('builtins.input') as mock_input:
            mock_input.return_value = ""  # Empty notes
            result = self.runner.invoke(main, [
                '--client-name', 'Custom Client',
                '--client-email', 'custom@test.com',
                '--description', 'Custom work',
                '--hours', '10',
                '--rate', '50',
                '--invoice-number', '999',
                '--config', self.config_file
            ])
        
        assert result.exit_code == 0
        assert "Invoice #999" in result.output
    
    def test_custom_date(self):
        """Test custom invoice date"""
        # First create a config file
        with patch('builtins.input') as mock_input:
            mock_input.side_effect = ["Test Business", "123 Test St", "test@business.com", "555-0123", "USD", "Net 30"]
            self.runner.invoke(main, ['--setup', '--config', self.config_file])
        
        # Generate invoice with custom date
        with patch('builtins.input') as mock_input:
            mock_input.return_value = ""  # Empty notes
            result = self.runner.invoke(main, [
                '--client-name', 'Date Client',
                '--client-email', 'date@test.com',
                '--description', 'Date work',
                '--hours', '5',
                '--rate', '100',
                '--date', '2024-12-25',
                '--config', self.config_file
            ])
        
        assert result.exit_code == 0
        assert "Invoice generated successfully!" in result.output
    
    def test_error_handling_missing_client_info(self):
        """Test error handling when client info is missing"""
        # First create a config file
        with patch('builtins.input') as mock_input:
            mock_input.side_effect = ["Test Business", "123 Test St", "test@business.com", "555-0123", "USD", "Net 30"]
            self.runner.invoke(main, ['--setup', '--config', self.config_file])
        
        # Try to generate invoice without client info
        with patch('builtins.input') as mock_input:
            mock_input.side_effect = ["", "client@test.com", "Work", "10", "50", "done", ""]
            
            result = self.runner.invoke(main, ['--config', self.config_file])
        
        assert result.exit_code == 1
        assert "Client name and email are required" in result.output
    
    def test_error_handling_no_line_items(self):
        """Test error handling when no line items are provided"""
        # First create a config file
        with patch('builtins.input') as mock_input:
            mock_input.side_effect = ["Test Business", "123 Test St", "test@business.com", "555-0123", "USD", "Net 30"]
            self.runner.invoke(main, ['--setup', '--config', self.config_file])
        
        # Try to generate invoice without line items
        with patch('builtins.input') as mock_input:
            mock_input.side_effect = ["Test Client", "client@test.com", "done", ""]
            
            result = self.runner.invoke(main, ['--config', self.config_file])
        
        assert result.exit_code == 1
        assert "At least one line item is required" in result.output
