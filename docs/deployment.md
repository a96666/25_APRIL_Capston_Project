# Deployment Guide

## 🚀 Azure AI Foundry Chatbot Deployment

### Prerequisites

- **Azure Account**: Active Azure subscription
- **Python 3.8+**: Runtime environment
- **Docker**: (Optional) For containerized deployment
- **Git**: Version control
- **Azure CLI**: For Azure resource management

### Azure Resources Setup

#### 1. Create Azure AI Language Resource

```bash
# Login to Azure
az login

# Create resource group
az group create --name ai-foundry-rg --location eastus

# Create Azure AI Language service
az cognitiveservices account create \
  --name ai-language-chatbot \
  --resource-group ai-foundry-rg \
  --kind LanguageServices \
  --sku S0 \
  --location eastus \
  --yes

# Get keys and endpoint
az cognitiveservices account keys list \
  --name ai-language-chatbot \
  --resource-group ai-foundry-rg

az cognitiveservices account show \
  --name ai-language-chatbot \
  --resource-group ai-foundry-rg \
  --query "endpoint"
```

#### 2. (Optional) Azure OpenAI Setup

```bash
# Create Azure OpenAI resource
az cognitiveservices account create \
  --name openai-chatbot \
  --resource-group ai-foundry-rg \
  --kind OpenAI \
  --sku S0 \
  --location eastus \
  --yes

# Deploy GPT model (requires approval)
az cognitiveservices account deployment create \
  --name openai-chatbot \
  --resource-group ai-foundry-rg \
  --deployment-name gpt-4 \
  --model-name gpt-4 \
  --model-version "0613" \
  --model-format OpenAI \
  --scale-capacity 10 \
  --scale-type Standard
```

#### 3. Database Setup (PostgreSQL)

```bash
# Create PostgreSQL server
az postgres server create \
  --name postgres-chatbot \
  --resource-group ai-foundry-rg \
  --location eastus \
  --admin-user adminuser \
  --admin-password YourStrongPassword123! \
  --sku-name B_Gen5_2

# Create database
az postgres db create \
  --name chatbot_db \
  --server-name postgres-chatbot \
  --resource-group ai-foundry-rg

# Configure firewall (for development)
az postgres server firewall-rule create \
  --name AllowAllIPs \
  --server-name postgres-chatbot \
  --resource-group ai-foundry-rg \
  --start-ip-address 0.0.0.0 \
  --end-ip-address 255.255.255.255
```

#### 4. Redis Cache (for session management)

```bash
# Create Redis cache
az redis create \
  --name redis-chatbot \
  --resource-group ai-foundry-rg \
  --location eastus \
  --sku Basic \
  --vm-size c0 \
  --capacity 0
```

### Local Development Setup

#### 1. Clone and Setup Project

```bash
git clone <repository-url>
cd azure-ai-foundry-chatbot

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

#### 2. Environment Configuration

```bash
# Copy environment template
cp .env.example .env

# Edit .env with your Azure credentials
nano .env
```

Required environment variables:
```env
# Azure AI Language
AZURE_AI_LANGUAGE_ENDPOINT=https://your-resource.cognitiveservices.azure.com/
AZURE_AI_LANGUAGE_KEY=your-language-key
AZURE_AI_LANGUAGE_LOCATION=eastus

# Database
DATABASE_URL=postgresql+asyncpg://adminuser:YourPassword@postgres-chatbot.postgres.database.azure.com:5432/chatbot_db
REDIS_URL=redis://redis-chatbot.redis.cache.windows.net:6380/0

# Security
SECRET_KEY=your-secret-key-here
```

#### 3. Database Migration

```bash
# Install Alembic if not already installed
pip install alembic

# Initialize Alembic (first time only)
alembic init alembic

# Create migration
alembic revision --autogenerate -m "Initial migration"

