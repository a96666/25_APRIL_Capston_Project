# API Documentation

## Azure AI Foundry Chatbot API

### Base URL
```
http://localhost:8000
```

### Overview
The Azure AI Foundry Chatbot API provides intelligent customer support capabilities through natural language processing, context-aware responses, and integration with enterprise systems.

## Authentication

### API Key Authentication (Future Enhancement)
```http
Authorization: Bearer YOUR_API_KEY
```

### Rate Limiting
- **Development**: 100 requests per minute
- **Production**: 1000 requests per minute

## Endpoints

### 1. Root Endpoint
```http
GET /
```

**Response:**
```json
{
  "message": "Azure AI Foundry Chatbot API",
  "version": "1.0.0",
  "timestamp": "2023-12-01T10:00:00.000Z"
}
```

### 2. Health Check
```http
GET /health
```

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2023-12-01T10:00:00.000Z",
  "services": {
    "api": "healthy",
    "nlp_service": "healthy",
    "crm_integration": "healthy",
    "ticketing_integration": "healthy"
  },
  "response_time_ms": 15.5,
  "database_connected": true,
  "redis_connected": true,
  "azure_ai_connected": true
}
```

### 3. Chat Endpoint
```http
POST /chat
```

**Request Body:**
```json
{
  "message": "Hello, I need help with my order",
  "session_id": "optional-existing-session-id",
  "user_id": "optional-user-id",
  "context": {
    "previous_intent": "greeting",
    "customer_tier": "premium"
  }
}
```

**Response:**
```json
{
  "response": "I'd be happy to help you with your order! Could you please provide your order number?",
  "session_id": "new-session-123",
  "message_id": "msg-456",
  "intent": "order_status",
  "confidence": 0.85,
  "suggestions": [
    "Provide order number",
    "Track existing order",
    "Contact support"
  ],
  "requires_human_agent": false,
  "ticket_created": null
}
```

**Request Schema:**
| Field | Type | Required | Description |
|-------|------|----------|-------------|
| message | string | Yes | User message (1-1000 characters) |
| session_id | string | No | Existing chat session ID |
| user_id | string | No | User identifier |
| context | object | No | Additional context data |

**Response Schema:**
| Field | Type | Description |
|-------|------|-------------|
| response | string | Bot response message |
| session_id | string | Chat session ID |
| message_id | string | Unique message identifier |
| intent | string | Detected intent type |
| confidence | float | Intent confidence score (0-1) |
| suggestions | array | Suggested follow-up actions |
| requires_human_agent | boolean | If human intervention needed |
| ticket_created | string | Ticket ID if created |

### 4. Customer Information
```http
GET /customer/{customer_id}
```

**Response:**
```json
{
  "customer_id": "CUST001",
  "name": "John Smith",
  "email": "john.smith@example.com",
  "phone": "+1-555-0123",
  "account_status": "active",
  "subscription_type": "professional",
  "last_order_date": "2023-11-15T10:30:00.000Z",
  "support_tier": "premium",
  "preferences": {
    "language": "en",
    "timezone": "EST",
    "notifications": "email"
  }
}
```

### 5. Session Information
```http
GET /session/{session_id}
```

**Response:**
```json
{
  "session_id": "session-123",
  "user_id": "user-456",
  "started_at": "2023-12-01T09:00:00.000Z",
  "last_activity": "2023-12-01T10:00:00.000Z",
  "message_count": 8,
  "is_active": true,
  "context": {
    "customer_tier": "premium",
    "previous_intent": "order_status"
  },
  "customer_info": {
    "customer_id": "CUST001",
    "name": "John Smith"
  }
}
```

## Intent Types

| Intent | Description | Example |
|--------|-------------|---------|
| greeting | User greeting | "Hello", "Hi there" |
| product_inquiry | Product information | "What do you offer?" |
| order_status | Order tracking | "Where is my order?" |
| billing_inquiry | Billing questions | "How much does it cost?" |
| technical_support | Technical issues | "I can't log in" |
| support_request | General support | "I need help" |
| feedback | User feedback | "Great service!" |
| unknown | Unrecognized intent | Complex or unclear requests |

## Sentiment Analysis

| Sentiment | Description | Response Strategy |
|-----------|-------------|-------------------|
| positive | Happy/satisfied | Reinforce, upsell opportunities |
| neutral | Informational | Direct, helpful responses |
| negative | Frustrated/angry | Empathy, quick escalation |
| mixed | Mixed emotions | Balanced approach |

## Error Responses

### 400 Bad Request
```json
{
  "detail": "Invalid request format"
}
```

### 401 Unauthorized
```json
{
  "detail": "Authentication required"
}
```

### 404 Not Found
```json
{
  "detail": "Resource not found"
}
```

### 422 Validation Error
```json
{
  "detail": [
    {
      "loc": ["body", "message"],
      "msg": "field required",
      "type": "value_error.missing"
    }
  ]
}
```

### 500 Internal Server Error
```json
{
  "detail": "Internal server error"
}
```

### 503 Service Unavailable
```json
{
  "detail": "Service temporarily unavailable"
}
```

## Usage Examples

### Basic Chat Conversation
```bash
# Start conversation
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Hello, I need help"
  }'

