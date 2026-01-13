# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

A Streamlit-based chatbot for searching scholarly papers using Claude AI with tool use capabilities. The chatbot connects to an Elasticsearch backend to perform various paper searches and presents results through a conversational interface.

## Commands

### Setup
```bash
# Start Elasticsearch
docker-compose up -d

# Create virtual environment and install dependencies
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Setup Elasticsearch index with sample data
python scripts/setup_index.py
```

### Running the Application
```bash
streamlit run app.py
```

### Environment Configuration
Copy `.env.example` to `.env` and configure:
- `ANTHROPIC_API_KEY`: Required for Claude API access
- `ES_HOST`: Elasticsearch URL (default: http://localhost:9200)
- `ES_INDEX`: Index name (default: scholarly_works)

## Architecture

### Tool Use Pattern
The application implements Claude's tool use (function calling) pattern:
1. `app.py` sends user queries to Claude with `TOOLS_SCHEMA` from `es_tools/tools.py`
2. Claude decides which tool(s) to call based on the query
3. `execute_tool()` routes tool calls to the appropriate search functions
4. Results are returned to Claude for natural language summarization

### Key Components
- **app.py**: Streamlit UI with streaming responses and tool call visualization
- **es_tools/tools.py**: Defines `TOOLS_SCHEMA` (Anthropic tool definitions) and `execute_tool()` dispatcher
- **es_tools/search.py**: Elasticsearch query implementations for each tool
- **es_tools/client.py**: Singleton Elasticsearch client with configuration from environment

### Available Tools
- `search_papers`: Full-text search on title, abstract, keywords
- `filter_by_author`: Papers by author name
- `filter_by_year`: Papers by exact year or year range
- `filter_by_journal`: Papers by journal name
- `get_paper_details`: Retrieve paper by DOI

### Elasticsearch Index Schema
Papers are indexed with: `title` (text), `authors` (keyword), `abstract` (text), `year` (integer), `doi` (keyword), `keywords` (keyword), `journal` (keyword)
