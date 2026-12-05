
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
APP_NAME="financial-mcp-server"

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

# 5. Load required configuration from the local .env
set -a
source "$PROJECT_ROOT/.env"
set +a

# 6. Validate required configuration
: "${AZURE_OPENAI_API_KEY:?Missing OpenAI API key}"
: "${AZURE_OPENAI_ENDPOINT:?Missing OpenAI endpoint}"
: "${AZURE_OPENAI_DEPLOYMENT:?Missing LLM deployment}"
: "${AZURE_OPENAI_EMBEDDING_DEPLOYMENT:?Missing embedding deployment}"
: "${AZURE_SEARCH_ENDPOINT:?Missing Search endpoint}"
: "${AZURE_SEARCH_API_KEY:?Missing Search API key}"
: "${AZURE_SEARCH_INDEX_NAME:?Missing Search index name}"

# 7. Deploy the financial MCP server
az containerapp create \
    --name "$APP_NAME" \
    --resource-group "$RESOURCE_GROUP" \
    --environment "$ENVIRONMENT_NAME" \
    --image "$IMAGE" \
    --user-assigned "$IDENTITY_ID" \
    --registry-server "$ACR_LOGIN_SERVER" \
    --registry-identity "$IDENTITY_ID" \
    --ingress internal \
    --target-port 8000 \
    --transport auto \
    --cpu 0.5 \
    --memory 1.0Gi \
    --min-replicas 0 \
    --max-replicas 1 \
    --command "python" \
    --args "05_api_deployment/mcp_server.py" \
    --secrets \
        "openai-api-key=$AZURE_OPENAI_API_KEY" \
        "search-api-key=$AZURE_SEARCH_API_KEY" \
    --env-vars \
        "AZURE_OPENAI_API_KEY=secretref:openai-api-key" \
        "AZURE_SEARCH_API_KEY=secretref:search-api-key" \
        "AZURE_OPENAI_ENDPOINT=$AZURE_OPENAI_ENDPOINT" \
        "AZURE_OPENAI_DEPLOYMENT=$AZURE_OPENAI_DEPLOYMENT" \
        "AZURE_OPENAI_EMBEDDING_DEPLOYMENT=$AZURE_OPENAI_EMBEDDING_DEPLOYMENT" \
        "AZURE_SEARCH_ENDPOINT=$AZURE_SEARCH_ENDPOINT" \
        "AZURE_SEARCH_INDEX_NAME=$AZURE_SEARCH_INDEX_NAME" \
        "MCP_HOST=0.0.0.0" \
        "MCP_PORT=8000" \
    --query "{name:name,state:properties.provisioningState,fqdn:properties.configuration.ingress.fqdn}" \
    --output table

echo "MCP deployment command completed."
