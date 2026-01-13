import json
from typing import Any
from . import search

# Tools schema for Anthropic API
TOOLS_SCHEMA = [
    {
        "name": "search_papers",
        "description": "Search for scholarly papers using full-text search on title, abstract, and keywords. Use this when the user wants to find papers about a specific topic.",
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "The search query to find relevant papers"
                },
                "max_results": {
                    "type": "integer",
                    "description": "Maximum number of results to return (default: 10)",
                    "default": 10
                }
            },
            "required": ["query"]
        }
    },
    {
        "name": "filter_by_author",
        "description": "Find papers written by a specific author. Use this when the user asks for papers by a particular researcher.",
        "input_schema": {
            "type": "object",
            "properties": {
                "author_name": {
                    "type": "string",
                    "description": "The name of the author to search for"
                },
                "max_results": {
                    "type": "integer",
                    "description": "Maximum number of results to return (default: 10)",
                    "default": 10
                }
            },
            "required": ["author_name"]
        }
    },
    {
        "name": "filter_by_year",
        "description": "Filter papers by publication year or year range. Use this when the user wants papers from a specific time period.",
        "input_schema": {
            "type": "object",
            "properties": {
                "year": {
                    "type": "integer",
                    "description": "Exact year to filter (use this OR year_from/year_to)"
                },
                "year_from": {
                    "type": "integer",
                    "description": "Start year of range (inclusive)"
                },
                "year_to": {
                    "type": "integer",
                    "description": "End year of range (inclusive)"
                },
                "max_results": {
                    "type": "integer",
                    "description": "Maximum number of results to return (default: 10)",
                    "default": 10
                }
            }
        }
    },
    {
        "name": "filter_by_journal",
        "description": "Find papers published in a specific journal. Use this when the user asks for papers from a particular journal or publication.",
        "input_schema": {
            "type": "object",
            "properties": {
                "journal_name": {
                    "type": "string",
                    "description": "The name of the journal to search for"
                },
                "max_results": {
                    "type": "integer",
                    "description": "Maximum number of results to return (default: 10)",
                    "default": 10
                }
            },
            "required": ["journal_name"]
        }
    },
    {
        "name": "get_paper_details",
        "description": "Get complete details of a specific paper by its DOI. Use this when the user wants more information about a specific paper.",
        "input_schema": {
            "type": "object",
            "properties": {
                "doi": {
                    "type": "string",
                    "description": "The DOI (Digital Object Identifier) of the paper"
                }
            },
            "required": ["doi"]
        }
    }
]


def execute_tool(tool_name: str, tool_input: dict[str, Any]) -> str:
    """
    Execute a tool and return the result as JSON string.

    Args:
        tool_name: Name of the tool to execute
        tool_input: Input parameters for the tool

    Returns:
        JSON string with the tool result
    """
    try:
        if tool_name == "search_papers":
            result = search.search_papers(
                query=tool_input["query"],
                max_results=tool_input.get("max_results", 10)
            )
        elif tool_name == "filter_by_author":
            result = search.filter_by_author(
                author_name=tool_input["author_name"],
                max_results=tool_input.get("max_results", 10)
            )
        elif tool_name == "filter_by_year":
            result = search.filter_by_year(
                year=tool_input.get("year"),
                year_from=tool_input.get("year_from"),
                year_to=tool_input.get("year_to"),
                max_results=tool_input.get("max_results", 10)
            )
        elif tool_name == "filter_by_journal":
            result = search.filter_by_journal(
                journal_name=tool_input["journal_name"],
                max_results=tool_input.get("max_results", 10)
            )
        elif tool_name == "get_paper_details":
            result = search.get_paper_details(doi=tool_input["doi"])
            if result is None:
                result = {"error": "Paper not found with the given DOI"}
        else:
            result = {"error": f"Unknown tool: {tool_name}"}

        return json.dumps(result, ensure_ascii=False, indent=2)

    except Exception as e:
        return json.dumps({"error": str(e)}, ensure_ascii=False)
