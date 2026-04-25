from typing import Dict, List, Optional, Any
import asyncio
from datetime import datetime, timedelta
import httpx

from src.models.chat import SupportTicket
from src.utils.logger import get_logger
from config.settings import settings

logger = get_logger(__name__)


class TicketingIntegration:
    """Ticketing system integration for support ticket management"""
    
    def __init__(self):
        """Initialize ticketing integration"""
        self.api_url = settings.ticketing_api_url
        self.api_key = settings.ticketing_api_key
        self.timeout = 30.0
        
        # Mock ticket database for demonstration
        self.mock_tickets = self._initialize_mock_tickets()
        
        logger.info("Ticketing integration initialized")
    
    def _initialize_mock_tickets(self) -> Dict[str, SupportTicket]:
        """Initialize mock ticket data for demonstration"""
        tickets = {
            "TKT001": SupportTicket(
                ticket_id="TKT001",
                customer_id="CUST001",
                subject="Login Issues",
                description="Customer unable to log into account",
                priority="medium",
                status="resolved",
                category="Technical Support",
                created_at=datetime.utcnow() - timedelta(days=5),
                assigned_agent="agent_smith"
            ),
            "TKT002": SupportTicket(
                ticket_id="TKT002",
                customer_id="CUST002",
                subject="Billing Question",
                description="Question about recent invoice",
                priority="low",
                status="open",
                category="Billing",
                created_at=datetime.utcnow() - timedelta(days=1),
                assigned_agent=None
            )
        }
        return tickets
    
    async def create_ticket(self, ticket: SupportTicket) -> bool:
        """Create a new support ticket"""
        try:
            # Add to mock database
            self.mock_tickets[ticket.ticket_id] = ticket
            
            # If real ticketing system is configured, create there too
            if self.api_url and self.api_key:
                success = await self._create_ticket_in_system(ticket)
                if not success:
                    logger.warning(f"Failed to create ticket {ticket.ticket_id} in external system")
            
            logger.info(f"Created support ticket {ticket.ticket_id}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to create ticket: {e}")
            return False
    
    async def _create_ticket_in_system(self, ticket: SupportTicket) -> bool:
        """Create ticket in external ticketing system"""
        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            ticket_data = {
                "ticket_id": ticket.ticket_id,
                "customer_id": ticket.customer_id,
                "subject": ticket.subject,
                "description": ticket.description,
                "priority": ticket.priority,
                "category": ticket.category,
                "session_id": ticket.session_id
            }
            
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    f"{self.api_url}/tickets",
                    headers=headers,
                    json=ticket_data
                )
                
                if response.status_code == 201:
                    logger.info(f"Successfully created ticket {ticket.ticket_id} in external system")
                    return True
                else:
                    logger.warning(f"External ticketing API returned status {response.status_code}")
                    return False
                    
        except Exception as e:
            logger.error(f"External ticketing API request failed: {e}")
            return False
    
    async def get_ticket(self, ticket_id: str) -> Optional[SupportTicket]:
        """Retrieve ticket by ID"""
        try:
            # Try mock data first
            if ticket_id in self.mock_tickets:
                logger.info(f"Retrieved ticket {ticket_id} from mock data")
                return self.mock_tickets[ticket_id]
            
            # If real system is configured, try it
            if self.api_url and self.api_key:
                return await self._get_ticket_from_system(ticket_id)
            
            logger.warning(f"Ticket {ticket_id} not found")
            return None
            
        except Exception as e:
            logger.error(f"Failed to retrieve ticket {ticket_id}: {e}")
            return None
    
    async def _get_ticket_from_system(self, ticket_id: str) -> Optional[SupportTicket]:
        """Retrieve ticket from external ticketing system"""
        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(
                    f"{self.api_url}/tickets/{ticket_id}",
                    headers=headers
                )
                
                if response.status_code == 200:
                    data = response.json()
                    return SupportTicket(**data)
                else:
                    logger.warning(f"External ticketing API returned status {response.status_code}")
                    return None
                    
        except Exception as e:
            logger.error(f"External ticketing API request failed: {e}")
            return None
    
    async def update_ticket(self, ticket_id: str, updates: Dict[str, Any]) -> bool:
        """Update ticket information"""
        try:
            # Update mock data
            if ticket_id in self.mock_tickets:
                ticket = self.mock_tickets[ticket_id]
                for key, value in updates.items():
                    if hasattr(ticket, key):
                        setattr(ticket, key, value)
                
                logger.info(f"Updated ticket {ticket_id}")
                return True
            
            # Update in external system if configured
            if self.api_url and self.api_key:
                return await self._update_ticket_in_system(ticket_id, updates)
            
            return False
            
        except Exception as e:
            logger.error(f"Failed to update ticket {ticket_id}: {e}")
            return False
    
    async def _update_ticket_in_system(self, ticket_id: str, updates: Dict[str, Any]) -> bool:
        """Update ticket in external ticketing system"""
        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.patch(
                    f"{self.api_url}/tickets/{ticket_id}",
                    headers=headers,
                    json=updates
                )
                
                if response.status_code == 200:
                    logger.info(f"Successfully updated ticket {ticket_id} in external system")
                    return True
                else:
                    logger.warning(f"External ticketing API returned status {response.status_code}")
                    return False
                    
        except Exception as e:
            logger.error(f"External ticketing API request failed: {e}")
            return False
    
    async def get_customer_tickets(self, customer_id: str) -> List[SupportTicket]:
        """Retrieve all tickets for a customer"""
        try:
            customer_tickets = []
            
            # Search in mock data
            for ticket in self.mock_tickets.values():
                if ticket.customer_id == customer_id:
                    customer_tickets.append(ticket)
            
            logger.info(f"Found {len(customer_tickets)} tickets for customer {customer_id}")
            return customer_tickets
            
        except Exception as e:
            logger.error(f"Failed to get tickets for customer {customer_id}: {e}")
            return []
    
    async def assign_ticket(self, ticket_id: str, agent_id: str) -> bool:
        """Assign ticket to an agent"""
        return await self.update_ticket(ticket_id, {"assigned_agent": agent_id})
    
    async def close_ticket(self, ticket_id: str, resolution: Optional[str] = None) -> bool:
        """Close a ticket"""
        updates = {"status": "closed"}
        if resolution:
            updates["resolution"] = resolution
        
        return await self.update_ticket(ticket_id, updates)
    
    async def get_ticket_statistics(self, days: int = 30) -> Dict[str, Any]:
        """Get ticket statistics for the specified period"""
        try:
            cutoff_date = datetime.utcnow() - timedelta(days=days)
            
            recent_tickets = [
                ticket for ticket in self.mock_tickets.values()
                if ticket.created_at >= cutoff_date
            ]
            
            stats = {
                "total_tickets": len(recent_tickets),
                "open_tickets": len([t for t in recent_tickets if t.status == "open"]),
                "resolved_tickets": len([t for t in recent_tickets if t.status == "resolved"]),
                "closed_tickets": len([t for t in recent_tickets if t.status == "closed"]),
                "by_priority": {
                    "high": len([t for t in recent_tickets if t.priority == "high"]),
                    "medium": len([t for t in recent_tickets if t.priority == "medium"]),
                    "low": len([t for t in recent_tickets if t.priority == "low"])
                },
                "by_category": {},
                "average_resolution_time_hours": 0
            }
            
            # Category breakdown
            for ticket in recent_tickets:
                category = ticket.category
                if category not in stats["by_category"]:
                    stats["by_category"][category] = 0
                stats["by_category"][category] += 1
            
            # Calculate average resolution time (mock calculation)
            resolved_tickets = [t for t in recent_tickets if t.status in ["resolved", "closed"]]
            if resolved_tickets:
                total_time = sum(24 for _ in resolved_tickets)  # Mock: 24 hours average
                stats["average_resolution_time_hours"] = total_time / len(resolved_tickets)
            
            return stats
            
        except Exception as e:
            logger.error(f"Failed to get ticket statistics: {e}")
            return {}
    
    async def get_agent_workload(self, agent_id: str) -> Dict[str, Any]:
        """Get workload statistics for a specific agent"""
        try:
            agent_tickets = [
                ticket for ticket in self.mock_tickets.values()
                if ticket.assigned_agent == agent_id
            ]
            
            open_tickets = [t for t in agent_tickets if t.status == "open"]
            
            workload = {
                "agent_id": agent_id,
                "total_assigned": len(agent_tickets),
                "open_tickets": len(open_tickets),
                "resolved_today": 0,  # Mock calculation
                "average_resolution_time": 0  # Mock calculation
            }
            
            return workload
            
        except Exception as e:
            logger.error(f"Failed to get workload for agent {agent_id}: {e}")
            return {}
    
    async def escalate_ticket(self, ticket_id: str, reason: str) -> bool:
        """Escalate ticket to higher priority"""
        updates = {
            "priority": "high",
            "escalated": True,
            "escalation_reason": reason
        }
        
        return await self.update_ticket(ticket_id, updates)
