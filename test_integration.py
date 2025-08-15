import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch
import os
from main import app

client = TestClient(app)

@pytest.mark.integration
class TestIntegration:
    """Integration tests for the complete application"""
    
    def test_full_application_startup(self):
        """Test that the entire application can start up and respond"""
        response = client.get("/")
        assert response.status_code == 200
        assert "FastAPI is running" in response.json()["message"]
    
    @patch.dict(os.environ, {"OPENROUTER_API_KEY": "test_integration_key"})
    @patch('requests.post')
    def test_full_sql_generation_flow(self, mock_post):
        """Test the complete SQL generation flow from request to response"""
        # Mock the external API call
        mock_response = mock_post.return_value
        mock_response.json.return_value = {
            "choices": [{"message": {"content": "SELECT * FROM users WHERE active = true"}}]
        }
        mock_response.raise_for_status.return_value = None
        
        # Test the complete endpoint
        response = client.post(
            "/query/generate-sql",
            json={"question": "Show me all active users"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "SELECT * FROM users WHERE active = true" in data["sql"]
        assert "Show me all active users" in data["explanation"]
    
    def test_cors_integration(self):
        """Test CORS configuration and basic functionality"""
        # Test that the app responds to GET requests
        response = client.get("/")
        assert response.status_code == 200
        
        # Test that CORS middleware is configured
        assert any(middleware.cls.__name__ == 'CORSMiddleware' for middleware in app.user_middleware)
        
        # Test that the query endpoint exists and can handle requests
        response = client.post(
            "/query/generate-sql",
            json={"question": "test"}
        )
        # Should get a response (even if it's an error about missing API key)
        assert response.status_code in [200, 422]
    
    def test_error_handling_integration(self):
        """Test error handling across the application"""
        # Test invalid endpoint
        response = client.get("/nonexistent")
        assert response.status_code == 404
        
        # Test invalid JSON
        response = client.post(
            "/query/generate-sql",
            data="invalid json",
            headers={"Content-Type": "application/json"}
        )
        assert response.status_code == 422

if __name__ == "__main__":
    pytest.main([__file__, "-v", "-m", "integration"])
