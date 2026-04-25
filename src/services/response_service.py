from typing import Dict, List, Optional, Any
import re

from src.utils.logger import get_logger

logger = get_logger(__name__)


class ResponseService:
    """Service for generating context-aware responses"""
    
    def __init__(self):
        """Initialize response templates and patterns"""
        self.product_templates = {
            "pricing": "Our pricing varies based on your needs. We offer flexible plans starting from $29/month for basic features, $99/month for professional, and $299/month for enterprise. Would you like me to provide detailed information about any specific plan?",
            "features": "Our platform includes features like real-time analytics, automated workflows, team collaboration tools, and 24/7 customer support. Is there a specific feature you'd like to know more about?",
            "comparison": "We offer three main plans: Basic (for individuals), Professional (for growing teams), and Enterprise (for large organizations). Each plan includes different levels of features and support. What's your team size and what features are most important to you?",
            "availability": "Our services are available globally with 99.9% uptime guarantee. We have data centers in North America, Europe, and Asia-Pacific regions to ensure optimal performance."
        }
        
        self.billing_templates = {
            "payment": "We accept all major credit cards, PayPal, and bank transfers for annual plans. All payments are processed securely through our payment partners.",
            "invoice": "You can view and download your invoices from your account dashboard under the 'Billing' section. Invoices are automatically generated and sent to your registered email address.",
            "refund": "We offer a 30-day money-back guarantee for all new subscriptions. If you're not satisfied, you can request a full refund within the first 30 days.",
            "subscription": "You can manage your subscription, upgrade or downgrade your plan, and update payment methods from your account settings. Changes take effect at the next billing cycle."
        }
        
        self.troubleshooting_steps = {
            "login": {
                "steps": [
                    "Clear your browser cache and cookies",
                    "Try using a different browser",
                    "Check if caps lock is on",
                    "Reset your password using the 'Forgot Password' link",
                    "Disable browser extensions temporarily"
                ],
                "escalation": "If you still can't log in, I can connect you with our technical support team."
            },
            "performance": {
                "steps": [
                    "Check your internet connection speed",
                    "Close unnecessary browser tabs",
                    "Update your browser to the latest version",
                    "Disable browser extensions",
                    "Try accessing from a different device"
                ],
                "escalation": "If performance issues persist, our technical team can investigate further."
            },
            "general": {
                "steps": [
                    "Refresh the page and try again",
                    "Check if you're using a supported browser",
                    "Ensure your browser has JavaScript enabled",
                    "Try logging out and back in",
                    "Check our status page for any ongoing issues"
                ],
                "escalation": "If the issue continues, please provide more details so I can create a support ticket."
            }
        }
        
        logger.info("Response service initialized")
    
    def generate_product_response(self, entities: Dict[str, Any], message: str) -> str:
        """Generate product information response"""
        message_lower = message.lower()
        
        # Check for specific keywords
        if any(word in message_lower for word in ["price", "cost", "pricing", "how much"]):
            return self.product_templates["pricing"]
        elif any(word in message_lower for word in ["feature", "what can", "what do", "capability"]):
            return self.product_templates["features"]
        elif any(word in message_lower for word in ["compare", "difference", "vs", "versus"]):
            return self.product_templates["comparison"]
        elif any(word in message_lower for word in ["available", "where", "location", "global"]):
            return self.product_templates["availability"]
        else:
            return "I'd be happy to help you learn about our products! We offer comprehensive solutions for businesses of all sizes. Could you tell me more about what you're looking for - pricing, specific features, or something else?"
    
    def generate_billing_response(self, entities: Dict[str, Any], message: str) -> str:
        """Generate billing-related response"""
        message_lower = message.lower()
        
        if any(word in message_lower for word in ["pay", "payment", "card", "method"]):
            return self.billing_templates["payment"]
        elif any(word in message_lower for word in ["invoice", "bill", "receipt"]):
            return self.billing_templates["invoice"]
        elif any(word in message_lower for word in ["refund", "money back", "guarantee"]):
            return self.billing_templates["refund"]
        elif any(word in message_lower for word in ["subscription", "plan", "upgrade", "downgrade"]):
            return self.billing_templates["subscription"]
        else:
            return "I can help you with billing questions including payment methods, invoices, refunds, and subscription management. What specific billing concern can I assist you with?"
    
    def generate_troubleshooting_response(self, message: str) -> str:
        """Generate troubleshooting response"""
        message_lower = message.lower()
        
        # Determine the type of issue
        if any(word in message_lower for word in ["login", "sign in", "access", "password"]):
            category = "login"
        elif any(word in message_lower for word in ["slow", "performance", "lag", "loading"]):
            category = "performance"
        else:
            category = "general"
        
        steps = self.troubleshooting_steps[category]["steps"]
        escalation = self.troubleshooting_steps[category]["escalation"]
        
        response = f"I understand you're experiencing issues. Let me suggest some troubleshooting steps:\n\n"
        for i, step in enumerate(steps, 1):
            response += f"{i}. {step}\n"
        
        response += f"\n{escalation}"
        
        return response
    
    def generate_contextual_response(
        self, 
        intent: str, 
        entities: Dict[str, Any], 
        conversation_history: List[str],
        user_message: str
    ) -> str:
        """Generate response based on conversation context"""
        # This is where more sophisticated context-aware logic would go
        # For now, we'll use basic context from recent messages
        
        recent_messages = conversation_history[-3:] if conversation_history else []
        
        # Check if user is following up on a previous topic
        if recent_messages:
            last_bot_message = recent_messages[-1] if len(recent_messages) % 2 == 0 else None
            
            if last_bot_message and "order" in user_message.lower():
                return "I'd be happy to help with your order. Could you please provide your order number so I can check the status for you?"
        
        # Default response based on intent
        intent_responses = {
            "greeting": "Hello! How can I assist you today?",
            "product_inquiry": self.generate_product_response(entities, user_message),
            "billing_inquiry": self.generate_billing_response(entities, user_message),
            "technical_support": self.generate_troubleshooting_response(user_message),
            "unknown": "I'm here to help! Could you please tell me more about what you need assistance with?"
        }
        
        return intent_responses.get(intent, intent_responses["unknown"])
    
    def generate_suggestions(self, intent: str, entities: Dict[str, Any]) -> List[str]:
        """Generate contextual suggestions for user"""
        suggestion_map = {
            "greeting": [
                "Check order status",
                "Product information",
                "Billing inquiry",
                "Technical support"
            ],
            "product_inquiry": [
                "View pricing",
                "Check availability",
                "Compare products",
                "Contact sales"
            ],
            "order_status": [
                "Track package",
                "Modify order",
                "Contact delivery support"
            ],
            "billing_inquiry": [
                "View invoice",
                "Payment methods",
                "Billing history",
                "Contact billing support"
            ],
            "technical_support": [
                "Try troubleshooting steps",
                "Schedule callback",
                "Contact technical team"
            ],
            "support_request": [
                "Provide more details",
                "Check ticket status",
                "Urgent assistance"
            ],
            "feedback": [
                "Leave detailed review",
                "Contact manager",
                "Suggest improvements"
            ],
            "unknown": [
                "Order status",
                "Product information",
                "Billing support",
                "Technical help",
                "Contact human agent"
            ]
        }
        
        return suggestion_map.get(intent, suggestion_map["unknown"])
    
    def should_escalate_to_human(self, intent: str, message: str, entities: Dict[str, Any]) -> bool:
        """Determine if conversation should be escalated to human agent"""
        escalation_keywords = [
            "human", "agent", "person", "representative",
            "manager", "supervisor", "complaint", "lawsuit",
            "cancel", "refund", "urgent", "emergency"
        ]
        
        message_lower = message.lower()
        
        # Check for escalation keywords
        if any(keyword in message_lower for keyword in escalation_keywords):
            return True
        
        # Check for negative sentiment indicators
        negative_indicators = [
            "frustrated", "angry", "terrible", "awful", "disappointed",
            "unacceptable", "worst", "never again", "cancel subscription"
        ]
        
        if any(indicator in message_lower for indicator in negative_indicators):
            return True
        
        # Check for complex technical issues
        if intent == "technical_support":
            complex_indicators = [
                "security", "hack", "breach", "data loss", "corruption",
                "account locked", "unauthorized access"
            ]
            
            if any(indicator in message_lower for indicator in complex_indicators):
                return True
        
        return False
