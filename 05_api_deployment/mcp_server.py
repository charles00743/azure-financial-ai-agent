
import os
import sys

from pathlib import Path


# 1. Configure project module path
PROJECT_ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(
    0,
    str(PROJECT_ROOT / "04_mcp_multi_agent")
)


# 2. Reuse the existing financial MCP server
from financial_mcp_server import mcp


# 3. Configure deployment settings
HOST = os.getenv("MCP_HOST", "127.0.0.1")

PORT = int(os.getenv("MCP_PORT", "8000"))


# 4. Start the MCP server
if __name__ == "__main__":

    mcp.run(
        transport="streamable-http",
        host=HOST,
        port=PORT
    )
