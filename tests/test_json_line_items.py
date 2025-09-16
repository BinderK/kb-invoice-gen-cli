"""
Unit tests for JSON line items functionality
"""

import json
import os
import tempfile
import pytest
from unittest.mock import patch
from src.main import load_line_items_from_json


class TestJSONLineItems:
    """Test cases for JSON line items functionality"""
    
    def setup_method(self):
        """Set up test fixtures before each test method"""
        self.temp_dir = tempfile.mkdtemp()
    
    def teardown_method(self):
        """Clean up after each test method"""
        import shutil
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)
    
    def test_load_valid_json_line_items(self):
        """Test loading valid JSON line items"""
        json_data = [
            {"description": "Frontend Development", "hours": 20, "rate": 80},
            {"description": "Backend Development", "hours": 30, "rate": 90},
            {"description": "Testing", "hours": 10, "rate": 60}
        ]
        
        json_file = os.path.join(self.temp_dir, "items.json")
        with open(json_file, 'w') as f:
            json.dump(json_data, f)
        
        result = load_line_items_from_json(json_file)
        
        assert len(result) == 3
        assert result[0]["description"] == "Frontend Development"
        assert result[0]["hours"] == 20.0
        assert result[0]["rate"] == 80.0
        assert result[1]["description"] == "Backend Development"
        assert result[1]["hours"] == 30.0
        assert result[1]["rate"] == 90.0
        assert result[2]["description"] == "Testing"
        assert result[2]["hours"] == 10.0
        assert result[2]["rate"] == 60.0
    
    def test_load_json_with_string_numbers(self):
        """Test loading JSON with string numbers (should convert to float)"""
        json_data = [
            {"description": "Work", "hours": "25", "rate": "75.5"}
        ]
        
        json_file = os.path.join(self.temp_dir, "items.json")
        with open(json_file, 'w') as f:
            json.dump(json_data, f)
        
        result = load_line_items_from_json(json_file)
        
        assert len(result) == 1
        assert result[0]["description"] == "Work"
        assert result[0]["hours"] == 25.0
        assert result[0]["rate"] == 75.5
    
    def test_file_not_found(self):
        """Test error when file doesn't exist"""
        with pytest.raises(FileNotFoundError, match="Line items file not found"):
            load_line_items_from_json("nonexistent.json")
    
    def test_invalid_json(self):
        """Test error with invalid JSON"""
        json_file = os.path.join(self.temp_dir, "invalid.json")
        with open(json_file, 'w') as f:
            f.write("{ invalid json }")
        
        with pytest.raises(ValueError, match="Invalid JSON"):
            load_line_items_from_json(json_file)
    
    def test_not_array(self):
        """Test error when JSON is not an array"""
        json_data = {"description": "Work", "hours": 10, "rate": 50}
        
        json_file = os.path.join(self.temp_dir, "items.json")
        with open(json_file, 'w') as f:
            json.dump(json_data, f)
        
        with pytest.raises(ValueError, match="must contain a JSON array"):
            load_line_items_from_json(json_file)
    
    def test_missing_description(self):
        """Test error when description is missing"""
        json_data = [{"hours": 10, "rate": 50}]
        
        json_file = os.path.join(self.temp_dir, "items.json")
        with open(json_file, 'w') as f:
            json.dump(json_data, f)
        
        with pytest.raises(ValueError, match="missing required field: description"):
            load_line_items_from_json(json_file)
    
    def test_missing_hours(self):
        """Test error when hours is missing"""
        json_data = [{"description": "Work", "rate": 50}]
        
        json_file = os.path.join(self.temp_dir, "items.json")
        with open(json_file, 'w') as f:
            json.dump(json_data, f)
        
        with pytest.raises(ValueError, match="missing required field: hours"):
            load_line_items_from_json(json_file)
    
    def test_missing_rate(self):
        """Test error when rate is missing"""
        json_data = [{"description": "Work", "hours": 10}]
        
        json_file = os.path.join(self.temp_dir, "items.json")
        with open(json_file, 'w') as f:
            json.dump(json_data, f)
        
        with pytest.raises(ValueError, match="missing required field: rate"):
            load_line_items_from_json(json_file)
    
    def test_invalid_hours_type(self):
        """Test error when hours is not a number"""
        json_data = [{"description": "Work", "hours": "invalid", "rate": 50}]
        
        json_file = os.path.join(self.temp_dir, "items.json")
        with open(json_file, 'w') as f:
            json.dump(json_data, f)
        
        with pytest.raises(ValueError, match="hours and rate must be numbers"):
            load_line_items_from_json(json_file)
    
    def test_invalid_rate_type(self):
        """Test error when rate is not a number"""
        json_data = [{"description": "Work", "hours": 10, "rate": "invalid"}]
        
        json_file = os.path.join(self.temp_dir, "items.json")
        with open(json_file, 'w') as f:
            json.dump(json_data, f)
        
        with pytest.raises(ValueError, match="hours and rate must be numbers"):
            load_line_items_from_json(json_file)
    
    def test_negative_hours(self):
        """Test error when hours is negative"""
        json_data = [{"description": "Work", "hours": -10, "rate": 50}]
        
        json_file = os.path.join(self.temp_dir, "items.json")
        with open(json_file, 'w') as f:
            json.dump(json_data, f)
        
        with pytest.raises(ValueError, match="hours and rate must be positive"):
            load_line_items_from_json(json_file)
    
    def test_negative_rate(self):
        """Test error when rate is negative"""
        json_data = [{"description": "Work", "hours": 10, "rate": -50}]
        
        json_file = os.path.join(self.temp_dir, "items.json")
        with open(json_file, 'w') as f:
            json.dump(json_data, f)
        
        with pytest.raises(ValueError, match="hours and rate must be positive"):
            load_line_items_from_json(json_file)
    
    def test_empty_array(self):
        """Test error when array is empty"""
        json_data = []
        
        json_file = os.path.join(self.temp_dir, "items.json")
        with open(json_file, 'w') as f:
            json.dump(json_data, f)
        
        with pytest.raises(ValueError, match="must contain at least one item"):
            load_line_items_from_json(json_file)
    
    def test_item_not_object(self):
        """Test error when item is not an object"""
        json_data = ["not an object"]
        
        json_file = os.path.join(self.temp_dir, "items.json")
        with open(json_file, 'w') as f:
            json.dump(json_data, f)
        
        with pytest.raises(ValueError, match="must be a JSON object"):
            load_line_items_from_json(json_file)
