
import sys
from pathlib import Path

from mcp import Client, StdioServerParameters


# --------------------------------------------------
# MCP server configuration
# --------------------------------------------------

PROJECT_DIR = Path(__file__).resolve().parent
SERVER_FILE = PROJECT_DIR / "server.py"


def get_server_parameters() -> StdioServerParameters:
    """
    Configure how the MCP client launches the server.
    """

    return StdioServerParameters(
        command=sys.executable,
        args=[str(SERVER_FILE)]
    )


# --------------------------------------------------
# Convert MCP tool definitions to Ollama format
# --------------------------------------------------

def convert_tools_for_ollama(mcp_tools) -> list[dict]:
    """
    Convert tools discovered through MCP into
    the function-calling format expected by Ollama.
    """

    ollama_tools = []

    for tool in mcp_tools:

        # MCP SDK models expose their JSON schema.
        tool_data = tool.model_dump(by_alias=True)

        ollama_tools.append({
            "type": "function",
            "function": {
                "name": tool.name,
                "description": tool.description or "",
                "parameters": tool_data.get(
                    "inputSchema",
                    {
                        "type": "object",
                        "properties": {}
                    }
                )
            }
        })

    return ollama_tools


# --------------------------------------------------
# Extract text from MCP tool result
# --------------------------------------------------

def extract_tool_result(result) -> str:
    """
    Convert MCP tool results into readable text.
    """

    if result.is_error:
        return "MCP tool execution failed."

    if result.structured_content:
        return str(result.structured_content)

    text_parts = []

    for item in result.content or []:
        if hasattr(item, "text"):
            text_parts.append(item.text)

    return "\n".join(text_parts) if text_parts else "No result returned."