"""
Unit tests for CLIInterface class - Fixed version
"""

import pytest
import sys
from unittest.mock import patch, MagicMock, call
from src.cli_interface import CLIInterface


class TestCLIInterface:
    """Test cases for CLIInterface class"""
    
    def setup_method(self):
        """Set up test fixtures before each test method"""
        self.cli = CLIInterface()
    
    @patch('builtins.input')
    def test_get_line_items_interactive_single_item(self, mock_input):
        """Test getting a single line item through interactive prompts"""
        mock_input.side_effect = ["Web development", "40", "75", "done"]
        
        line_items = self.cli.get_line_items_interactive()
        
        assert len(line_items) == 1
        assert line_items[0]["description"] == "Web development"
        assert line_items[0]["hours"] == 40.0
        assert line_items[0]["rate"] == 75.0
    
    @patch('builtins.input')
    def test_get_line_items_interactive_multiple_items(self, mock_input):
        """Test getting multiple line items through interactive prompts"""
        mock_input.side_effect = [
            "Frontend work", "20", "80",
            "Backend work", "30", "90",
            "Testing", "10", "60",
            "done"
        ]
        
        line_items = self.cli.get_line_items_interactive()
        
        assert len(line_items) == 3
        assert line_items[0]["description"] == "Frontend work"
        assert line_items[0]["hours"] == 20.0
        assert line_items[0]["rate"] == 80.0
        assert line_items[1]["description"] == "Backend work"
        assert line_items[1]["hours"] == 30.0
        assert line_items[1]["rate"] == 90.0
        assert line_items[2]["description"] == "Testing"
        assert line_items[2]["hours"] == 10.0
        assert line_items[2]["rate"] == 60.0
    
    @patch('builtins.input')
    def test_get_line_items_interactive_invalid_input(self, mock_input):
        """Test handling invalid input in line items"""
        mock_input.side_effect = [
            "Valid work", "invalid_hours", "40", "75",  # Invalid hours, then valid
            "done"
        ]
        
        # Mock print to capture output
        with patch('builtins.print') as mock_print:
            line_items = self.cli.get_line_items_interactive()
        
        # Should have one valid item
        assert len(line_items) == 1
        assert line_items[0]["description"] == "Valid work"
        assert line_items[0]["hours"] == 40.0
        assert line_items[0]["rate"] == 75.0
        
        # Should have printed error message
        mock_print.assert_called_with("Invalid input. Please enter numeric values for hours and rate.")
    
    @patch('builtins.input')
    def test_get_line_items_interactive_empty_description(self, mock_input):
        """Test handling empty description (should be treated as 'done')"""
        mock_input.side_effect = ["done"]  # Just done, no empty string
        
        line_items = self.cli.get_line_items_interactive()
        
        assert len(line_items) == 0
    
    @patch('builtins.input')
    def test_get_client_info_interactive(self, mock_input):
        """Test getting client information through interactive prompts"""
        mock_input.side_effect = ["Test Client", "client@test.com"]
        
        client_name, client_email = self.cli.get_client_info_interactive()
        
        assert client_name == "Test Client"
        assert client_email == "client@test.com"
    
    @patch('builtins.input')
    def test_get_notes_interactive(self, mock_input):
        """Test getting notes through interactive prompts"""
        mock_input.return_value = "This is a test note"
        
        notes = self.cli.get_notes_interactive()
        
        assert notes == "This is a test note"
    
    @patch('builtins.input')
    def test_get_notes_interactive_empty(self, mock_input):
        """Test getting empty notes through interactive prompts"""
        mock_input.return_value = ""
        
        notes = self.cli.get_notes_interactive()
        
        assert notes == ""
    
    def test_validate_required_fields_valid(self):
        """Test validation with valid required fields"""
        line_items = [{"description": "Work", "hours": 10, "rate": 50.0}]
        
        result = self.cli.validate_required_fields("Test Client", "client@test.com", line_items)
        
        assert result is True
    
    def test_validate_required_fields_missing_client_name(self):
        """Test validation with missing client name"""
        line_items = [{"description": "Work", "hours": 10, "rate": 50.0}]
        
        with patch('builtins.print') as mock_print:
            result = self.cli.validate_required_fields("", "client@test.com", line_items)
        
        assert result is False
        mock_print.assert_called_with("Error: Client name and email are required.")
    
    def test_validate_required_fields_missing_client_email(self):
        """Test validation with missing client email"""
        line_items = [{"description": "Work", "hours": 10, "rate": 50.0}]
        
        with patch('builtins.print') as mock_print:
            result = self.cli.validate_required_fields("Test Client", "", line_items)
        
        assert result is False
        mock_print.assert_called_with("Error: Client name and email are required.")
    
    def test_validate_required_fields_empty_line_items(self):
        """Test validation with empty line items"""
        with patch('builtins.print') as mock_print:
            result = self.cli.validate_required_fields("Test Client", "client@test.com", [])
        
        assert result is False
        mock_print.assert_called_with("Error: At least one line item is required.")
    
    def test_validate_required_fields_none_line_items(self):
        """Test validation with None line items"""
        with patch('builtins.print') as mock_print:
            result = self.cli.validate_required_fields("Test Client", "client@test.com", None)
        
        assert result is False
        mock_print.assert_called_with("Error: At least one line item is required.")
    
    def test_print_success_message(self):
        """Test printing success message"""
        invoice_data = {
            "invoice_number": 123,
            "total": 1500.50
        }
        
        with patch('builtins.print') as mock_print:
            self.cli.print_success_message("output/test.pdf", invoice_data)
        
        # Check that all expected messages were printed
        expected_calls = [
            call("\n✅ Invoice generated successfully!"),
            call("📄 File: output/test.pdf"),
            call("📊 Invoice #123 - Total: $1500.50")
        ]
        
        mock_print.assert_has_calls(expected_calls, any_order=False)
    
    def test_print_error_message(self):
        """Test printing error message and exiting"""
        with patch('builtins.print') as mock_print, \
             patch('sys.exit') as mock_exit:
            
            self.cli.print_error_message("Test error message")
        
        mock_print.assert_called_with("Error generating invoice: Test error message")
        mock_exit.assert_called_with(1)
    
    def test_print_error_message_with_exception(self):
        """Test printing error message with exception object"""
        error = ValueError("Invalid input")
        
        with patch('builtins.print') as mock_print, \
             patch('sys.exit') as mock_exit:
            
            self.cli.print_error_message(error)
        
        mock_print.assert_called_with("Error generating invoice: Invalid input")
        mock_exit.assert_called_with(1)
