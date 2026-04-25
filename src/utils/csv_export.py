import csv
import os
from datetime import datetime
from typing import List, Dict, Any
from ..models.chat import ChatMessage, ChatSession, CustomerInfo, SupportTicket


class CSVExporter:
    """Utility class for exporting chatbot data to CSV format"""
    
    def __init__(self, export_dir: str = "exports"):
        self.export_dir = export_dir
        self._ensure_export_directory()
    
    def _ensure_export_directory(self):
        """Create export directory if it doesn't exist"""
        if not os.path.exists(self.export_dir):
            os.makedirs(self.export_dir)
    
    def export_sessions_to_csv(self, sessions: List[ChatSession], filename: str = None) -> str:
        """Export chat sessions to CSV file"""
        if filename is None:
            filename = f"sessions_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        
        filepath = os.path.join(self.export_dir, filename)
        
        with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
            fieldnames = [
                'session_id', 'user_id', 'started_at', 'last_activity', 
                'message_count', 'is_active', 'context'
            ]
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            
            for session in sessions:
                writer.writerow({
                    'session_id': session.session_id,
                    'user_id': session.user_id or '',
                    'started_at': session.started_at.isoformat() if session.started_at else '',
                    'last_activity': session.last_activity.isoformat() if session.last_activity else '',
                    'message_count': session.message_count,
                    'is_active': session.is_active,
                    'context': str(session.context) if session.context else ''
                })
        
        return filepath
    
    def export_messages_to_csv(self, messages: List[ChatMessage], filename: str = None) -> str:
        """Export chat messages to CSV file"""
        if filename is None:
            filename = f"messages_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        
        filepath = os.path.join(self.export_dir, filename)
        
        with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
            fieldnames = [
                'message_id', 'session_id', 'user_id', 'message_text', 
                'is_bot', 'timestamp', 'intent', 'sentiment', 
                'confidence_score', 'entities'
            ]
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            
            for message in messages:
                writer.writerow({
                    'message_id': message.message_id,
                    'session_id': message.session_id,
                    'user_id': message.user_id or '',
                    'message_text': message.message_text,
                    'is_bot': message.is_bot,
                    'timestamp': message.timestamp.isoformat() if message.timestamp else '',
                    'intent': message.intent.value if message.intent else '',
                    'sentiment': message.sentiment.value if message.sentiment else '',
                    'confidence_score': message.confidence_score or 0.0,
                    'entities': str(message.entities) if message.entities else ''
                })
        
        return filepath
    
    def export_customers_to_csv(self, customers: List[CustomerInfo], filename: str = None) -> str:
        """Export customer data to CSV file"""
        if filename is None:
            filename = f"customers_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        
        filepath = os.path.join(self.export_dir, filename)
        
        with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
            fieldnames = [
                'customer_id', 'name', 'email', 'phone', 'account_status',
                'subscription_type', 'last_order_date', 'support_tier', 'preferences'
            ]
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            
            for customer in customers:
                writer.writerow({
                    'customer_id': customer.customer_id,
                    'name': customer.name,
                    'email': customer.email,
                    'phone': customer.phone or '',
                    'account_status': customer.account_status,
                    'subscription_type': customer.subscription_type or '',
                    'last_order_date': customer.last_order_date.isoformat() if customer.last_order_date else '',
                    'support_tier': customer.support_tier,
                    'preferences': str(customer.preferences) if customer.preferences else ''
                })
        
        return filepath
    
    def export_tickets_to_csv(self, tickets: List[SupportTicket], filename: str = None) -> str:
        """Export support tickets to CSV file"""
        if filename is None:
            filename = f"tickets_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        
        filepath = os.path.join(self.export_dir, filename)
        
        with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
            fieldnames = [
                'ticket_id', 'customer_id', 'subject', 'description', 'priority',
                'status', 'category', 'created_at', 'assigned_agent', 'session_id'
            ]
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            
            for ticket in tickets:
                writer.writerow({
                    'ticket_id': ticket.ticket_id,
                    'customer_id': ticket.customer_id,
                    'subject': ticket.subject,
                    'description': ticket.description,
                    'priority': ticket.priority,
                    'status': ticket.status,
                    'category': ticket.category,
                    'created_at': ticket.created_at.isoformat() if ticket.created_at else '',
                    'assigned_agent': ticket.assigned_agent or '',
                    'session_id': ticket.session_id or ''
                })
        
        return filepath
    
    def export_analytics_to_csv(self, analytics_data: Dict[str, Any], filename: str = None) -> str:
        """Export analytics data to CSV file"""
        if filename is None:
            filename = f"analytics_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        
        filepath = os.path.join(self.export_dir, filename)
        
        with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
            fieldnames = ['metric', 'value', 'timestamp']
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            
            timestamp = datetime.now().isoformat()
            for metric, value in analytics_data.items():
                writer.writerow({
                    'metric': metric,
                    'value': str(value),
                    'timestamp': timestamp
                })
        
        return filepath
