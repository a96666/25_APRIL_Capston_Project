from typing import Dict, List, Optional, Any
import asyncio
from datetime import datetime, timedelta
import httpx

from src.models.chat import CustomerInfo
from src.utils.logger import get_logger
from config.settings import settings

logger = get_logger(__name__)


class CRMIntegration:
    """CRM system integration for customer data management"""
    
    def __init__(self):
        """Initialize CRM integration"""
        self.api_url = settings.crm_api_url
        self.api_key = settings.crm_api_key
        self.timeout = 30.0
        
        # Mock customer database for demonstration
        self.mock_customers = self._initialize_mock_customers()
        
        logger.info("CRM integration initialized")
    
    def _initialize_mock_customers(self) -> Dict[str, CustomerInfo]:
        """Initialize mock customer data for demonstration"""
        customers = {
            "CUST001": CustomerInfo(
                customer_id="CUST001",
                name="John Smith",
                email="john.smith@example.com",
                phone="+1-555-0123",
                account_status="active",
                subscription_type="professional",
                last_order_date=datetime.utcnow() - timedelta(days=15),
                support_tier="premium",
                preferences={"language": "en", "timezone": "EST", "notifications": "email"}
            ),
            "CUST002": CustomerInfo(
                customer_id="CUST002",
                name="Sarah Johnson",
                email="sarah.j@example.com",
                phone="+1-555-0124",
                account_status="active",
                subscription_type="enterprise",
                last_order_date=datetime.utcnow() - timedelta(days=3),
                support_tier="vip",
                preferences={"language": "en", "timezone": "PST", "notifications": "sms"}
            ),
            "CUST003": CustomerInfo(
                customer_id="CUST003",
                name="Mike Davis",
                email="mike.davis@example.com",
                phone="+1-555-0125",
                account_status="inactive",
                subscription_type="basic",
                last_order_date=datetime.utcnow() - timedelta(days=90),
                support_tier="standard",
                preferences={"language": "en", "timezone": "CST", "notifications": "email"}
            )
        }
        return customers
    
    async def get_customer(self, customer_id: str) -> Optional[CustomerInfo]:
        """Retrieve customer information by ID"""
        try:
            # Try mock data first
            if customer_id in self.mock_customers:
                logger.info(f"Retrieved customer {customer_id} from mock data")
                return self.mock_customers[customer_id]
            
            # If real CRM is configured, try it
            if self.api_url and self.api_key:
                return await self._get_customer_from_crm(customer_id)
            
            logger.warning(f"Customer {customer_id} not found")
            return None
            
        except Exception as e:
            logger.error(f"Failed to retrieve customer {customer_id}: {e}")
            return None
    
    async def _get_customer_from_crm(self, customer_id: str) -> Optional[CustomerInfo]:
        """Retrieve customer from real CRM system"""
        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(
                    f"{self.api_url}/customers/{customer_id}",
                    headers=headers
                )
                
                if response.status_code == 200:
                    data = response.json()
                    return CustomerInfo(**data)
                else:
                    logger.warning(f"CRM API returned status {response.status_code}")
                    return None
                    
        except httpx.TimeoutException:
            logger.error("CRM API request timed out")
            return None
        except Exception as e:
            logger.error(f"CRM API request failed: {e}")
            return None
    
    async def search_customers(self, query: str, search_type: str = "email") -> List[CustomerInfo]:
        """Search for customers by various criteria"""
        try:
            results = []
            
            # Search in mock data
            for customer in self.mock_customers.values():
                if search_type == "email" and query.lower() in customer.email.lower():
                    results.append(customer)
                elif search_type == "name" and query.lower() in customer.name.lower():
                    results.append(customer)
                elif search_type == "phone" and query in customer.phone:
                    results.append(customer)
            
            logger.info(f"Found {len(results)} customers matching {search_type}: {query}")
            return results
            
        except Exception as e:
            logger.error(f"Failed to search customers: {e}")
            return []
    
    async def update_customer(self, customer_id: str, updates: Dict[str, Any]) -> bool:
        """Update customer information"""
        try:
            # Update mock data
            if customer_id in self.mock_customers:
                customer = self.mock_customers[customer_id]
                for key, value in updates.items():
                    if hasattr(customer, key):
                        setattr(customer, key, value)
                
                logger.info(f"Updated customer {customer_id}")
                return True
            
            # Update in real CRM if configured
            if self.api_url and self.api_key:
                return await self._update_customer_in_crm(customer_id, updates)
            
            return False
            
        except Exception as e:
            logger.error(f"Failed to update customer {customer_id}: {e}")
            return False
    
    async def _update_customer_in_crm(self, customer_id: str, updates: Dict[str, Any]) -> bool:
        """Update customer in real CRM system"""
        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.patch(
                    f"{self.api_url}/customers/{customer_id}",
                    headers=headers,
                    json=updates
                )
                
                if response.status_code == 200:
                    logger.info(f"Successfully updated customer {customer_id} in CRM")
                    return True
                else:
                    logger.warning(f"CRM update returned status {response.status_code}")
                    return False
                    
        except Exception as e:
            logger.error(f"CRM update failed: {e}")
            return False
    
    async def create_customer(self, customer_data: Dict[str, Any]) -> Optional[CustomerInfo]:
        """Create a new customer record"""
        try:
            # Create in mock data
            customer_id = f"CUST{len(self.mock_customers) + 1:03d}"
            customer = CustomerInfo(
                customer_id=customer_id,
                name=customer_data.get("name", ""),
                email=customer_data.get("email", ""),
                phone=customer_data.get("phone"),
                account_status=customer_data.get("account_status", "active"),
                subscription_type=customer_data.get("subscription_type", "basic"),
                support_tier=customer_data.get("support_tier", "standard"),
                preferences=customer_data.get("preferences", {})
            )
            
            self.mock_customers[customer_id] = customer
            logger.info(f"Created new customer {customer_id}")
            return customer
            
        except Exception as e:
            logger.error(f"Failed to create customer: {e}")
            return None
    
    async def get_customer_orders(self, customer_id: str) -> List[Dict[str, Any]]:
        """Retrieve customer order history"""
        try:
            # Mock order data
            if customer_id in self.mock_customers:
                mock_orders = [
                    {
                        "order_id": f"ORD{customer_id}001",
                        "customer_id": customer_id,
                        "order_date": datetime.utcnow() - timedelta(days=15),
                        "status": "delivered",
                        "total_amount": 299.99,
                        "items": ["Product A", "Product B"]
                    },
                    {
                        "order_id": f"ORD{customer_id}002",
                        "customer_id": customer_id,
                        "order_date": datetime.utcnow() - timedelta(days=3),
                        "status": "in_transit",
                        "total_amount": 149.99,
                        "items": ["Product C"]
                    }
                ]
                return mock_orders
            
            return []
            
        except Exception as e:
            logger.error(f"Failed to get orders for customer {customer_id}: {e}")
            return []
    
    async def get_customer_tickets(self, customer_id: str) -> List[Dict[str, Any]]:
        """Retrieve customer support ticket history"""
        try:
            # Mock ticket data
            if customer_id in self.mock_customers:
                mock_tickets = [
                    {
                        "ticket_id": f"TKT{customer_id}001",
                        "customer_id": customer_id,
                        "subject": "Login Issue",
                        "status": "resolved",
                        "created_at": datetime.utcnow() - timedelta(days=30),
                        "priority": "medium"
                    }
                ]
                return mock_tickets
            
            return []
            
        except Exception as e:
            logger.error(f"Failed to get tickets for customer {customer_id}: {e}")
            return []
    
    async def is_premium_customer(self, customer_id: str) -> bool:
        """Check if customer has premium status"""
        try:
            customer = await self.get_customer(customer_id)
            if customer:
                return customer.support_tier in ["premium", "vip"]
            return False
            
        except Exception as e:
            logger.error(f"Failed to check premium status for {customer_id}: {e}")
            return False
    
    async def get_customer_preferences(self, customer_id: str) -> Dict[str, Any]:
        """Retrieve customer communication preferences"""
        try:
            customer = await self.get_customer(customer_id)
            if customer and customer.preferences:
                return customer.preferences
            
            # Default preferences
            return {
                "language": "en",
                "timezone": "UTC",
                "notifications": "email",
                "contact_hours": "9-17"
            }
            
        except Exception as e:
            logger.error(f"Failed to get preferences for {customer_id}: {e}")
            return {}
