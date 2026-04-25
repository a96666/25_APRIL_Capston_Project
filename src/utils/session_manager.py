from typing import Dict, List, Optional, Any
import asyncio
from datetime import datetime, timedelta
import json

from src.models.chat import ChatSession, ChatMessage
from src.utils.logger import get_logger

logger = get_logger(__name__)


class SessionManager:
    """Manages chat sessions and message persistence"""
    
    def __init__(self):
        """Initialize session manager"""
        # In-memory session storage (in production, use Redis or database)
        self.sessions: Dict[str, ChatSession] = {}
        self.session_messages: Dict[str, List[ChatMessage]] = {}
        
        # Session cleanup task
        asyncio.create_task(self._cleanup_expired_sessions())
        
        logger.info("Session manager initialized")
    
    async def create_session(self, session: ChatSession) -> bool:
        """Create a new chat session"""
        try:
            self.sessions[session.session_id] = session
            self.session_messages[session.session_id] = []
            
            logger.info(f"Created session {session.session_id}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to create session: {e}")
            return False
    
    async def get_session(self, session_id: str) -> Optional[ChatSession]:
        """Retrieve session by ID"""
        try:
            return self.sessions.get(session_id)
            
        except Exception as e:
            logger.error(f"Failed to get session {session_id}: {e}")
            return None
    
    async def update_session(self, session: ChatSession) -> bool:
        """Update session information"""
        try:
            if session.session_id in self.sessions:
                self.sessions[session.session_id] = session
                logger.info(f"Updated session {session.session_id}")
                return True
            else:
                logger.warning(f"Session {session.session_id} not found for update")
                return False
                
        except Exception as e:
            logger.error(f"Failed to update session {session.session_id}: {e}")
            return False
    
    async def delete_session(self, session_id: str) -> bool:
        """Delete a session and its messages"""
        try:
            if session_id in self.sessions:
                del self.sessions[session_id]
            
            if session_id in self.session_messages:
                del self.session_messages[session_id]
            
            logger.info(f"Deleted session {session_id}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to delete session {session_id}: {e}")
            return False
    
    async def add_message(self, message: ChatMessage) -> bool:
        """Add a message to a session"""
        try:
            session_id = message.session_id
            
            if session_id not in self.session_messages:
                self.session_messages[session_id] = []
            
            self.session_messages[session_id].append(message)
            
            # Limit message count per session
            max_messages = 100
            if len(self.session_messages[session_id]) > max_messages:
                self.session_messages[session_id] = self.session_messages[session_id][-max_messages:]
            
            logger.info(f"Added message {message.message_id} to session {session_id}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to add message to session {message.session_id}: {e}")
            return False
    
    async def get_session_messages(self, session_id: str, limit: int = 50) -> List[ChatMessage]:
        """Retrieve messages for a session"""
        try:
            messages = self.session_messages.get(session_id, [])
            
            # Return most recent messages
            return messages[-limit:] if len(messages) > limit else messages
            
        except Exception as e:
            logger.error(f"Failed to get messages for session {session_id}: {e}")
            return []
    
    async def get_active_sessions(self) -> List[ChatSession]:
        """Get all active sessions"""
        try:
            current_time = datetime.utcnow()
            active_threshold = timedelta(minutes=30)  # Session considered active if activity within 30 minutes
            
            active_sessions = [
                session for session in self.sessions.values()
                if session.is_active and 
                (current_time - session.last_activity) < active_threshold
            ]
            
            return active_sessions
            
        except Exception as e:
            logger.error(f"Failed to get active sessions: {e}")
            return []
    
    async def get_session_statistics(self) -> Dict[str, Any]:
        """Get session statistics"""
        try:
            total_sessions = len(self.sessions)
            active_sessions = len(await self.get_active_sessions())
            
            # Calculate total messages
            total_messages = sum(
                len(messages) for messages in self.session_messages.values()
            )
            
            # Session duration statistics
            current_time = datetime.utcnow()
            session_durations = []
            
            for session in self.sessions.values():
                duration = (current_time - session.started_at).total_seconds() / 3600  # hours
                session_durations.append(duration)
            
            avg_duration = sum(session_durations) / len(session_durations) if session_durations else 0
            
            stats = {
                "total_sessions": total_sessions,
                "active_sessions": active_sessions,
                "total_messages": total_messages,
                "average_session_duration_hours": round(avg_duration, 2),
                "average_messages_per_session": round(total_messages / total_sessions, 2) if total_sessions > 0 else 0
            }
            
            return stats
            
        except Exception as e:
            logger.error(f"Failed to get session statistics: {e}")
            return {}
    
    async def update_session_context(self, session_id: str, context: Dict[str, Any]) -> bool:
        """Update session context"""
        try:
            session = await self.get_session(session_id)
            if session:
                if not session.context:
                    session.context = {}
                
                session.context.update(context)
                await self.update_session(session)
                return True
            
            return False
            
        except Exception as e:
            logger.error(f"Failed to update context for session {session_id}: {e}")
            return False
    
    async def get_session_context(self, session_id: str) -> Dict[str, Any]:
        """Get session context"""
        try:
            session = await self.get_session(session_id)
            return session.context if session and session.context else {}
            
        except Exception as e:
            logger.error(f"Failed to get context for session {session_id}: {e}")
            return {}
    
    async def _cleanup_expired_sessions(self):
        """Background task to clean up expired sessions"""
        while True:
            try:
                await asyncio.sleep(3600)  # Run every hour
                
                current_time = datetime.utcnow()
                expiry_threshold = timedelta(hours=24)  # Sessions expire after 24 hours of inactivity
                
                expired_sessions = []
                
                for session_id, session in self.sessions.items():
                    if (current_time - session.last_activity) > expiry_threshold:
                        expired_sessions.append(session_id)
                
                for session_id in expired_sessions:
                    await self.delete_session(session_id)
                    logger.info(f"Cleaned up expired session {session_id}")
                
                if expired_sessions:
                    logger.info(f"Cleaned up {len(expired_sessions)} expired sessions")
                
            except Exception as e:
                logger.error(f"Session cleanup failed: {e}")
    
    async def search_sessions(self, criteria: Dict[str, Any]) -> List[ChatSession]:
        """Search sessions based on criteria"""
        try:
            matching_sessions = []
            
            for session in self.sessions.values():
                matches = True
                
                # Check user_id
                if "user_id" in criteria:
                    if session.user_id != criteria["user_id"]:
                        matches = False
                
                # Check date range
                if "start_date" in criteria:
                    if session.started_at < criteria["start_date"]:
                        matches = False
                
                if "end_date" in criteria:
                    if session.started_at > criteria["end_date"]:
                        matches = False
                
                # Check activity
                if "is_active" in criteria:
                    if session.is_active != criteria["is_active"]:
                        matches = False
                
                if matches:
                    matching_sessions.append(session)
            
            return matching_sessions
            
        except Exception as e:
            logger.error(f"Failed to search sessions: {e}")
            return []
    
    async def export_session_data(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Export session data for analysis"""
        try:
            session = await self.get_session(session_id)
            if not session:
                return None
            
            messages = await self.get_session_messages(session_id)
            
            export_data = {
                "session": {
                    "session_id": session.session_id,
                    "user_id": session.user_id,
                    "started_at": session.started_at.isoformat(),
                    "last_activity": session.last_activity.isoformat(),
                    "message_count": session.message_count,
                    "is_active": session.is_active,
                    "context": session.context
                },
                "messages": [
                    {
                        "message_id": msg.message_id,
                        "message_text": msg.message_text,
                        "is_bot": msg.is_bot,
                        "timestamp": msg.timestamp.isoformat(),
                        "intent": msg.intent.value if msg.intent else None,
                        "sentiment": msg.sentiment.value if msg.sentiment else None,
                        "confidence_score": msg.confidence_score,
                        "entities": msg.entities
                    }
                    for msg in messages
                ]
            }
            
            return export_data
            
        except Exception as e:
            logger.error(f"Failed to export session data for {session_id}: {e}")
            return None
