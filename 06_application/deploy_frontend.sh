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
APP_NAME="financial-agent-ui"

# Retrieve the managed identity
IDENTITY_ID=$(az identity show \
    --name "$IDENTITY_NAME" \
    --resource-group "$RESOURCE_GROUP" \
    --query id \
    -o tsv)

# Retrieve the internal API endpoint
API_FQDN=$(az containerapp show \
    --name financial-agent-api-v3 \
    --resource-group "$RESOURCE_GROUP" \
    --query properties.configuration.ingress.fqdn \
    -o tsv)

CLOUD_API_URL="https://${API_FQDN}"

# Deploy the authenticated frontend
az containerapp create \
    --name "$APP_NAME" \
    --resource-group "$RESOURCE_GROUP" \
    --environment "$ENVIRONMENT" \
    --image "${ACR_NAME}.azurecr.io/financial-ai-ui:v1" \
    --user-assigned "$IDENTITY_ID" \
    --registry-server "${ACR_NAME}.azurecr.io" \
    --registry-identity "$IDENTITY_ID" \
    --ingress internal \
    --target-port 8003 \
    --transport auto \
    --cpu 0.5 \
    --memory 1Gi \
    --min-replicas 1 \
    --max-replicas 1 \
    --secrets \
        "financial-api-token=${FINANCIAL_API_TOKEN}" \
        "chainlit-password=${CHAINLIT_PASSWORD}" \
        "chainlit-auth-secret=${CHAINLIT_AUTH_SECRET}" \
    --env-vars \
        "FINANCIAL_STREAM_API_URL=${CLOUD_API_URL}" \
        "FINANCIAL_API_TOKEN=secretref:financial-api-token" \
        "CHAINLIT_USERNAME=${CHAINLIT_USERNAME}" \
        "CHAINLIT_PASSWORD=secretref:chainlit-password" \
        "CHAINLIT_AUTH_SECRET=secretref:chainlit-auth-secret" \
    --output none

echo "Frontend deployment completed."