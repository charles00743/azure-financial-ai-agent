
import asyncio
import json

from mcp import Client
from mcp.types import TextContent

# 1. Configure MCP server endpoint
SERVER_URL = "http://127.0.0.1:8000/mcp"


# 2. Connect to the HTTP server
async def main():

    async with Client(SERVER_URL) as client:

        print("Connected to HTTP MCP server.")

        # Discover available tools
        print("\n--- Available Tools ---")

        result = await client.list_tools()

        for tool in result.tools:

            print("\nName:", tool.name)
            print("Description:", tool.description)

            print(
                "Input Schema:",
                json.dumps(
                    tool.input_schema,
                    indent=4
                )
            )

        # Execute a financial calculation
        print("\n--- Calculate Return ---")

        result = await client.call_tool(
            "calculate_return",
            {
                "initial_value": 1000,
                "final_value": 1250
            }
        )

        print("Is error:", result.is_error)

        for block in result.content:

            if isinstance(block, TextContent):

                print("Result:", block.text)

    print("\nMCP connection closed.")


# 3. Run asynchronous client
if __name__ == "__main__":

    asyncio.run(main())
