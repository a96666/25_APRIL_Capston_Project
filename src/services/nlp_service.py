from typing import Dict, List, Optional, Any
import asyncio
import re
from azure.ai.language.textanalytics import TextAnalyticsClient
from azure.ai.language.conversations import ConversationAnalysisClient
from azure.core.credentials import AzureKeyCredential
from azure.core.exceptions import AzureError

from src.models.chat import IntentType, SentimentType, NLPAnalysis
from src.utils.logger import get_logger
from config.settings import settings

logger = get_logger(__name__)


class NLPService:
    """Azure AI Language service for NLP processing"""
    
    def __init__(self):
        """Initialize Azure AI Language clients"""
        try:
            # Initialize Text Analytics client
            self.text_analytics_client = TextAnalyticsClient(
                endpoint=settings.azure_ai_language_endpoint,
                credential=AzureKeyCredential(settings.azure_ai_language_key)
            )
            
            # Initialize Conversations Analysis client (CLU)
            self.conversations_client = ConversationAnalysisClient(
                endpoint=settings.azure_ai_language_endpoint,
                credential=AzureKeyCredential(settings.azure_ai_language_key)
            )
            
            logger.info("Azure AI Language services initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize Azure AI services: {e}")
            raise
    
    async def analyze_message(self, message: str, language: str = "en") -> NLPAnalysis:
        """Analyze user message using Azure AI services"""
        try:
            # Run analyses in parallel for better performance
            intent_task = self._detect_intent(message, language)
            sentiment_task = self._detect_sentiment(message, language)
            entities_task = self._extract_entities(message, language)
            key_phrases_task = self._extract_key_phrases(message, language)
            
            # Wait for all tasks to complete
            intent, confidence = await intent_task
            sentiment = await sentiment_task
            entities = await entities_task
            key_phrases = await key_phrases_task
            
            return NLPAnalysis(
                intent=intent,
                confidence=confidence,
                sentiment=sentiment,
                entities=entities,
                key_phrases=key_phrases,
                language=language
            )
            
        except Exception as e:
            logger.error(f"Failed to analyze message: {e}")
            # Return fallback analysis
            return NLPAnalysis(
                intent=IntentType.UNKNOWN,
                confidence=0.0,
                sentiment=SentimentType.NEUTRAL,
                entities={},
                key_phrases=[],
                language=language
            )
    
    async def _detect_intent(self, message: str, language: str) -> tuple[IntentType, float]:
        """Detect user intent using rule-based approach (fallback for CLU)"""
        message_lower = message.lower().strip()
        
        # Intent patterns and keywords
        intent_patterns = {
            IntentType.GREETING: [
                r'^(hi|hello|hey|good morning|good afternoon|good evening)',
                r'^(how are you|how do you do)',
                r'\b(greetings|salutations)\b'
            ],
            IntentType.PRODUCT_INQUIRY: [
                r'\b(product|item|service|feature|pricing|cost|price)\b',
                r'\b(what do you offer|what services|what products)\b',
                r'\b(tell me about|information about)\b'
            ],
            IntentType.ORDER_STATUS: [
                r'\b(order|purchase|delivery|shipping|tracking)\b',
                r'\b(where is my order|status of my order)\b',
                r'\b(order number|tracking number)\b'
            ],
            IntentType.BILLING_INQUIRY: [
                r'\b(bill|invoice|payment|charge|fee|cost)\b',
                r'\b(billing statement|account balance)\b',
                r'\b(payment method|credit card)\b'
            ],
            IntentType.TECHNICAL_SUPPORT: [
                r'\b(broken|not working|error|issue|problem|trouble)\b',
                r'\b(bug|glitch|crash|freeze|slow)\b',
                r'\b(how to fix|troubleshoot|technical)\b'
            ],
            IntentType.SUPPORT_REQUEST: [
                r'\b(help|support|assist|contact)\b',
                r'\b(customer service|speak to human|agent)\b',
                r'\b(complaint|issue|problem)\b'
            ],
            IntentType.FEEDBACK: [
                r'\b(feedback|review|opinion|suggestion)\b',
                r'\b(good|bad|excellent|terrible|amazing)\b',
                r'\b(improve|recommend)\b'
            ]
        }
        
        # Check each intent pattern
        for intent, patterns in intent_patterns.items():
            for pattern in patterns:
                if re.search(pattern, message_lower):
                    return intent, 0.8  # High confidence for pattern matches
        
        # Fallback to unknown intent
        return IntentType.UNKNOWN, 0.3
    
    async def _detect_sentiment(self, message: str, language: str) -> SentimentType:
        """Detect sentiment using Azure Text Analytics"""
        try:
            documents = [message]
            response = self.text_analytics_client.analyze_sentiment(
                documents=documents,
                language=language
            )
            
            if response and len(response) > 0:
                sentiment_result = response[0]
                if sentiment_result.sentiment:
                    sentiment_map = {
                        "positive": SentimentType.POSITIVE,
                        "neutral": SentimentType.NEUTRAL,
                        "negative": SentimentType.NEGATIVE,
                        "mixed": SentimentType.MIXED
                    }
                    return sentiment_map.get(sentiment_result.sentiment.lower(), SentimentType.NEUTRAL)
            
        except AzureError as e:
            logger.warning(f"Azure sentiment analysis failed: {e}")
        except Exception as e:
            logger.error(f"Sentiment analysis error: {e}")
        
        # Simple rule-based sentiment as fallback
        positive_words = ["good", "great", "excellent", "amazing", "wonderful", "fantastic", "love", "perfect"]
        negative_words = ["bad", "terrible", "awful", "hate", "horrible", "worst", "disappointed", "frustrated"]
        
        message_lower = message.lower()
        positive_count = sum(1 for word in positive_words if word in message_lower)
        negative_count = sum(1 for word in negative_words if word in message_lower)
        
        if positive_count > negative_count:
            return SentimentType.POSITIVE
        elif negative_count > positive_count:
            return SentimentType.NEGATIVE
        else:
            return SentimentType.NEUTRAL
    
    async def _extract_entities(self, message: str, language: str) -> Dict[str, Any]:
        """Extract entities using Azure Text Analytics"""
        try:
            documents = [message]
            response = self.text_analytics_client.recognize_entities(
                documents=documents,
                language=language
            )
            
            entities = {}
            if response and len(response) > 0:
                for entity in response[0].entities:
                    category = entity.category.lower()
                    if category not in entities:
                        entities[category] = []
                    entities[category].append({
                        "text": entity.text,
                        "confidence_score": entity.confidence_score,
                        "type": entity.category
                    })
            
            return entities
            
        except AzureError as e:
            logger.warning(f"Azure entity extraction failed: {e}")
        except Exception as e:
            logger.error(f"Entity extraction error: {e}")
        
        # Rule-based entity extraction as fallback
        entities = {}
        
        # Extract order numbers
        order_pattern = r'\b(order\s*#?|tracking\s*#?)?\s*([A-Z0-9]{6,12})\b'
        order_matches = re.findall(order_pattern, message, re.IGNORECASE)
        if order_matches:
            entities["order_number"] = [match[1] for match in order_matches]
        
        # Extract email addresses
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        email_matches = re.findall(email_pattern, message)
        if email_matches:
            entities["email"] = email_matches
        
        # Extract phone numbers
        phone_pattern = r'\b(\+?1[-.\s]?)?\(?([0-9]{3})\)?[-.\s]?([0-9]{3})[-.\s]?([0-9]{4})\b'
        phone_matches = re.findall(phone_pattern, message)
        if phone_matches:
            entities["phone"] = [''.join(match) for match in phone_matches]
        
        return entities
    
    async def _extract_key_phrases(self, message: str, language: str) -> List[str]:
        """Extract key phrases using Azure Text Analytics"""
        try:
            documents = [message]
            response = self.text_analytics_client.extract_key_phrases(
                documents=documents,
                language=language
            )
            
            if response and len(response) > 0:
                return response[0].key_phrases
            
        except AzureError as e:
            logger.warning(f"Azure key phrase extraction failed: {e}")
        except Exception as e:
            logger.error(f"Key phrase extraction error: {e}")
        
        # Simple rule-based key phrase extraction as fallback
        # Remove common stop words and extract meaningful phrases
        stop_words = {
            "the", "a", "an", "and", "or", "but", "in", "on", "at", "to", "for",
            "of", "with", "by", "is", "are", "was", "were", "be", "been", "have",
            "has", "had", "do", "does", "did", "will", "would", "should", "could",
            "i", "you", "he", "she", "it", "we", "they", "me", "him", "her", "us", "them"
        }
        
        words = re.findall(r'\b\w+\b', message.lower())
        key_words = [word for word in words if word not in stop_words and len(word) > 2]
        
        # Return top 5 key words as phrases
        return key_words[:5]
    
    async def is_confident(self, analysis: NLPAnalysis) -> bool:
        """Check if the analysis confidence meets threshold"""
        return analysis.confidence >= settings.confidence_threshold
