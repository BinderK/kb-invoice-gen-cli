"""
Pytest configuration and shared fixtures
"""

import pytest
import tempfile
import os
import shutil


@pytest.fixture
def temp_dir():
    """Create a temporary directory for testing"""
    temp_dir = tempfile.mkdtemp()
    yield temp_dir
    shutil.rmtree(temp_dir)


@pytest.fixture
def sample_invoice_data():
    """Sample invoice data for testing"""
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


@pytest.fixture
def sample_config():
    """Sample configuration for testing"""
    return {
        "business_name": "Test Business",
        "business_address": "123 Test St",
        "business_email": "test@business.com",
        "business_phone": "555-0123",
        "next_invoice_number": 1,
        "currency": "USD",
        "payment_terms": "Net 30"
    }
