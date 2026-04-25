import pytest
from unittest.mock import Mock, patch, AsyncMock
from datetime import datetime, timedelta

from src.integrations.crm_integration import CRMIntegration
from src.integrations.ticketing_integration import TicketingIntegration
from src.models.chat import CustomerInfo, SupportTicket


class TestCRMIntegration:
    """Test cases for CRM integration"""
    
    @pytest.fixture
    def crm_integration(self):
        """Create CRM integration instance"""
        return CRMIntegration()
    
    @pytest.mark.asyncio
    async def test_get_customer_success(self, crm_integration):
        """Test successful customer retrieval"""
        customer = await crm_integration.get_customer("CUST001")
        
        assert customer is not None
        assert customer.customer_id == "CUST001"
        assert customer.name == "John Smith"
        assert customer.email == "john.smith@example.com"
        assert customer.account_status == "active"
    
    @pytest.mark.asyncio
    async def test_get_customer_not_found(self, crm_integration):
        """Test customer retrieval when not found"""
        customer = await crm_integration.get_customer("NONEXISTENT")
        
        assert customer is None
    
    @pytest.mark.asyncio
    async def test_search_customers_by_email(self, crm_integration):
        """Test customer search by email"""
        customers = await crm_integration.search_customers("john.smith@example.com", "email")
        
        assert len(customers) == 1
        assert customers[0].customer_id == "CUST001"
        assert customers[0].email == "john.smith@example.com"
    
    @pytest.mark.asyncio
    async def test_search_customers_by_name(self, crm_integration):
        """Test customer search by name"""
        customers = await crm_integration.search_customers("Sarah", "name")
        
        assert len(customers) == 1
        assert customers[0].customer_id == "CUST002"
        assert "Sarah" in customers[0].name
    
    @pytest.mark.asyncio
    async def test_update_customer(self, crm_integration):
        """Test customer information update"""
        success = await crm_integration.update_customer("CUST001", {
            "phone": "+1-555-9999",
            "support_tier": "vip"
        })
        
        assert success is True
        
        # Verify update
        customer = await crm_integration.get_customer("CUST001")
        assert customer.phone == "+1-555-9999"
        assert customer.support_tier == "vip"
    
    @pytest.mark.asyncio
    async def test_create_customer(self, crm_integration):
        """Test new customer creation"""
        customer_data = {
            "name": "Alice Wilson",
            "email": "alice.wilson@example.com",
            "phone": "+1-555-0130",
            "subscription_type": "professional"
        }
        
        customer = await crm_integration.create_customer(customer_data)
        
        assert customer is not None
        assert customer.customer_id == "CUST004"  # Should be next available ID
        assert customer.name == "Alice Wilson"
        assert customer.email == "alice.wilson@example.com"
        assert customer.account_status == "active"
    
    @pytest.mark.asyncio
    async def test_get_customer_orders(self, crm_integration):
        """Test retrieving customer orders"""
        orders = await crm_integration.get_customer_orders("CUST001")
        
        assert len(orders) > 0
        assert all("order_id" in order for order in orders)
        assert all("customer_id" in order for order in orders)
        assert all(order["customer_id"] == "CUST001" for order in orders)
    
    @pytest.mark.asyncio
    async def test_get_customer_tickets(self, crm_integration):
        """Test retrieving customer tickets"""
        tickets = await crm_integration.get_customer_tickets("CUST001")
        
        assert len(tickets) > 0
        assert all("ticket_id" in ticket for ticket in tickets)
        assert all("customer_id" in ticket for ticket in tickets)
    
    @pytest.mark.asyncio
    async def test_is_premium_customer(self, crm_integration):
        """Test premium customer status check"""
        # Test premium customer
        is_premium = await crm_integration.is_premium_customer("CUST001")
        assert is_premium is True
        
        # Test standard customer
        is_premium = await crm_integration.is_premium_customer("CUST003")
        assert is_premium is False
    
    @pytest.mark.asyncio
    async def test_get_customer_preferences(self, crm_integration):
        """Test customer preferences retrieval"""
        preferences = await crm_integration.get_customer_preferences("CUST001")
        
        assert "language" in preferences
        assert "timezone" in preferences
        assert "notifications" in preferences