# Run migration
alembic upgrade head
```

#### 4. Run Locally

```bash
# Start the API server
uvicorn src.api.main:app --reload --host 0.0.0.0 --port 8000

# Or use the script
python -m src.api.main
```

### Docker Deployment

#### 1. Create Dockerfile

```dockerfile
FROM python:3.9-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create logs directory
RUN mkdir -p logs

# Expose port
EXPOSE 8000

# Run the application
CMD ["uvicorn", "src.api.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

#### 2. Build and Run Docker Container

```bash
# Build image
docker build -t azure-ai-chatbot .

# Run container
docker run -d \
  --name chatbot-api \
  -p 8000:8000 \
  --env-file .env \
  azure-ai-chatbot
```

### Azure Container Apps Deployment

#### 1. Create Container App

```bash
# Create container app environment
az containerapp env create \
  --name chatbot-env \
  --resource-group ai-foundry-rg \
  --location eastus

# Create container app
az containerapp create \
  --name chatbot-api \
  --resource-group ai-foundry-rg \
  --environment chatbot-env \
  --image azure-ai-chatbot:latest \
  --target-port 8000 \
  --ingress external \
  --cpu 0.5 \
  --memory 1.0Gi

# Set environment variables
az containerapp update \
  --name chatbot-api \
  --resource-group ai-foundry-rg \
  --set-env-vars \
    AZURE_AI_LANGUAGE_ENDPOINT=$AZURE_AI_LANGUAGE_ENDPOINT \
    AZURE_AI_LANGUAGE_KEY=$AZURE_AI_LANGUAGE_KEY \
    DATABASE_URL=$DATABASE_URL
```

#### 2. Configure Scaling

```bash
# Configure auto-scaling
az containerapp update \
  --name chatbot-api \
  --resource-group ai-foundry-rg \
  --scale-rule-min-replicas 1 \
  --scale-rule-max-replicas 10 \
  --scale-rule-http-concurrency 100
```

### Azure Kubernetes Service (AKS) Deployment

#### 1. Create AKS Cluster

```bash
# Create AKS cluster
az aks create \
  --resource-group ai-foundry-rg \
  --name chatbot-aks \
  --node-count 3 \
  --enable-addons monitoring \
  --attach-acr <your-acr-name> \
  --generate-ssh-keys

# Get credentials
az aks get-credentials --resource-group ai-foundry-rg --name chatbot-aks
```

#### 2. Deploy with Kubernetes Manifests

```yaml
# k8s/deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: chatbot-api
spec:
  replicas: 3
  selector:
    matchLabels:
      app: chatbot-api
  template:
    metadata:
      labels:
        app: chatbot-api
    spec:
      containers:
      - name: chatbot-api
        image: azure-ai-chatbot:latest
        ports:
        - containerPort: 8000
        env:
        - name: AZURE_AI_LANGUAGE_ENDPOINT
          valueFrom:
            secretKeyRef:
              name: chatbot-secrets
              key: azure-endpoint
        - name: AZURE_AI_LANGUAGE_KEY
          valueFrom:
            secretKeyRef:
              name: chatbot-secrets
              key: azure-key
---
apiVersion: v1
kind: Service
metadata:
  name: chatbot-service
spec:
  selector:
    app: chatbot-api
  ports:
  - port: 80
    targetPort: 8000
  type: LoadBalancer
```

```bash
# Apply manifests
kubectl apply -f k8s/
```

### Monitoring and Logging

#### 1. Application Insights

```bash
# Create Application Insights
az monitor app-insights component create \
  --app chatbot-insights \
  --location eastus \
  --resource-group ai-foundry-rg \
  --application-type web
```

#### 2. Log Analytics

```bash
# Create Log Analytics workspace
az monitor log-analytics workspace create \
  --name chatbot-logs \
  --resource-group ai-foundry-rg \
  --location eastus
```

### CI/CD Pipeline (GitHub Actions)

```yaml
# .github/workflows/deploy.yml
name: Deploy to Azure

on:
  push:
    branches: [ main ]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v2
    - name: Set up Python
      uses: actions/setup-python@v2
      with:
        python-version: 3.9
    - name: Install dependencies
      run: |
        pip install -r requirements.txt
    - name: Run tests
      run: |
        pytest tests/

  deploy:
    needs: test
    runs-on: ubuntu-latest
    if: github.ref == 'refs/heads/main'
    steps:
    - uses: actions/checkout@v2
    - name: Build and push Docker image
      uses: docker/build-push-action@v2
      with:
        context: .
        push: true
        tags: ${{ secrets.ACR_NAME }}/azure-ai-chatbot:latest
    - name: Deploy to Azure Container Apps
      run: |
        az containerapp update \
          --name chatbot-api \
          --resource-group ai-foundry-rg \
          --image ${{ secrets.ACR_NAME }}/azure-ai-chatbot:latest
```

### Performance Optimization

#### 1. Caching Strategy

- **Redis**: Session management and frequently accessed data
- **Application Cache**: Customer data and response templates
- **CDN**: Static assets and API responses (where appropriate)

#### 2. Database Optimization

```sql
-- Create indexes for performance
CREATE INDEX idx_chat_sessions_user_id ON chat_sessions(user_id);
CREATE INDEX idx_chat_messages_session_id ON chat_messages(session_id);
CREATE INDEX idx_chat_messages_timestamp ON chat_messages(timestamp);
```

#### 3. Load Balancing

- Use Azure Load Balancer for multiple instances
- Implement health checks for automatic failover
- Configure connection pooling for database

### Security Best Practices

#### 1. Network Security

```bash
# Configure network security groups
az network nsg create \
  --name chatbot-nsg \
  --resource-group ai-foundry-rg \
  --location eastus

# Add rules
az network nsg rule create \
  --nsg-name chatbot-nsg \
  --resource-group ai-foundry-rg \
  --name allow-http \
  --protocol Tcp \
  --direction Inbound \
  --priority 1000 \
  --source-address-prefix '*' \
  --source-port-range '*' \
  --destination-address-prefix '*' \
  --destination-port-range 80 \
  --access Allow
```

#### 2. Secrets Management

```bash
# Use Azure Key Vault
az keyvault create \
  --name chatbot-kv \
  --resource-group ai-foundry-rg \
  --location eastus

# Store secrets
az keyvault secret set \
  --vault-name chatbot-kv \
  --name azure-language-key \
  --value "your-key-here"
```

### Troubleshooting

#### Common Issues

1. **Azure AI Service Connection**
   ```bash
   # Test connectivity
   curl -H "Ocp-Apim-Subscription-Key: YOUR_KEY" \
        "https://YOUR_RESOURCE.cognitiveservices.azure.com/language/analyze-text?api-version=2023-04-01"
   ```

2. **Database Connection**
   ```bash
   # Test PostgreSQL connection
   psql "host=YOUR_SERVER.postgres.database.azure.com dbname=chatbot_db user=adminuser password=YOUR_PASSWORD"
   ```

3. **Redis Connection**
   ```bash
   # Test Redis connection
   redis-cli -h YOUR_SERVER.redis.cache.windows.net -p 6380 -a YOUR_PASSWORD
   ```

#### Health Checks

```bash
# API health check
curl http://localhost:8000/health

# Check logs
docker logs chatbot-api
kubectl logs deployment/chatbot-api
```

### Backup and Recovery

#### 1. Database Backup

```bash
# Create backup
az postgres db backup create \
  --name chatbot_db \
  --server-name postgres-chatbot \
  --resource-group ai-foundry-rg
```

#### 2. Disaster Recovery

- Configure geo-redundant storage
- Implement cross-region replication
- Regular backup testing
- Recovery time objective (RTO) < 1 hour
- Recovery point objective (RPO) < 15 minutes
