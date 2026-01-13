# Scholar Chat

A Streamlit-based chatbot for searching scholarly papers using Claude AI with tool use capabilities. The chatbot connects to an Elasticsearch backend to perform various paper searches and presents results through a conversational interface.

## Prerequisites

- Python 3.8+
- Docker and Docker Compose
- Anthropic API key

## Setup

1. **Start Elasticsearch**

   ```bash
   docker-compose up -d
   ```

2. **Create virtual environment and install dependencies**

   ```bash
   python -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

3. **Configure environment variables**

   ```bash
   cp .env.example .env
   ```

   Edit `.env` and set your values:
   - `ANTHROPIC_API_KEY`: Your Claude API key (required)
   - `ES_HOST`: Elasticsearch URL (default: `http://localhost:9200`)
   - `ES_INDEX`: Index name (default: `scholarly_works`)

4. **Setup Elasticsearch index with sample data**

   ```bash
   python scripts/setup_index.py
   ```

## Running the Application

```bash
streamlit run app.py
```

The application will be available at `http://localhost:8501`.

## Available Search Features

- **Full-text search**: Search papers by title, abstract, or keywords
- **Author filter**: Find papers by author name
- **Year filter**: Filter by exact year or year range
- **Journal filter**: Search papers by journal name
- **Paper details**: Retrieve specific paper by DOI
