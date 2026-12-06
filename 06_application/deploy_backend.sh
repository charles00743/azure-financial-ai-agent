#!/usr/bin/env bash

set -euo pipefail

# Load project environment
cd "$(dirname "$0")/.."

set -a
source .env
set +a

# Configure Azure resources
RESOURCE_GROUP="rg-ai-agent-learning"
ENVIRONMENT="financial-agent-env"
ACR_NAME="financialriskacr"
IDENTITY_NAME="financial-agent-identity"
APP_NAME="financial-agent-api-v3"

# Retrieve the managed identity
IDENTITY_ID=$(az identity show \
    --name "$IDENTITY_NAME" \
    --resource-group "$RESOURCE_GROUP" \
    --query id \
    -o tsv)

# Retrieve the existing MCP endpoint
MCP_FQDN=$(az containerapp show \
    --name financial-mcp-server \
    --resource-group "$RESOURCE_GROUP" \
    --query properties.configuration.ingress.fqdn \
    -o tsv)

CLOUD_MCP_URL="https://${MCP_FQDN}/mcp"

# Deploy the backend
az containerapp create \
    --name "$APP_NAME" \
    --resource-group "$RESOURCE_GROUP" \
    --environment "$ENVIRONMENT" \
    --image "${ACR_NAME}.azurecr.io/financial-ai-agent:v3" \
    --user-assigned "$IDENTITY_ID" \
    --registry-server "${ACR_NAME}.azurecr.io" \
    --registry-identity "$IDENTITY_ID" \
    --ingress internal \
    --target-port 8004 \
    --transport auto \
    --cpu 0.5 \
    --memory 1Gi \
    --min-replicas 1 \
    --max-replicas 1 \
    --secrets \
        "openai-api-key=${AZURE_OPENAI_API_KEY}" \
        "financial-api-token=${FINANCIAL_API_TOKEN}" \
    --env-vars \
        "AZURE_OPENAI_API_KEY=secretref:openai-api-key" \
        "AZURE_OPENAI_ENDPOINT=${AZURE_OPENAI_ENDPOINT}" \
        "AZURE_OPENAI_DEPLOYMENT=${AZURE_OPENAI_DEPLOYMENT}" \
        "MCP_SERVER_URL=${CLOUD_MCP_URL}" \
        "FINANCIAL_API_TOKEN=secretref:financial-api-token" \
    --output none

echo "Backend deployment completed."