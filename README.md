# Azure AI Foundry - Intelligent Customer Support Chatbot

## 🤖 Scenario
An intelligent customer support chatbot integrated with enterprise systems using Azure AI Foundry.

## 🏗️ Architecture
```
Chatbot → API → Backend Systems
├── Frontend Chatbot UI
├── API Gateway (FastAPI)
├── Azure AI Services (NLP, Language Understanding)
├── CRM Integration Layer
└── Ticketing System Integration
```

## 🚀 Features
- **NLP-based Query Understanding**: Azure AI Language for intent recognition
- **Context-Aware Responses**: Conversation history management
- **CRM Integration**: Customer data retrieval and management
- **Ticketing System**: Automated support ticket creation
- **Scalable Architecture**: Microservices-based design

## 📁 Project Structure
```
├── src/
│   ├── api/                 # FastAPI application
│   ├── services/            # Business logic services
│   ├── models/              # Data models
│   ├── integrations/        # External system integrations
│   └── utils/               # Utility functions
├── tests/                   # Test suite
├── docs/                    # Documentation
├── config/                  # Configuration files
└── scripts/                 # Deployment and utility scripts
```

## 🔧 Setup Instructions
1. Install dependencies: `pip install -r requirements.txt`
2. Set up Azure AI Foundry resources
3. Configure environment variables
4. Run the API: `uvicorn src.api.main:app --reload`

## 📊 API Endpoints
- `POST /chat` - Main chatbot interaction endpoint
- `GET /health` - Health check endpoint
- `GET /customer/{id}` - Retrieve customer information

## 🧪 Testing
Run tests with: `pytest tests/`

## 📈 Evaluation Criteria
- ✅ Architecture design clarity
- ✅ API integration with backend systems
- ✅ Response accuracy & latency
- ✅ Scalability design
