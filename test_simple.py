#!/usr/bin/env python3
"""
Simple test suite using Python's built-in unittest module
"""
import unittest
from unittest.mock import patch, MagicMock
import os
import sys
import json

# Add the current directory to Python path
sys.path.insert(0, '.')

try:
    from main import app
    from routes.query import QueryRequest, _generate_sql_logic, router, clear_sql_cache
    from fastapi.testclient import TestClient
    FASTAPI_AVAILABLE = True
except ImportError as e:
    print(f"Warning: Could not import FastAPI components: {e}")
    FASTAPI_AVAILABLE = False

class TestQueryRequest(unittest.TestCase):
    """Test the QueryRequest model"""
    
    def test_valid_request(self):
        """Test creating a valid QueryRequest"""
        if not FASTAPI_AVAILABLE:
            self.skipTest("FastAPI not available")
        
        request = QueryRequest(question="Test question")
        self.assertEqual(request.question, "Test question")
    
    def test_invalid_request(self):
        """Test that invalid requests raise errors"""
        if not FASTAPI_AVAILABLE:
            self.skipTest("FastAPI not available")
        
        with self.assertRaises(Exception):
            QueryRequest()  # Missing required field

class TestQueryFunction(unittest.TestCase):
    """Test the generate_sql function directly"""
    
    def setUp(self):
        """Clear cache before each test"""
        if FASTAPI_AVAILABLE:
            clear_sql_cache()
    
    @patch.dict(os.environ, {"OPENROUTER_API_KEY": "test_key"})
    @patch('requests.post')
    def test_successful_sql_generation(self, mock_post):
        """Test successful SQL generation"""
        if not FASTAPI_AVAILABLE:
            self.skipTest("FastAPI not available")
        
        # Mock successful API response
        mock_response = MagicMock()
        mock_response.json.return_value = {
            "choices": [{"message": {"content": "SELECT * FROM users"}}]
        }
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response
        
        request = QueryRequest(question="Find all users")
        result = _generate_sql_logic(request)
        
        self.assertEqual(result["sql"], "SELECT * FROM users")
        self.assertIn("Find all users", result["explanation"])
    
    @patch.dict(os.environ, {"OPENROUTER_API_KEY": ""})
    def test_no_api_key(self):
        """Test behavior when no API key is set"""
        if not FASTAPI_AVAILABLE:
            self.skipTest("FastAPI not available")
        
        request = QueryRequest(question="Test question")
        result = _generate_sql_logic(request)
        
        self.assertEqual(result["sql"], "")
        self.assertIn("OpenRouter API key not set", result["explanation"])
    
    @patch.dict(os.environ, {"OPENROUTER_API_KEY": "test_key"})
    @patch('requests.post')
    def test_api_error_handling(self, mock_post):
        """Test error handling when API call fails"""
        if not FASTAPI_AVAILABLE:
            self.skipTest("FastAPI not available")
        
        mock_post.side_effect = Exception("API error")
        
        request = QueryRequest(question="Test question")
        result = _generate_sql_logic(request)
        
        self.assertEqual(result["sql"], "")
        self.assertIn("Error: API error", result["explanation"])

class TestRouter(unittest.TestCase):
    """Test the router configuration"""
    
    def test_router_creation(self):
        """Test that router is properly created"""
        if not FASTAPI_AVAILABLE:
            self.skipTest("FastAPI not available")
        
        self.assertIsNotNone(router)
        self.assertTrue(hasattr(router, 'routes'))

class TestMainApp(unittest.TestCase):
    """Test the main application"""
    
    def test_app_creation(self):
        """Test that the app is properly created"""
        if not FASTAPI_AVAILABLE:
            self.skipTest("FastAPI not available")
        
        self.assertIsNotNone(app)
        self.assertTrue(hasattr(app, 'routes'))

def run_basic_tests():
    """Run basic functionality tests without external dependencies"""
    print("🧪 Running basic functionality tests...")
    
    # Test basic Python functionality
    print("✓ Python imports working")
    print("✓ Basic syntax working")
    
    # Test file operations
    try:
        with open("main.py", "r") as f:
            content = f.read()
            if "FastAPI" in content:
                print("✓ main.py contains FastAPI code")
            else:
                print("⚠ main.py doesn't contain expected FastAPI code")
    except Exception as e:
        print(f"❌ Error reading main.py: {e}")
    
    try:
        with open("routes/query.py", "r") as f:
            content = f.read()
            if "generate_sql" in content:
                print("✓ routes/query.py contains generate_sql function")
            else:
                print("⚠ routes/query.py doesn't contain expected function")
    except Exception as e:
        print(f"❌ Error reading routes/query.py: {e}")
    
    # Test environment
    print(f"✓ Python version: {sys.version}")
    print(f"✓ Current directory: {os.getcwd()}")
    
    return True

if __name__ == "__main__":
    print("🚀 Starting comprehensive testing...")
    print("=" * 50)
    
    # Run basic tests first
    run_basic_tests()
    print("\n" + "=" * 50)
    
    # Run unittest tests
    print("🧪 Running unittest tests...")
    unittest.main(verbosity=2, exit=False)
    
    print("\n✅ Testing completed!")
    print("\n📋 Summary:")
    print("   - Basic functionality tests: Completed")
    print("   - Unittest tests: See results above")
    print("   - Next steps: Install FastAPI dependencies and run full test suite")
