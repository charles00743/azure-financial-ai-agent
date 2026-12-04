
import sys
import json
import asyncio
from pathlib import Path

from mcp import Client, StdioServerParameters
from mcp.types import TextContent


# 1. Configure the MCP server path
SERVER_PATH = (
    Path(__file__).resolve().parent
    / "mcp_server_demo.py"
)

# 2. Configure the STDIO server process
server_params = StdioServerParameters(
    command=sys.executable,
    args=[str(SERVER_PATH)]
)


# 3. Display tool execution results
def display_result(result):

    print("Is error:", result.is_error)

    for block in result.content:

        if isinstance(block, TextContent):

            print("Result:", block.text)


# 4. Define the asynchronous client
async def main():

    async with Client(server_params) as client:

        print("Connected to MCP server.")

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

        # Test addition tool
        print("\n--- Addition Tool ---")

        result = await client.call_tool(
            "add",
            {
                "a": 10,
                "b": 20
            }
        )

        display_result(result)

        # Test profit calculation tool
        print("\n--- Profit Calculation ---")

        result = await client.call_tool(
            "calculate_profit",
            {
                "initial_value": 1000,
                "final_value": 1200
            }
        )

        display_result(result)

        # Test return calculation tool
        print("\n--- Return Calculation ---")

        result = await client.call_tool(
            "calculate_return",
            {
                "initial_value": 1000,
                "final_value": 1200
            }
        )

        display_result(result)

        # Test error handling
        print("\n--- Error Handling Test ---")

        result = await client.call_tool(
            "calculate_return",
            {
                "initial_value": 0,
                "final_value": 1200
            }
        )

        display_result(result)

    print("\nMCP connection closed.")


# 5. Run the asynchronous program
if __name__ == "__main__":

    asyncio.run(main())