class TestTicketingIntegration:
    """Test cases for ticketing integration"""
    
    @pytest.fixture
    def ticketing_integration(self):
        """Create ticketing integration instance"""
        return TicketingIntegration()
    
    @pytest.mark.asyncio
    async def test_create_ticket(self, ticketing_integration):
        """Test support ticket creation"""
        ticket = SupportTicket(
            ticket_id="TKT003",
            customer_id="CUST001",
            subject="Test Issue",
            description="This is a test ticket",
            category="Technical Support"
        )
        
        success = await ticketing_integration.create_ticket(ticket)
        
        assert success is True
        
        # Verify ticket was created
        retrieved_ticket = await ticketing_integration.get_ticket("TKT003")
        assert retrieved_ticket is not None
        assert retrieved_ticket.ticket_id == "TKT003"
        assert retrieved_ticket.customer_id == "CUST001"
    
    @pytest.mark.asyncio
    async def test_get_ticket_success(self, ticketing_integration):
        """Test successful ticket retrieval"""
        ticket = await ticketing_integration.get_ticket("TKT001")
        
        assert ticket is not None
        assert ticket.ticket_id == "TKT001"
        assert ticket.customer_id == "CUST001"
        assert ticket.subject == "Login Issues"
        assert ticket.status == "resolved"
    
    @pytest.mark.asyncio
    async def test_get_ticket_not_found(self, ticketing_integration):
        """Test ticket retrieval when not found"""
        ticket = await ticketing_integration.get_ticket("NONEXISTENT")
        
        assert ticket is None
    
    @pytest.mark.asyncio
    async def test_update_ticket(self, ticketing_integration):
        """Test ticket update"""
        success = await ticketing_integration.update_ticket("TKT002", {
            "status": "in_progress",
            "assigned_agent": "agent_jones"
        })
        
        assert success is True
        
        # Verify update
        ticket = await ticketing_integration.get_ticket("TKT002")
        assert ticket.status == "in_progress"
        assert ticket.assigned_agent == "agent_jones"
    
    @pytest.mark.asyncio
    async def test_get_customer_tickets(self, ticketing_integration):
        """Test retrieving all tickets for a customer"""
        tickets = await ticketing_integration.get_customer_tickets("CUST001")
        
        assert len(tickets) >= 1
        assert all(ticket.customer_id == "CUST001" for ticket in tickets)
    
    @pytest.mark.asyncio
    async def test_assign_ticket(self, ticketing_integration):
        """Test ticket assignment to agent"""
        success = await ticketing_integration.assign_ticket("TKT002", "agent_smith")
        
        assert success is True
        
        # Verify assignment
        ticket = await ticketing_integration.get_ticket("TKT002")
        assert ticket.assigned_agent == "agent_smith"
    
    @pytest.mark.asyncio
    async def test_close_ticket(self, ticketing_integration):
        """Test ticket closure"""
        success = await ticketing_integration.close_ticket("TKT002", "Issue resolved")
        
        assert success is True
        
        # Verify closure
        ticket = await ticketing_integration.get_ticket("TKT002")
        assert ticket.status == "closed"
    
    @pytest.mark.asyncio
    async def test_get_ticket_statistics(self, ticketing_integration):
        """Test ticket statistics retrieval"""
        stats = await ticketing_integration.get_ticket_statistics(days=30)
        
        assert "total_tickets" in stats
        assert "open_tickets" in stats
        assert "resolved_tickets" in stats
        assert "by_priority" in stats
        assert "by_category" in stats
        assert isinstance(stats["total_tickets"], int)
        assert isinstance(stats["by_priority"], dict)
    
    @pytest.mark.asyncio
    async def test_get_agent_workload(self, ticketing_integration):
        """Test agent workload statistics"""
        workload = await ticketing_integration.get_agent_workload("agent_smith")
        
        assert "agent_id" in workload
        assert "total_assigned" in workload
        assert "open_tickets" in workload
        assert workload["agent_id"] == "agent_smith"
        assert isinstance(workload["total_assigned"], int)
    
    @pytest.mark.asyncio
    async def test_escalate_ticket(self, ticketing_integration):
        """Test ticket escalation"""
        success = await ticketing_integration.escalate_ticket("TKT002", "Customer requires urgent attention")
        
        assert success is True
        
        # Verify escalation
        ticket = await ticketing_integration.get_ticket("TKT002")
        assert ticket.priority == "high"


class TestIntegrationScenarios:
    """Integration test scenarios combining CRM and ticketing"""
    
    @pytest.mark.asyncio
    async def test_customer_support_workflow(self):
        """Test complete customer support workflow"""
        crm = CRMIntegration()
        ticketing = TicketingIntegration()
        
        # 1. Retrieve customer information
        customer = await crm.get_customer("CUST001")
        assert customer is not None
        
        # 2. Check if premium customer
        is_premium = await crm.is_premium_customer("CUST001")
        assert is_premium is True
        
        # 3. Create support ticket
        ticket = SupportTicket(
            ticket_id="WORKFLOW001",
            customer_id=customer.customer_id,
            subject="Integration Test",
            description="Testing complete workflow",
            category="Technical Support",
            priority="high" if is_premium else "medium"
        )
        
        ticket_success = await ticketing.create_ticket(ticket)
        assert ticket_success is True
        
        # 4. Assign ticket
        assign_success = await ticketing.assign_ticket("WORKFLOW001", "agent_workflow")
        assert assign_success is True
        
        # 5. Update customer interaction
        update_success = await crm.update_customer(customer.customer_id, {
            "last_interaction": datetime.utcnow().isoformat()
        })
        assert update_success is True
        
        # 6. Close ticket
        close_success = await ticketing.close_ticket("WORKFLOW001", "Workflow test completed")
        assert close_success is True
    
    @pytest.mark.asyncio
    async def test_cross_system_data_consistency(self):
        """Test data consistency across systems"""
        crm = CRMIntegration()
        ticketing = TicketingIntegration()
        
        # Create customer
        customer_data = {
            "name": "Consistency Test",
            "email": "consistency@test.com",
            "subscription_type": "enterprise"
        }
        
        customer = await crm.create_customer(customer_data)
        assert customer is not None
        
        # Create ticket for new customer
        ticket = SupportTicket(
            ticket_id="CONSISTENCY001",
            customer_id=customer.customer_id,
            subject="Consistency Test",
            description="Testing cross-system consistency",
            category="General Support"
        )
        
        ticket_success = await ticketing.create_ticket(ticket)
        assert ticket_success is True
        
        # Verify customer appears in both systems
        crm_customer = await crm.get_customer(customer.customer_id)
        customer_tickets = await ticketing.get_customer_tickets(customer.customer_id)
        
        assert crm_customer.customer_id == customer.customer_id
        assert len(customer_tickets) >= 1
        assert all(t.customer_id == customer.customer_id for t in customer_tickets)


if __name__ == "__main__":
    pytest.main([__file__])