# Continue conversation
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Where is my order ORD123456?",
    "session_id": "session-from-first-response"
  }'
```

### Customer Information Lookup
```bash
curl -X GET http://localhost:8000/customer/CUST001
```

### Session History
```bash
curl -X GET http://localhost:8000/session/session-123
```

## SDK Examples

### Python
```python
import requests

# Start chat
response = requests.post(
    "http://localhost:8000/chat",
    json={"message": "Hello, I need help with my order"}
)

data = response.json()
session_id = data["session_id"]

# Continue conversation
response = requests.post(
    "http://localhost:8000/chat",
    json={
        "message": "What's the status of order ORD123?",
        "session_id": session_id
    }
)
```

### JavaScript
```javascript
// Start chat
const response = await fetch('http://localhost:8000/chat', {
  method: 'POST',
  headers: {'Content-Type': 'application/json'},
  body: JSON.stringify({message: 'Hello, I need help'})
});

const data = await response.json();
const sessionId = data.session_id;

// Continue conversation
const followUp = await fetch('http://localhost:8000/chat', {
  method: 'POST',
  headers: {'Content-Type': 'application/json'},
  body: JSON.stringify({
    message: 'Track order ORD123',
    session_id: sessionId
  })
});
```

## Rate Limiting Headers

When rate limits are applied, the following headers are included:

```http
X-RateLimit-Limit: 1000
X-RateLimit-Remaining: 999
X-RateLimit-Reset: 1638360000
```

## WebSocket Support (Future)

Real-time chat via WebSocket:

```javascript
const ws = new WebSocket('ws://localhost:8000/ws/chat');

ws.onopen = function() {
  ws.send(JSON.stringify({
    type: 'message',
    data: {message: 'Hello, I need help'}
  }));
};

ws.onmessage = function(event) {
  const response = JSON.parse(event.data);
  console.log(response.response);
};
```

## Monitoring and Analytics

### Performance Metrics
- Response time tracking
- Intent accuracy monitoring
- Sentiment analysis trends
- User satisfaction scores

### Available Endpoints
```http
GET /metrics/health
GET /metrics/performance
GET /analytics/intents
GET /analytics/sentiment
```

## Integration Examples

### Webhook Integration
```json
{
  "webhook_url": "https://your-system.com/webhook",
  "events": ["message_received", "ticket_created", "escalation"],
  "auth_token": "your-webhook-token"
}
```

### Third-party CRM Integration
```json
{
  "crm_provider": "salesforce",
  "api_endpoint": "https://your-org.salesforce.com",
  "auth_method": "oauth2",
  "field_mappings": {
    "customer_id": "Account.Id",
    "email": "Contact.Email"
  }
}
```

## Testing

### Health Check
```bash
curl -f http://localhost:8000/health
```

### Load Testing
```bash
# Using Apache Bench
ab -n 1000 -c 10 http://localhost:8000/health

# Using curl for simple load test
for i in {1..100}; do
  curl -s http://localhost:8000/health > /dev/null
done
```

## Troubleshooting

### Common Issues

1. **Service Unavailable**
   - Check Azure AI services configuration
   - Verify API keys and endpoints
   - Check network connectivity

2. **Slow Response Times**
   - Monitor database performance
   - Check Redis connection
   - Review NLP processing time

3. **Incorrect Intent Detection**
   - Review training data
   - Check message preprocessing
   - Adjust confidence thresholds

### Debug Mode
Enable debug logging:
```bash
export LOG_LEVEL=DEBUG
uvicorn src.api.main:app --reload
```

## Version History

| Version | Date | Changes |
|---------|------|---------|
| 1.0.0 | 2023-12-01 | Initial release |
| 1.1.0 | Planned | WebSocket support |
| 1.2.0 | Planned | Advanced analytics |
| 2.0.0 | Planned | Multi-language support |
