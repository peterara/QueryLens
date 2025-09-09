import pytest
from unittest.mock import patch, MagicMock
import os
from routes.query import router, QueryRequest, _generate_sql_logic, clear_sql_cache

class TestQueryRouterModule:
    """Test cases for the query router module"""
    
    def setup_method(self):
        """Clear cache before each test"""
        clear_sql_cache()
    
    def test_router_creation(self):
        """Test that router is properly created"""
        assert router is not None
        assert hasattr(router, 'routes')
    
    def test_query_request_model(self):
        """Test QueryRequest model validation"""
        # Valid request
        request = QueryRequest(question="Test question")
        assert request.question == "Test question"
        
        # Invalid request should raise validation error
        with pytest.raises(Exception):
            QueryRequest()
    
    @patch.dict(os.environ, {"OPENROUTER_API_KEY": "test_key"})
    @patch('requests.post')
    def test_generate_sql_function_success(self, mock_post):
        """Test the generate_sql function directly"""
        # Mock successful API response
        mock_response = MagicMock()
        mock_response.json.return_value = {
            "choices": [{"message": {"content": "SELECT * FROM test"}}]
        }
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response
        
        request = QueryRequest(question="Test question")
        result = _generate_sql_logic(request)
        
        assert result["sql"] == "SELECT * FROM test"
        assert "Generated SQL for: 'Test question'" in result["explanation"]
    
    @patch.dict(os.environ, {"OPENROUTER_API_KEY": ""})
    def test_generate_sql_function_no_api_key(self):
        """Test generate_sql function without API key"""
        request = QueryRequest(question="Test question")
        result = _generate_sql_logic(request)
        
        assert result["sql"] == ""
        assert "OpenRouter API key not set" in result["explanation"]
    
    @patch.dict(os.environ, {"OPENROUTER_API_KEY": "test_key"})
    @patch('requests.post')
    def test_generate_sql_function_timeout(self, mock_post):
        """Test generate_sql function with timeout"""
        mock_post.side_effect = Exception("timeout")
        
        request = QueryRequest(question="Test question")
        result = _generate_sql_logic(request)
        
        assert result["sql"] == ""
        assert "Error: timeout" in result["explanation"]
    
    @patch.dict(os.environ, {"OPENROUTER_API_KEY": "test_key"})
    @patch('requests.post')
    def test_generate_sql_function_empty_choices(self, mock_post):
        """Test generate_sql function with empty choices"""
        mock_response = MagicMock()
        mock_response.json.return_value = {"choices": []}
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response
        
        request = QueryRequest(question="Test question")
        result = _generate_sql_logic(request)
        
        assert result["sql"] == ""
        assert "Generated SQL for: 'Test question'" in result["explanation"]

class TestQueryRouterEndpoints:
    """Test cases for the router endpoints"""
    
    def test_generate_sql_endpoint_exists(self):
        """Test that the generate-sql endpoint is registered"""
        routes = [route.path for route in router.routes]
        assert "/generate-sql" in routes
    
    def test_generate_sql_endpoint_method(self):
        """Test that the generate-sql endpoint accepts POST method"""
        for route in router.routes:
            if route.path == "/generate-sql":
                assert "POST" in route.methods
                break
        else:
            pytest.fail("generate-sql endpoint not found")

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
