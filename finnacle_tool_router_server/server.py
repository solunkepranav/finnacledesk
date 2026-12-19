"""Tool router MCP server - helps agents find the right tools through semantic search."""

import asyncio
import json
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

# Tool catalog: name -> (description, schema)
TOOL_CATALOG = {
    "search_handbook": {
        "description": "Search company handbook and policies for finance rules, expense policies, and procedures",
        "keywords": ["handbook", "policy", "policies", "rule", "rules", "finance", "procedure", "guideline", "limit", "meal", "travel", "expense policy"],
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "The search query to find relevant handbook passages"
                }
            },
            "required": ["query"]
        }
    },
    "get_my_expense_claims": {
        "description": "Get the employee's expense claims with status, amounts, and submission dates",
        "keywords": ["claims", "expense", "expenses", "my claims", "reimbursement", "submitted", "pending", "status", "claim"],
        "input_schema": {
            "type": "object",
            "properties": {},
            "required": []
        }
    }
}


def score_tool(tool_name: str, tool_info: dict, query: str) -> float:
    """Score how well a tool matches the query.
    
    Scoring:
    - Exact tool name match: 1.0
    - Partial tool name match: 0.7
    - Keyword in description: 0.5
    - Multiple keyword matches: add 0.1 per extra match (up to 1.0 total)
    """
    query_lower = query.lower()
    tool_name_lower = tool_name.lower()
    description_lower = tool_info["description"].lower()
    
    # Exact name match
    if query_lower == tool_name_lower or query_lower == tool_name_lower.replace("_", " "):
        return 1.0
    
    # Partial name match
    if query_lower in tool_name_lower or tool_name_lower in query_lower:
        return 0.7
    
    # Keyword matching
    score = 0.0
    matched_keywords = 0
    
    for keyword in tool_info["keywords"]:
        if keyword in query_lower or query_lower in keyword:
            matched_keywords += 1
            if matched_keywords == 1:
                score = 0.5
            else:
                score = min(1.0, score + 0.1)
    
    # Check if query words appear in description
    query_words = query_lower.split()
    for word in query_words:
        if len(word) > 3 and word in description_lower:
            score = max(score, 0.3)
    
    return score


app = Server("finnacle-tool-router")


@app.list_tools()
async def list_tools() -> list[Tool]:
    """List available tools in the router."""
    return [
        Tool(
            name="search_tools",
            description="Search for relevant tools based on a natural language query. Returns scored and ranked tools.",
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Natural language description of what you want to do"
                    },
                    "context": {
                        "type": "object",
                        "description": "Optional context like asker_id"
                    }
                },
                "required": ["query"]
            }
        ),
        Tool(
            name="get_tool_schema",
            description="Get the full schema for a specific tool by name",
            inputSchema={
                "type": "object",
                "properties": {
                    "tool_name": {
                        "type": "string",
                        "description": "Name of the tool to get schema for"
                    }
                },
                "required": ["tool_name"]
            }
        )
    ]


@app.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    """Handle tool calls."""
    
    if name == "search_tools":
        query = arguments.get("query", "")
        context = arguments.get("context", {})
        
        # Score each tool
        scored_tools = []
        for tool_name, tool_info in TOOL_CATALOG.items():
            score = score_tool(tool_name, tool_info, query)
            if score > 0:  # Only return tools with some relevance
                scored_tools.append({
                    "name": tool_name,
                    "description": tool_info["description"],
                    "input_schema": tool_info["input_schema"],
                    "score": round(score, 2)
                })
        
        # Sort by score descending and take top 3
        scored_tools.sort(key=lambda x: x["score"], reverse=True)
        result = scored_tools[:3]
        
        return [TextContent(type="text", text=json.dumps(result, indent=2))]
    
    elif name == "get_tool_schema":
        tool_name = arguments.get("tool_name", "")
        
        if tool_name in TOOL_CATALOG:
            tool_info = TOOL_CATALOG[tool_name]
            result = {
                "name": tool_name,
                "description": tool_info["description"],
                "input_schema": tool_info["input_schema"]
            }
            return [TextContent(type="text", text=json.dumps(result, indent=2))]
        else:
            return [TextContent(type="text", text=json.dumps({
                "error": f"Tool '{tool_name}' not found in catalog"
            }))]
    
    else:
        return [TextContent(type="text", text=json.dumps({
            "error": f"Unknown tool: {name}"
        }))]


def main():
    """Run the MCP server."""
    asyncio.run(stdio_server(app))


if __name__ == "__main__":
    main()
