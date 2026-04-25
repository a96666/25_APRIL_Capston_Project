#!/bin/bash

# Azure AI Foundry Chatbot - Azure Resources Setup

set -e

echo "🔧 Setting up Azure resources for AI Foundry Chatbot..."

# Configuration
RESOURCE_GROUP="ai-foundry-rg"
LOCATION="eastus"
LANGUAGE_SERVICE="ai-language-chatbot"
OPENAI_SERVICE="openai-chatbot"

# Check if Azure CLI is installed and authenticated
if ! command -v az &> /dev/null; then
    echo "❌ Azure CLI is required. Install from: https://docs.microsoft.com/en-us/cli/azure/install-azure-cli"
    exit 1
fi

# Login if not authenticated
if ! az account show &> /dev/null; then
    echo "🔐 Please login to Azure..."
    az login
fi

# Show current subscription
echo "📋 Using Azure subscription:"
az account show --query "{name:name, id:id, tenantId:tenantId}" -o table

# Create resource group
echo "📦 Creating resource group..."
az group create --name $RESOURCE_GROUP --location $LOCATION

# Create Azure AI Language service
echo "🧠 Creating Azure AI Language service..."
az cognitiveservices account create \
  --name $LANGUAGE_SERVICE \
  --resource-group $RESOURCE_GROUP \
  --kind LanguageServices \
  --sku S0 \
  --location $LOCATION \
  --yes

# Get Language service credentials
echo "🔑 Getting Azure AI Language credentials..."
LANGUAGE_ENDPOINT=$(az cognitiveservices account show \
  --name $LANGUAGE_SERVICE \
  --resource-group $RESOURCE_GROUP \
  --query "endpoint" -o tsv)

LANGUAGE_KEY=$(az cognitiveservices account keys list \
  --name $LANGUAGE_SERVICE \
  --resource-group $RESOURCE_GROUP \
  --query "key1" -o tsv)

# Create Azure OpenAI service (optional)
echo "🤖 Creating Azure OpenAI service (optional)..."
az cognitiveservices account create \
  --name $OPENAI_SERVICE \
  --resource-group $RESOURCE_GROUP \
  --kind OpenAI \
  --sku S0 \
  --location $LOCATION \
  --yes || echo "⚠️  OpenAI service creation failed - you may need to request access"

# Get OpenAI credentials (if created)
OPENAI_ENDPOINT=$(az cognitiveservices account show \
  --name $OPENAI_SERVICE \
  --resource-group $RESOURCE_GROUP \
  --query "endpoint" -o tsv 2>/dev/null || echo "")

OPENAI_KEY=$(az cognitiveservices account keys list \
  --name $OPENAI_SERVICE \
  --resource-group $RESOURCE_GROUP \
  --query "key1" -o tsv 2>/dev/null || echo "")

# Update .env file
echo "📝 Updating .env file..."
if [ -f .env ]; then
    # Update existing .env
    sed -i.bak "s|AZURE_AI_LANGUAGE_ENDPOINT=.*|AZURE_AI_LANGUAGE_ENDPOINT=$LANGUAGE_ENDPOINT|" .env
    sed -i.bak "s|AZURE_AI_LANGUAGE_KEY=.*|AZURE_AI_LANGUAGE_KEY=$LANGUAGE_KEY|" .env
    sed -i.bak "s|AZURE_OPENAI_ENDPOINT=.*|AZURE_OPENAI_ENDPOINT=$OPENAI_ENDPOINT|" .env
    sed -i.bak "s|AZURE_OPENAI_KEY=.*|AZURE_OPENAI_KEY=$OPENAI_KEY|" .env
    rm .env.bak
else
    # Create new .env
    cat > .env << EOF
# Azure AI Language Configuration
AZURE_AI_LANGUAGE_ENDPOINT=$LANGUAGE_ENDPOINT
AZURE_AI_LANGUAGE_KEY=$LANGUAGE_KEY
AZURE_AI_LANGUAGE_LOCATION=eastus

# Azure OpenAI Configuration (Optional)
AZURE_OPENAI_ENDPOINT=$OPENAI_ENDPOINT
AZURE_OPENAI_KEY=$OPENAI_KEY
AZURE_OPENAI_API_VERSION=2023-12-01-preview
AZURE_OPENAI_DEPLOYMENT_NAME=gpt-4

# Database Configuration (for production)
DATABASE_URL=postgresql+asyncpg://user:password@localhost:5432/chatbot_db
REDIS_URL=redis://localhost:6379/0

# API Configuration
API_HOST=0.0.0.0
API_PORT=8000
API_DEBUG=true

# Security
SECRET_KEY=your-secret-key-change-this-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Logging
LOG_LEVEL=INFO
LOG_FILE=logs/app.log
EOF
fi

echo ""
echo "🎉 Azure setup complete!"
echo ""
echo "📋 Summary of created resources:"
echo "   Resource Group: $RESOURCE_GROUP"
echo "   Location: $LOCATION"
echo "   Language Service: $LANGUAGE_SERVICE"
echo "   OpenAI Service: $OPENAI_SERVICE"
echo ""
echo "🔑 Your credentials have been added to .env file"
echo ""
echo "🚀 Next steps:"
echo "   1. Review the .env file"
echo "   2. If you created OpenAI service, deploy a model:"
echo "      az cognitiveservices account deployment create \\"
echo "        --name $OPENAI_SERVICE \\"
echo "        --resource-group $RESOURCE_GROUP \\"
echo "        --deployment-name gpt-4 \\"
echo "        --model-name gpt-4 \\"
echo "        --model-format OpenAI"
echo "   3. Start the application: uvicorn src.api.main:app --reload"
echo "   4. Test: curl http://localhost:8000/health"
echo ""
echo "💡 Note: OpenAI model deployment may require approval and can take ~1 hour"
