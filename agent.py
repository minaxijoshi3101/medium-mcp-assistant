
import asyncio
import logging

import ollama
import streamlit as st

from mcp import Client

from client import (
    get_server_parameters,
    convert_tools_for_ollama,
    extract_tool_result
)


# --------------------------------------------------
# Configuration
# --------------------------------------------------

MODEL_NAME = "qwen2.5:7b"
MAX_TOOL_ROUNDS = 4

logger = logging.getLogger(__name__)


# --------------------------------------------------
# Main AI agent function
# --------------------------------------------------

async def run_agent_async(question: str) -> str:
    """
    Connect Qwen with the MCP server,
    execute requested tools and generate an answer.
    """

    messages = [
        {
            "role": "system",
            "content": """
You are a helpful AI assistant for the user's Medium profile.

Your job is to answer questions using information retrieved
from the user's Medium articles.

Rules:
1. Use the available MCP tools when the question requires
   information about the user's published articles.
2. Use search_articles for keyword-based article searches.
3. Use list_articles to list published articles.
4. Use read_article when the user asks for the content
   or summary of a specific article.
5. Never invent article titles, URLs or publication details.
6. If the retrieved content is incomplete, clearly mention it.
7. Base your answers on the actual tool results.
8. Include article URLs whenever available.
9. If no relevant article is found, say so honestly.
"""
        },
        {
            "role": "user",
            "content": question
        }
    ]

    # Start the MCP client and establish a connection
    async with Client(get_server_parameters()) as mcp_client:

        # Discover tools from our MCP server
        mcp_response = await mcp_client.list_tools()

        discovered_tools = mcp_response.tools

        # Convert MCP tools into Ollama function format
        ollama_tools = convert_tools_for_ollama(
            discovered_tools
        )

        available_tool_names = {
            tool.name for tool in discovered_tools
        }

        # Tool-calling loop
        for round_number in range(MAX_TOOL_ROUNDS):

            response = ollama.chat(
                model=MODEL_NAME,
                messages=messages,
                tools=ollama_tools
            )

            assistant_message = response.message

            # If Qwen does not request a tool,
            # return its normal response.
            if not assistant_message.tool_calls:

                return (
                    assistant_message.content
                    or "The model did not generate a response."
                )

            # Add the assistant tool-call message
            # to the conversation history.
            messages.append(assistant_message)

            # Execute each requested MCP tool
            for tool_call in assistant_message.tool_calls:

                tool_name = tool_call.function.name
                arguments = tool_call.function.arguments

                if tool_name not in available_tool_names:
                    tool_result_text = (
                        f"Error: Unknown MCP tool '{tool_name}'."
                    )

                else:
                    try:
                        st.write(
                            f"Executing MCP tool: `{tool_name}`"
                        )

                        result = await mcp_client.call_tool(
                            tool_name,
                            arguments
                        )

                        tool_result_text = extract_tool_result(
                            result
                        )

                    except Exception as exc:
                        logger.exception(
                            "MCP tool execution failed"
                        )

                        tool_result_text = (
                            f"Tool execution failed: {exc}"
                        )

                # Send the MCP result back to Qwen
                messages.append({
                    "role": "tool",
                    "tool_name": tool_name,
                    "content": tool_result_text
                })

        return (
            "I reached the maximum number of tool-calling "
            "rounds. Please try a more specific question."
        )


# --------------------------------------------------
# Synchronous wrapper for Streamlit
# --------------------------------------------------

def ask_question(question: str) -> str:
    """
    Run the asynchronous MCP workflow from Streamlit.
    """

    return asyncio.run(run_agent_async(question))
