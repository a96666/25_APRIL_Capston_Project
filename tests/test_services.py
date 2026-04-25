import pytest
from unittest.mock import Mock, patch, AsyncMock
from datetime import datetime

from src.services.nlp_service import NLPService
from src.services.chat_service import ChatService
from src.services.response_service import ResponseService
from src.models.chat import IntentType, SentimentType, NLPAnalysis, ChatSession, ChatMessage


class TestNLPService:
    """Test cases for NLP service"""
    
    @pytest.fixture
    def nlp_service(self):
        """Create NLP service instance for testing"""
        # Mock Azure AI services to avoid actual API calls
        with patch('src.services.nlp_service.TextAnalyticsClient'), \
             patch('src.services.nlp_service.ConversationAnalysisClient'):
            return NLPService()
    
    @pytest.mark.asyncio
    async def test_analyze_message_greeting(self, nlp_service):
        """Test NLP analysis of greeting message"""
        message = "Hello, how are you today?"
        analysis = await nlp_service.analyze_message(message)
        
        assert analysis.intent == IntentType.GREETING
        assert analysis.confidence > 0.5
        assert analysis.language == "en"
        assert isinstance(analysis.sentiment, SentimentType)
        assert isinstance(analysis.entities, dict)
        assert isinstance(analysis.key_phrases, list)
    
    @pytest.mark.asyncio
    async def test_analyze_message_order_inquiry(self, nlp_service):
        """Test NLP analysis of order inquiry"""
        message = "Where is my order ORD123456?"
        analysis = await nlp_service.analyze_message(message)
        
        assert analysis.intent == IntentType.ORDER_STATUS
        assert analysis.confidence > 0.5
        # Should extract order number entity
        assert "order_number" in analysis.entities
    
    @pytest.mark.asyncio
    async def test_analyze_message_technical_support(self, nlp_service):
        """Test NLP analysis of technical support request"""
        message = "My account is locked and I can't log in"
        analysis = await nlp_service.analyze_message(message)
        
        assert analysis.intent == IntentType.TECHNICAL_SUPPORT
        assert analysis.confidence > 0.5
    
    @pytest.mark.asyncio
    async def test_sentiment_detection(self, nlp_service):
        """Test sentiment detection"""
        positive_message = "I love your service, it's amazing!"
        negative_message = "This is terrible, I'm very frustrated"
        
        positive_analysis = await nlp_service.analyze_message(positive_message)
        negative_analysis = await nlp_service.analyze_message(negative_message)
        
        assert positive_analysis.sentiment in [SentimentType.POSITIVE, SentimentType.NEUTRAL]
        assert negative_analysis.sentiment in [SentimentType.NEGATIVE, SentimentType.NEUTRAL]
    
    @pytest.mark.asyncio
    async def test_entity_extraction(self, nlp_service):
        """Test entity extraction"""
        message = "My email is john@example.com and my order number is ORD123456"
        analysis = await nlp_service.analyze_message(message)
        
        assert "email" in analysis.entities or "order_number" in analysis.entities


class TestResponseService:
    """Test cases for response service"""
    
    @pytest.fixture
    def response_service(self):
        """Create response service instance"""
        return ResponseService()
    
    def test_generate_product_response_pricing(self, response_service):
        """Test product response for pricing inquiry"""
        entities = {}
        message = "How much does your service cost?"
        response = response_service.generate_product_response(entities, message)
        
        assert "pricing" in response.lower() or "cost" in response.lower()
        assert "$" in response  # Should mention pricing
    
    def test_generate_product_response_features(self, response_service):
        """Test product response for features inquiry"""
        entities = {}
        message = "What features do you offer?"
        response = response_service.generate_product_response(entities, message)
        
        assert "feature" in response.lower()
        assert len(response) > 50  # Should be a substantial response
    
    def test_generate_billing_response_payment(self, response_service):
        """Test billing response for payment methods"""
        entities = {}
        message = "What payment methods do you accept?"
        response = response_service.generate_billing_response(entities, message)
        
        assert "payment" in response.lower()
        assert "credit card" in response.lower() or "paypal" in response.lower()
    
    def test_generate_troubleshooting_response(self, response_service):
        """Test troubleshooting response generation"""
        message = "I can't log into my account"
        response = response_service.generate_troubleshooting_response(message)
        
        assert "step" in response.lower() or "try" in response.lower()
        assert len(response.split('\n')) > 2  # Should have multiple steps
    
    def test_generate_suggestions(self, response_service):
        """Test suggestion generation"""
        suggestions = response_service.generate_suggestions("greeting", {})
        
        assert isinstance(suggestions, list)
        assert len(suggestions) > 0
        assert all(isinstance(s, str) for s in suggestions)
    
    def test_should_escalate_to_human(self, response_service):
        """Test escalation logic"""
        # Test escalation keywords
        assert response_service.should_escalate_to_human("support_request", "I want to speak to a human", {})
        assert response_service.should_escalate_to_human("support_request", "I need to talk to a manager", {})
        
        # Test negative sentiment
        assert response_service.should_escalate_to_human("support_request", "I'm very frustrated and angry", {})
        
        # Test complex technical issues
        assert response_service.should_escalate_to_human("technical_support", "My account was hacked", {})
        
        # Test non-escalation cases
        assert not response_service.should_escalate_to_human("greeting", "Hello there!", {})
        assert not response_service.should_escalate_to_human("product_inquiry", "What do you offer?", {})


