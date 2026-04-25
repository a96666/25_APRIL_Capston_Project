from typing import Dict, List, Optional, Any
import uuid
from datetime import datetime, timedelta

from src.models.chat import (
    ChatRequest, ChatResponse, ChatMessage, ChatSession, 
    IntentType, CustomerInfo, SupportTicket
)
from src.services.nlp_service import NLPService
from src.services.response_service import ResponseService
from src.integrations.crm_integration import CRMIntegration
from src.integrations.ticketing_integration import TicketingIntegration
from src.utils.logger import get_logger
from src.utils.session_manager import SessionManager
from config.settings import settings

logger = get_logger(__name__)


class ChatService:
    """Main chat service handling conversation logic"""
    
    def __init__(self, nlp_service: NLPService):
        """Initialize chat service with dependencies"""
        self.nlp_service = nlp_service
        self.response_service = ResponseService()
        self.session_manager = SessionManager()
        self.crm_integration = CRMIntegration()
        self.ticketing_integration = TicketingIntegration()
        
        logger.info("Chat service initialized")
    
    async def process_message(
        self, 
        message: str, 
        session_id: Optional[str] = None,
        user_id: Optional[str] = None,
        context: Optional[Dict[str, Any]] = None
    ) -> ChatResponse:
        """Process incoming chat message and generate response"""
        try:
            # Get or create session
            session = await self._get_or_create_session(session_id, user_id, context)
            
            # Analyze message using NLP
            analysis = await self.nlp_service.analyze_message(message)
            
            # Create user message record
            user_message = ChatMessage(
                message_id=str(uuid.uuid4()),
                session_id=session.session_id,
                user_id=user_id,
                message_text=message,
                is_bot=False,
                timestamp=datetime.utcnow(),
                intent=analysis.intent,
                sentiment=analysis.sentiment,
                confidence_score=analysis.confidence,
                entities=analysis.entities,
                metadata={"key_phrases": analysis.key_phrases}
            )
            
            # Store user message
            await self.session_manager.add_message(user_message)
            
            # Generate response based on intent and context
            bot_response = await self._generate_response(
                analysis, session, user_message, context
            )
            
            # Create bot message record
            bot_message = ChatMessage(
                message_id=bot_response.message_id,
                session_id=session.session_id,
                user_id=None,
                message_text=bot_response.response,
                is_bot=True,
                timestamp=datetime.utcnow(),
                intent=analysis.intent,
                sentiment=None,
                confidence_score=bot_response.confidence,
                metadata={
                    "requires_human_agent": bot_response.requires_human_agent,
                    "ticket_created": bot_response.ticket_created
                }
            )
            
            # Store bot message
            await self.session_manager.add_message(bot_message)
            
            # Update session
            session.last_activity = datetime.utcnow()
            session.message_count += 2  # User + Bot messages
            await self.session_manager.update_session(session)
            
            return bot_response
            
        except Exception as e:
            logger.error(f"Failed to process message: {e}")
            raise
    
    async def _get_or_create_session(
        self, 
        session_id: Optional[str],
        user_id: Optional[str],
        context: Optional[Dict[str, Any]]
    ) -> ChatSession:
        """Get existing session or create new one"""
        if session_id:
            session = await self.session_manager.get_session(session_id)
            if session:
                # Update user_id if provided and not set
                if user_id and not session.user_id:
                    session.user_id = user_id
                    await self.session_manager.update_session(session)
                return session
        
        # Create new session
        new_session = ChatSession(
            session_id=str(uuid.uuid4()),
            user_id=user_id,
            context=context or {}
        )
        
        await self.session_manager.create_session(new_session)
        return new_session
    
    async def _generate_response(
        self,
        analysis,
        session: ChatSession,
        user_message: ChatMessage,
        context: Optional[Dict[str, Any]]
    ) -> ChatResponse:
        """Generate appropriate response based on analysis"""
        try:
            # Handle different intents
            if analysis.intent == IntentType.GREETING:
                return await self._handle_greeting(session, analysis)
            
            elif analysis.intent == IntentType.PRODUCT_INQUIRY:
                return await self._handle_product_inquiry(session, analysis, user_message)
            
            elif analysis.intent == IntentType.ORDER_STATUS:
                return await self._handle_order_status(session, analysis, user_message)
            
            elif analysis.intent == IntentType.BILLING_INQUIRY:
                return await self._handle_billing_inquiry(session, analysis, user_message)
            
            elif analysis.intent == IntentType.TECHNICAL_SUPPORT:
                return await self._handle_technical_support(session, analysis, user_message)
            
            elif analysis.intent == IntentType.SUPPORT_REQUEST:
                return await self._handle_support_request(session, analysis, user_message)
            
            elif analysis.intent == IntentType.FEEDBACK:
                return await self._handle_feedback(session, analysis, user_message)
            
            else:  # UNKNOWN intent
                return await self._handle_unknown_intent(session, analysis, user_message)
                
        except Exception as e:
            logger.error(f"Failed to generate response: {e}")
            # Return fallback response
            return ChatResponse(
                response="I apologize, but I'm having trouble understanding your request. Could you please rephrase your question or contact our support team for assistance?",
                session_id=session.session_id,
                message_id=str(uuid.uuid4()),
                intent=IntentType.UNKNOWN,
                confidence=0.0,
                suggestions=["Contact support", "Try rephrasing", "View help topics"]
            )
    
    async def _handle_greeting(self, session: ChatSession, analysis) -> ChatResponse:
        """Handle greeting messages"""
        greeting_responses = [
            "Hello! I'm here to help you with any questions or concerns. How can I assist you today?",
            "Hi there! Welcome to our customer support. What can I help you with?",
            "Good day! I'm your virtual assistant. How may I help you today?"
        ]
        
        import random
        response_text = random.choice(greeting_responses)
        
        return ChatResponse(
            response=response_text,
            session_id=session.session_id,
            message_id=str(uuid.uuid4()),
            intent=IntentType.GREETING,
            confidence=analysis.confidence,
            suggestions=[
                "Check order status",
                "Product information",
                "Billing inquiry",
                "Technical support"
            ]
        )
    
    async def _handle_product_inquiry(self, session: ChatSession, analysis, user_message: ChatMessage) -> ChatResponse:
        """Handle product inquiry messages"""
        # Extract product information from entities
        product_info = user_message.entities.get("product", [])
        
        response_text = self.response_service.generate_product_response(
            product_info, user_message.message_text
        )
        
        return ChatResponse(
            response=response_text,
            session_id=session.session_id,
            message_id=str(uuid.uuid4()),
            intent=IntentType.PRODUCT_INQUIRY,
            confidence=analysis.confidence,
            suggestions=[
                "View pricing",
                "Check availability",
                "Compare products",
                "Contact sales"
            ]
        )
    
    async def _handle_order_status(self, session: ChatSession, analysis, user_message: ChatMessage) -> ChatResponse:
        """Handle order status inquiries"""
        order_numbers = user_message.entities.get("order_number", [])
        
        if not order_numbers:
            return ChatResponse(
                response="I'd be happy to help you check your order status. Could you please provide your order number?",
                session_id=session.session_id,
                message_id=str(uuid.uuid4()),
                intent=IntentType.ORDER_STATUS,
                confidence=analysis.confidence,
                suggestions=["Provide order number", "Find order number", "Contact support"]
            )
        
        # Mock order status check
        order_number = order_numbers[0]
        response_text = f"I found your order #{order_number}. It's currently in transit and expected to arrive within 2-3 business days. You can track it using the same order number on our website."
        
        return ChatResponse(
            response=response_text,
            session_id=session.session_id,
            message_id=str(uuid.uuid4()),
            intent=IntentType.ORDER_STATUS,
            confidence=analysis.confidence,
            suggestions=[
                "Track package",
                "Modify order",
                "Contact delivery support"
            ]
        )
    
    async def _handle_billing_inquiry(self, session: ChatSession, analysis, user_message: ChatMessage) -> ChatResponse:
        """Handle billing inquiries"""
        response_text = self.response_service.generate_billing_response(
            user_message.entities, user_message.message_text
        )
        
        return ChatResponse(
            response=response_text,
            session_id=session.session_id,
            message_id=str(uuid.uuid4()),
            intent=IntentType.BILLING_INQUIRY,
            confidence=analysis.confidence,
            suggestions=[
                "View invoice",
                "Payment methods",
                "Billing history",
                "Contact billing support"
            ]
        )
    
    async def _handle_technical_support(self, session: ChatSession, analysis, user_message: ChatMessage) -> ChatResponse:
        """Handle technical support requests"""
        # Check if this requires human intervention
        requires_human = await self._assess_technical_complexity(user_message)
        
        if requires_human:
            # Create support ticket
            ticket_id = await self._create_support_ticket(session, user_message, "Technical Support")
            
            response_text = "I understand you're experiencing technical issues. I've created a support ticket for you and our technical team will get back to you shortly. Your ticket ID is " + ticket_id + "."
            
            return ChatResponse(
                response=response_text,
                session_id=session.session_id,
                message_id=str(uuid.uuid4()),
                intent=IntentType.TECHNICAL_SUPPORT,
                confidence=analysis.confidence,
                requires_human_agent=True,
                ticket_created=ticket_id,
                suggestions=[
                    "Provide more details",
                    "Try basic troubleshooting",
                    "Schedule callback"
                ]
            )
        
        # Provide basic troubleshooting
        response_text = self.response_service.generate_troubleshooting_response(
            user_message.message_text
        )
        
        return ChatResponse(
            response=response_text,
            session_id=session.session_id,
            message_id=str(uuid.uuid4()),
            intent=IntentType.TECHNICAL_SUPPORT,
            confidence=analysis.confidence,
            suggestions=[
                "Try these steps",
                "Still need help",
                "Contact technical team"
            ]
        )
    
    async def _handle_support_request(self, session: ChatSession, analysis, user_message: ChatMessage) -> ChatResponse:
        """Handle general support requests"""
        # Create support ticket
        ticket_id = await self._create_support_ticket(session, user_message, "General Support")
        
        response_text = f"I've created a support ticket for your request. Our support team will review it and respond within 24 hours. Your ticket ID is {ticket_id}."
        
        return ChatResponse(
            response=response_text,
            session_id=session.session_id,
            message_id=str(uuid.uuid4()),
            intent=IntentType.SUPPORT_REQUEST,
            confidence=analysis.confidence,
            requires_human_agent=True,
            ticket_created=ticket_id,
            suggestions=[
                "Provide more details",
                "Check ticket status",
                "Urgent assistance"
            ]
        )
    
    async def _handle_feedback(self, session: ChatSession, analysis, user_message: ChatMessage) -> ChatResponse:
        """Handle feedback messages"""
        response_text = "Thank you for your feedback! We appreciate you taking the time to share your thoughts with us. Your feedback helps us improve our services."
        
        # If negative sentiment, offer additional support
        if analysis.sentiment and analysis.sentiment.value == "negative":
            response_text += " I'm sorry to hear you had a negative experience. Is there anything specific I can help you with to resolve your concerns?"
        
        return ChatResponse(
            response=response_text,
            session_id=session.session_id,
            message_id=str(uuid.uuid4()),
            intent=IntentType.FEEDBACK,
            confidence=analysis.confidence,
            suggestions=[
                "Leave detailed review",
                "Contact manager",
                "Suggest improvements"
            ]
        )
    
    async def _handle_unknown_intent(self, session: ChatSession, analysis, user_message: ChatMessage) -> ChatResponse:
        """Handle messages with unknown intent"""
        response_text = "I'm not sure I understand your request. I can help you with order status, product information, billing inquiries, and technical support. Could you please tell me more about what you need assistance with?"
        
        return ChatResponse(
            response=response_text,
            session_id=session.session_id,
            message_id=str(uuid.uuid4()),
            intent=IntentType.UNKNOWN,
            confidence=analysis.confidence,
            suggestions=[
                "Order status",
                "Product information",
                "Billing support",
                "Technical help",
                "Contact human agent"
            ]
        )
    
    async def _assess_technical_complexity(self, user_message: ChatMessage) -> bool:
        """Assess if technical issue requires human intervention"""
        complex_keywords = [
            "crash", "broken", "corrupted", "lost data", "security",
            "account locked", "password reset", "unauthorized", "hack"
        ]
        
        message_lower = user_message.message_text.lower()
        return any(keyword in message_lower for keyword in complex_keywords)
    
    async def _create_support_ticket(self, session: ChatSession, user_message: ChatMessage, category: str) -> str:
        """Create support ticket"""
        try:
            ticket = SupportTicket(
                ticket_id=str(uuid.uuid4())[:8].upper(),  # Short ticket ID
                customer_id=session.user_id or "guest",
                subject=f"Chat Support - {category}",
                description=user_message.message_text,
                category=category,
                session_id=session.session_id,
                chat_messages=[user_message.message_id]
            )
            
            await self.ticketing_integration.create_ticket(ticket)
            return ticket.ticket_id
            
        except Exception as e:
            logger.error(f"Failed to create support ticket: {e}")
            return f"TEMP-{datetime.utcnow().strftime('%Y%m%d%H%M')}"
    
    async def get_session(self, session_id: str) -> Optional[ChatSession]:
        """Retrieve chat session by ID"""
        return await self.session_manager.get_session(session_id)
    
    async def get_session_history(self, session_id: str, limit: int = 50) -> List[ChatMessage]:
        """Retrieve chat session message history"""
        return await self.session_manager.get_session_messages(session_id, limit)
