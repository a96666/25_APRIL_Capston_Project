import pytest
from fastapi.testclient import TestClient
from unittest.mock import Mock, patch
import json

from src.api.main import app
from src.models.chat import ChatRequest, ChatResponse, IntentType

client = TestClient(app)


class TestChatAPI:
    """Test cases for the chat API endpoints"""
    
    def test_root_endpoint(self):
        """Test root endpoint"""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "version" in data
        assert "Azure AI Foundry Chatbot API" in data["message"]
    
    def test_health_check(self):
        """Test health check endpoint"""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert "status" in data
        assert "services" in data
        assert "timestamp" in data
    
    @patch('src.api.main.chat_service')
    def test_chat_endpoint_success(self, mock_chat_service):
        """Test successful chat endpoint"""
        # Mock chat service response
        mock_response = ChatResponse(
            response="Hello! How can I help you today?",
            session_id="test-session-123",
            message_id="msg-123",
            intent=IntentType.GREETING,
            confidence=0.9,
            suggestions=["Order status", "Product info"]
        )
        
        mock_chat_service.process_message.return_value = mock_response
        
        # Test request
        request_data = {
            "message": "Hello, I need help",
            "session_id": None,
            "user_id": "user123"
        }
        
        response = client.post("/chat", json=request_data)
        assert response.status_code == 200
        
        data = response.json()
        assert data["response"] == "Hello! How can I help you today?"
        assert data["session_id"] == "test-session-123"
        assert data["intent"] == "greeting"
        assert data["confidence"] == 0.9
        assert len(data["suggestions"]) > 0
    
    def test_chat_endpoint_invalid_request(self):
        """Test chat endpoint with invalid request"""
        # Empty message
        request_data = {
            "message": "",
            "session_id": None
        }
        
        response = client.post("/chat", json=request_data)
        assert response.status_code == 422  # Validation error
    
    def test_chat_endpoint_missing_message(self):
        """Test chat endpoint without message"""
        request_data = {
            "session_id": None
        }
        
        response = client.post("/chat", json=request_data)
        assert response.status_code == 422  # Validation error
    
    @patch('src.api.main.chat_service')
    def test_chat_endpoint_service_error(self, mock_chat_service):
        """Test chat endpoint when service raises exception"""
        mock_chat_service.process_message.side_effect = Exception("Service error")
        
        request_data = {
            "message": "Hello, I need help"
        }
        
        response = client.post("/chat", json=request_data)
        assert response.status_code == 500
    
    @patch('src.api.main.crm_integration')
    def test_get_customer_success(self, mock_crm_integration):
        """Test get customer endpoint success"""
        # Mock customer data
        mock_customer = {
            "customer_id": "CUST001",
            "name": "John Smith",
            "email": "john@example.com",
            "account_status": "active"
        }
        
        mock_crm_integration.get_customer.return_value = mock_customer
        
        response = client.get("/customer/CUST001")
        assert response.status_code == 200
        
        data = response.json()
        assert data["customer_id"] == "CUST001"
        assert data["name"] == "John Smith"
    
    @patch('src.api.main.crm_integration')
    def test_get_customer_not_found(self, mock_crm_integration):
        """Test get customer endpoint when customer not found"""
        mock_crm_integration.get_customer.return_value = None
        
        response = client.get("/customer/NONEXISTENT")
        assert response.status_code == 404
    
    def test_get_customer_invalid_id(self):
        """Test get customer endpoint with invalid ID format"""
        response = client.get("/customer/")
        assert response.status_code == 404  # Not found due to missing ID
    
    @patch('src.api.main.chat_service')
    def test_get_session_success(self, mock_chat_service):
        """Test get session endpoint success"""
        # Mock session data
        mock_session = {
            "session_id": "session-123",
            "user_id": "user123",
            "message_count": 5,
            "is_active": True
        }
        
        mock_chat_service.get_session.return_value = mock_session
        
        response = client.get("/session/session-123")
        assert response.status_code == 200
        
        data = response.json()
        assert data["session_id"] == "session-123"
        assert data["user_id"] == "user123"
    
    @patch('src.api.main.chat_service')
    def test_get_session_not_found(self, mock_chat_service):
        """Test get session endpoint when session not found"""
        mock_chat_service.get_session.return_value = None
        
        response = client.get("/session/nonexistent")
        assert response.status_code == 404


class TestChatRequestValidation:
    """Test chat request validation"""
    
    def test_valid_chat_request(self):
        """Test valid chat request structure"""
        request_data = {
            "message": "Hello, I need help with my order",
            "session_id": "session-123",
            "user_id": "user-456",
            "context": {"previous_intent": "greeting"}
        }
        
        # This should not raise validation errors
        request = ChatRequest(**request_data)
        assert request.message == "Hello, I need help with my order"
        assert request.session_id == "session-123"
        assert request.user_id == "user-456"
        assert request.context["previous_intent"] == "greeting"
    
    def test_minimal_chat_request(self):
        """Test minimal valid chat request"""
        request_data = {
            "message": "Help me"
        }
        
        request = ChatRequest(**request_data)
        assert request.message == "Help me"
        assert request.session_id is None
        assert request.user_id is None
        assert request.context is None
    
    def test_message_length_validation(self):
        """Test message length validation"""
        # Test empty message
        with pytest.raises(ValueError):
            ChatRequest(message="")
        
        # Test very long message (over 1000 characters)
        long_message = "a" * 1001
        with pytest.raises(ValueError):
            ChatRequest(message=long_message)


class TestAPIIntegration:
    """Integration tests for API endpoints"""
    
    def test_chat_flow_simulation(self):
        """Simulate a complete chat conversation flow"""
        # This would be a more comprehensive test
        # For now, just test that endpoints exist and respond appropriately
        
        # Test health check
        health_response = client.get("/health")
        assert health_response.status_code == 200
        
        # Test root endpoint
        root_response = client.get("/")
        assert root_response.status_code == 200
        
        # Note: Full chat flow testing would require mocking all dependencies
        # This is a placeholder for that integration test


if __name__ == "__main__":
    pytest.main([__file__])
