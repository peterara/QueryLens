import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock
import os
from main import app
from routes.query import clear_sql_cache

client = TestClient(app)

class TestMainApp:
    """Test cases for the main FastAPI application"""
    
    def test_root_endpoint(self):
        """Test the root endpoint returns correct message"""
        response = client.get("/")
        assert response.status_code == 200
        assert response.json() == {"message": "FastAPI is running"}
    
    def test_cors_headers(self):
        """Test that CORS headers are properly set"""
        # Test that the app responds to GET requests
        response = client.get("/")
        assert response.status_code == 200
        
        # Test CORS by checking if the app is configured with CORS middleware
        # The CORS middleware should be present in the app
        assert any(middleware.cls.__name__ == 'CORSMiddleware' for middleware in app.user_middleware)

class TestQueryRouter:
    """Test cases for the query router endpoints"""
    
    def setup_method(self):
        """Clear cache before each test"""
        clear_sql_cache()
    
    @patch.dict(os.environ, {"OPENROUTER_API_KEY": "test_key"})
    @patch('requests.post')
    def test_generate_sql_success(self, mock_post):
        """Test successful SQL generation"""
        # Mock successful API response
        mock_response = MagicMock()
        mock_response.json.return_value = {
            "choices": [{"message": {"content": "SELECT * FROM users WHERE name = 'John'"}}]
        }
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response
        
        response = client.post(
            "/query/generate-sql",
            json={"question": "Find users named John"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["sql"] == "SELECT * FROM users WHERE name = 'John'"
        assert "Generated SQL for: 'Find users named John'" in data["explanation"]
    
    @patch.dict(os.environ, {"OPENROUTER_API_KEY": ""})
    def test_generate_sql_no_api_key(self):
        """Test SQL generation without API key"""
        response = client.post(
            "/query/generate-sql",
            json={"question": "Find users named John"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["sql"] == ""
        assert "OpenRouter API key not set" in data["explanation"]
    
    @patch.dict(os.environ, {"OPENROUTER_API_KEY": "test_key"})
    @patch('requests.post')
    def test_generate_sql_api_error(self, mock_post):
        """Test SQL generation when API call fails"""
        # Mock API error
        mock_post.side_effect = Exception("API connection failed")
        
        response = client.post(
            "/query/generate-sql",
            json={"question": "Find users named John"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["sql"] == ""
        assert "Error: API connection failed" in data["explanation"]
    
    @patch.dict(os.environ, {"OPENROUTER_API_KEY": "test_key"})
    @patch('requests.post')
    def test_generate_sql_invalid_response(self, mock_post):
        """Test SQL generation with invalid API response"""
        # Mock invalid API response
        mock_response = MagicMock()
        mock_response.json.return_value = {"invalid": "response"}
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response
        
        response = client.post(
            "/query/generate-sql",
            json={"question": "Find users named John"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["sql"] == ""
        assert "Generated SQL for: 'Find users named John'" in data["explanation"]
    
    def test_generate_sql_invalid_request(self):
        """Test SQL generation with invalid request data"""
        response = client.post(
            "/query/generate-sql",
            json={"invalid": "data"}
        )
        
        assert response.status_code == 422  # Validation error
    
    def test_generate_sql_missing_question(self):
        """Test SQL generation with missing question field"""
        response = client.post(
            "/query/generate-sql",
            json={}
        )
        
        assert response.status_code == 422  # Validation error

class TestQueryRequestModel:
    """Test cases for the QueryRequest Pydantic model"""
    
    def test_valid_query_request(self):
        """Test valid QueryRequest creation"""
        from routes.query import QueryRequest
        
        request = QueryRequest(question="Find all users")
        assert request.question == "Find all users"
    
    def test_query_request_validation(self):
        """Test QueryRequest validation"""
        from routes.query import QueryRequest
        from pydantic import ValidationError
        
        with pytest.raises(ValidationError):
            QueryRequest()  # Missing required field

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
