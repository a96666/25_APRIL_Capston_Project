#!/bin/bash

# Azure AI Foundry Chatbot Deployment Script

set -e

# Configuration
RESOURCE_GROUP="ai-foundry-rg"
LOCATION="eastus"
APP_NAME="ai-chatbot"
ACR_NAME="aichatbotacr"

echo "🚀 Deploying Azure AI Foundry Chatbot to Azure..."

# Check if Azure CLI is installed and authenticated
if ! command -v az &> /dev/null; then
    echo "❌ Azure CLI is required but not installed."
    exit 1
fi

# Check if logged in
if ! az account show &> /dev/null; then
    echo "🔐 Please login to Azure..."
    az login
fi

# Create resource group
echo "📦 Creating resource group..."
az group create --name $RESOURCE_GROUP --location $LOCATION --tags "project=ai-chatbot"

# Create Azure Container Registry
echo "🐳 Creating Azure Container Registry..."
az acr create --resource-group $RESOURCE_GROUP --name $ACR_NAME --sku Basic --location $LOCATION

# Build and push Docker image
echo "🔨 Building Docker image..."
docker build -t $ACR_NAME.azurecr.io/$APP_NAME:latest .

echo "📤 Pushing image to ACR..."
az acr login --name $ACR_NAME
docker push $ACR_NAME.azurecr.io/$APP_NAME:latest

# Create Container App Environment
echo "🌐 Creating Container App Environment..."
az containerapp env create \
  --name $APP_NAME-env \
  --resource-group $RESOURCE_GROUP \
  --location $LOCATION

# Deploy Container App
echo "🚀 Deploying Container App..."
az containerapp create \
  --name $APP_NAME \
  --resource-group $RESOURCE_GROUP \
  --environment $APP_NAME-env \
  --image $ACR_NAME.azurecr.io/$APP_NAME:latest \
  --target-port 8000 \
  --ingress external \
  --cpu 0.5 \
  --memory 1.0Gi \
  --min-replicas 1 \
  --max-replicas 10

# Get the app URL
APP_URL=$(az containerapp show --name $APP_NAME --resource-group $RESOURCE_GROUP --query "properties.configuration.ingress.fqdn" -o tsv)

echo ""
echo "🎉 Deployment complete!"
echo ""
echo "🌐 Application URL: https://$APP_URL"
echo "📚 API Documentation: https://$APP_URL/docs"
echo "🏥 Health Check: https://$APP_URL/health"
echo ""
echo "⚠️  Remember to set environment variables in the Azure Portal:"
echo "   - AZURE_AI_LANGUAGE_ENDPOINT"
echo "   - AZURE_AI_LANGUAGE_KEY"
echo "   - DATABASE_URL"
echo "   - SECRET_KEY"
echo ""
echo "🔧 To update the application:"
echo "   1. Make code changes"
echo "   2. Run: docker build -t $ACR_NAME.azurecr.io/$APP_NAME:latest ."
echo "   3. Run: docker push $ACR_NAME.azurecr.io/$APP_NAME:latest"
echo "   4. Run: az containerapp update --name $APP_NAME --resource-group $RESOURCE_GROUP --image $ACR_NAME.azurecr.io/$APP_NAME:latest"
