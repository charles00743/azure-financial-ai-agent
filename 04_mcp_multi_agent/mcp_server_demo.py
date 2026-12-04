
from mcp.server import MCPServer

# 1. Initialize MCP server
mcp = MCPServer("Financial MCP Server")


# 2. Register a simple calculation tool
@mcp.tool()
def add(a: float, b: float) -> float:
    """Add two numbers together."""

    return a + b


# 3. Register a financial calculation tool
@mcp.tool()
def calculate_profit(
    initial_value: float,
    final_value: float
) -> float:
    """Calculate the profit of an investment."""

    return final_value - initial_value


# 4. Register a return calculation tool
@mcp.tool()
def calculate_return(
    initial_value: float,
    final_value: float
) -> float:
    """Calculate the percentage return of an investment."""

    if initial_value <= 0:
        raise ValueError(
            "Initial value must be positive."
        )

    return (
        (final_value - initial_value)
        / initial_value
        * 100
    )


# 5. Start the MCP server
if __name__ == "__main__":

    mcp.run(transport="stdio")
