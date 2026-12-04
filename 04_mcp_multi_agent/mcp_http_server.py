
from mcp_server_demo import mcp


# Start MCP server using Streamable HTTP
if __name__ == "__main__":

    mcp.run(
        transport="streamable-http",
        host="127.0.0.1",
        port=8000
    )
