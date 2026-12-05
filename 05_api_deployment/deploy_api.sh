
#!/usr/bin/env bash

set -euo pipefail

# 1. Locate the project root
PROJECT_ROOT="$(cd "$(dirname "$0")/.." && pwd)"

cd "$PROJECT_ROOT"

# 2. Configure Azure resource names
RESOURCE_GROUP="rg-ai-agent-learning"
ENVIRONMENT_NAME="financial-agent-env"
IDENTITY_NAME="financial-agent-identity"
ACR_NAME="financialriskacr"
APP_NAME="financial-agent-api"
MCP_APP_NAME="financial-mcp-server"

# 3. Retrieve the managed identity resource ID
IDENTITY_ID=$(az identity show \
    --name "$IDENTITY_NAME" \
    --resource-group "$RESOURCE_GROUP" \
    --query id \
    --output tsv)

# 4. Retrieve the registry login server
ACR_LOGIN_SERVER=$(az acr show \
    --name "$ACR_NAME" \
    --resource-group "$RESOURCE_GROUP" \
    --query loginServer \
    --output tsv)

IMAGE="$ACR_LOGIN_SERVER/financial-ai-agent:v1"

# 5. Retrieve the internal MCP endpoint
MCP_FQDN=$(az containerapp show \
    --name "$MCP_APP_NAME" \
    --resource-group "$RESOURCE_GROUP" \
    --query properties.configuration.ingress.fqdn \
    --output tsv)

CLOUD_MCP_URL="https://$MCP_FQDN/mcp"

# 6. Load local configuration
set -a
source "$PROJECT_ROOT/.env"
set +a

# 7. Validate required configuration
: "${AZURE_OPENAI_API_KEY:?Missing OpenAI API key}"
: "${AZURE_OPENAI_ENDPOINT:?Missing OpenAI endpoint}"
: "${AZURE_OPENAI_DEPLOYMENT:?Missing LLM deployment}"
: "${MCP_FQDN:?Missing MCP endpoint}"

# 8. Deploy the Financial AI API
az containerapp create \
    --name "$APP_NAME" \
    --resource-group "$RESOURCE_GROUP" \
    --environment "$ENVIRONMENT_NAME" \
    --image "$IMAGE" \
    --user-assigned "$IDENTITY_ID" \
    --registry-server "$ACR_LOGIN_SERVER" \
    --registry-identity "$IDENTITY_ID" \
    --ingress internal \
    --target-port 8001 \
    --transport auto \
    --cpu 0.5 \
    --memory 1.0Gi \
    --min-replicas 1 \
    --max-replicas 1 \
    --secrets \
        "openai-api-key=$AZURE_OPENAI_API_KEY" \
    --env-vars \
        "AZURE_OPENAI_API_KEY=secretref:openai-api-key" \
        "AZURE_OPENAI_ENDPOINT=$AZURE_OPENAI_ENDPOINT" \
        "AZURE_OPENAI_DEPLOYMENT=$AZURE_OPENAI_DEPLOYMENT" \
        "MCP_SERVER_URL=$CLOUD_MCP_URL" \
    --query "{name:name,state:properties.provisioningState,fqdn:properties.configuration.ingress.fqdn}" \
    --output table

echo "Financial AI API deployment command completed."