class TestChatService:
    """Test cases for chat service"""
    
    @pytest.fixture
    def mock_nlp_service(self):
        """Create mock NLP service"""
        mock_service = Mock(spec=NLPService)
        mock_service.analyze_message = AsyncMock(return_value=NLPAnalysis(
            intent=IntentType.GREETING,
            confidence=0.9,
            sentiment=SentimentType.NEUTRAL,
            entities={},
            key_phrases=["hello"],
            language="en"
        ))
        return mock_service
    
    @pytest.fixture
    def chat_service(self, mock_nlp_service):
        """Create chat service with mocked dependencies"""
        with patch('src.services.chat_service.ResponseService'), \
             patch('src.services.chat_service.SessionManager'), \
             patch('src.services.chat_service.CRMIntegration'), \
             patch('src.services.chat_service.TicketingIntegration'):
            return ChatService(mock_nlp_service)
    
    @pytest.mark.asyncio
    async def test_process_message_greeting(self, chat_service, mock_nlp_service):
        """Test processing greeting message"""
        # Mock session manager
        chat_service.session_manager.get_or_create_session = AsyncMock(
            return_value=ChatSession(
                session_id="test-session",
                user_id="test-user",
                message_count=0
            )
        )
        
        chat_service.session_manager.add_message = AsyncMock()
        chat_service.session_manager.update_session = AsyncMock()
        
        # Mock response service
        chat_service.response_service.generate_contextual_response = Mock(
            return_value="Hello! How can I help you today?"
        )
        
        response = await chat_service.process_message(
            message="Hello",
            session_id=None,
            user_id="test-user"
        )
        
        assert response.session_id == "test-session"
        assert response.intent == IntentType.GREETING
        assert response.confidence == 0.9
        assert len(response.response) > 0
    
    @pytest.mark.asyncio
    async def test_process_message_with_existing_session(self, chat_service, mock_nlp_service):
        """Test processing message with existing session"""
        existing_session = ChatSession(
            session_id="existing-session",
            user_id="test-user",
            message_count=5
        )
        
        chat_service.session_manager.get_or_create_session = AsyncMock(
            return_value=existing_session
        )
        
        chat_service.session_manager.add_message = AsyncMock()
        chat_service.session_manager.update_session = AsyncMock()
        
        chat_service.response_service.generate_contextual_response = Mock(
            return_value="I can help you with that!"
        )
        
        response = await chat_service.process_message(
            message="I need help",
            session_id="existing-session",
            user_id="test-user"
        )
        
        assert response.session_id == "existing-session"
        assert existing_session.message_count == 7  # Should be incremented by 2
    
    @pytest.mark.asyncio
    async def test_process_message_technical_support_escalation(self, chat_service):
        """Test technical support message that requires escalation"""
        # Mock NLP analysis for technical support
        mock_nlp_service = Mock(spec=NLPService)
        mock_nlp_service.analyze_message = AsyncMock(return_value=NLPAnalysis(
            intent=IntentType.TECHNICAL_SUPPORT,
            confidence=0.8,
            sentiment=SentimentType.NEGATIVE,
            entities={},
            key_phrases=["account", "locked"],
            language="en"
        ))
        
        chat_service.nlp_service = mock_nlp_service
        
        chat_service.session_manager.get_or_create_session = AsyncMock(
            return_value=ChatSession(
                session_id="test-session",
                user_id="test-user"
            )
        )
        
        chat_service.session_manager.add_message = AsyncMock()
        chat_service.session_manager.update_session = AsyncMock()
        
        # Mock ticket creation
        chat_service._create_support_ticket = AsyncMock(return_value="TKT123")
        
        response = await chat_service.process_message(
            message="My account is locked and I need urgent help",
            session_id=None,
            user_id="test-user"
        )
        
        assert response.requires_human_agent is True
        assert response.ticket_created == "TKT123"
        assert "support ticket" in response.response.lower()


class TestIntegrationFlows:
    """Integration test cases for complete flows"""
    
    @pytest.mark.asyncio
    async def test_complete_customer_support_flow(self):
        """Test complete customer support conversation flow"""
        # This would test the entire flow from greeting to resolution
        # For demonstration, we'll outline the test structure
        
        # 1. Customer starts with greeting
        # 2. Bot responds and asks for issue
        # 3. Customer describes technical problem
        # 4. Bot analyzes and provides troubleshooting
        # 5. Customer indicates problem persists
        # 6. Bot escalates and creates ticket
        # 7. Customer confirms ticket creation
        
        # This test would require mocking all dependencies
        # and simulating the complete conversation flow
        
        assert True  # Placeholder for integration test


if __name__ == "__main__":
    pytest.main([__file__])
