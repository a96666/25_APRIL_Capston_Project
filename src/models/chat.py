from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum


class IntentType(str, Enum):
    """Chatbot intent types"""
    GREETING = "greeting"
    PRODUCT_INQUIRY = "product_inquiry"
    ORDER_STATUS = "order_status"
    SUPPORT_REQUEST = "support_request"
    BILLING_INQUIRY = "billing_inquiry"
    TECHNICAL_SUPPORT = "technical_support"
    FEEDBACK = "feedback"
    UNKNOWN = "unknown"


class SentimentType(str, Enum):
    """Sentiment analysis results"""
    POSITIVE = "positive"
    NEUTRAL = "neutral"
    NEGATIVE = "negative"
    MIXED = "mixed"


class ChatMessage(BaseModel):
    """Individual chat message model"""
    message_id: str = Field(..., description="Unique message identifier")
    session_id: str = Field(..., description="Chat session identifier")
    user_id: Optional[str] = Field(None, description="User identifier if authenticated")
    message_text: str = Field(..., description="Message content")
    is_bot: bool = Field(False, description="True if message is from bot")
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    intent: Optional[IntentType] = Field(None, description="Detected intent")
    sentiment: Optional[SentimentType] = Field(None, description="Detected sentiment")
    confidence_score: Optional[float] = Field(None, description="Intent confidence score")
    entities: Optional[Dict[str, Any]] = Field(None, description="Extracted entities")
    metadata: Optional[Dict[str, Any]] = Field(None, description="Additional metadata")


class ChatSession(BaseModel):
    """Chat session model"""
    session_id: str = Field(..., description="Unique session identifier")
    user_id: Optional[str] = Field(None, description="User identifier")
    started_at: datetime = Field(default_factory=datetime.utcnow)
    last_activity: datetime = Field(default_factory=datetime.utcnow)
    message_count: int = Field(default=0)
    is_active: bool = Field(default=True)
    context: Optional[Dict[str, Any]] = Field(None, description="Session context")
    customer_info: Optional[Dict[str, Any]] = Field(None, description="Customer information")


class ChatRequest(BaseModel):
    """Chat API request model"""
    message: str = Field(..., description="User message", min_length=1, max_length=1000)
    session_id: Optional[str] = Field(None, description="Existing session ID")
    user_id: Optional[str] = Field(None, description="User identifier")
    context: Optional[Dict[str, Any]] = Field(None, description="Additional context")


class ChatResponse(BaseModel):
    """Chat API response model"""
    response: str = Field(..., description="Bot response")
    session_id: str = Field(..., description="Chat session ID")
    message_id: str = Field(..., description="Response message ID")
    intent: IntentType = Field(..., description="Detected intent")
    confidence: float = Field(..., description="Intent confidence score")
    suggestions: Optional[List[str]] = Field(None, description="Suggested follow-up actions")
    requires_human_agent: bool = Field(False, description="If human intervention needed")
    ticket_created: Optional[str] = Field(None, description="Ticket ID if created")


class CustomerInfo(BaseModel):
    """Customer information model"""
    customer_id: str
    name: str
    email: str
    phone: Optional[str] = None
    account_status: str
    subscription_type: Optional[str] = None
    last_order_date: Optional[datetime] = None
    support_tier: str = "standard"
    preferences: Optional[Dict[str, Any]] = None


class SupportTicket(BaseModel):
    """Support ticket model"""
    ticket_id: str
    customer_id: str
    subject: str
    description: str
    priority: str = "medium"
    status: str = "open"
    category: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    assigned_agent: Optional[str] = None
    session_id: Optional[str] = None
    chat_messages: Optional[List[str]] = Field(None, description="Related message IDs")


class NLPAnalysis(BaseModel):
    """NLP analysis results"""
    intent: IntentType
    confidence: float
    sentiment: SentimentType
    entities: Dict[str, Any]
    key_phrases: List[str]
    language: str = "en"


class SystemHealth(BaseModel):
    """System health check response"""
    status: str
    timestamp: datetime
    services: Dict[str, str]
    response_time_ms: float
    database_connected: bool
    redis_connected: bool
    azure_ai_connected: bool
