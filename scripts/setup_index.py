#!/usr/bin/env python3
"""Script to create and populate the Elasticsearch index with sample data."""

import json
import sys
from pathlib import Path

# Add parent directory to path to import es_tools
sys.path.insert(0, str(Path(__file__).parent.parent))

from elasticsearch import Elasticsearch
from dotenv import load_dotenv
import os

load_dotenv()


def create_index(client: Elasticsearch, index_name: str) -> None:
    """Create the index with proper mapping."""
    mapping = {
        "mappings": {
            "properties": {
                "title": {"type": "text", "analyzer": "standard"},
                "authors": {"type": "keyword"},
                "abstract": {"type": "text", "analyzer": "standard"},
                "year": {"type": "integer"},
                "doi": {"type": "keyword"},
                "keywords": {"type": "keyword"},
                "journal": {"type": "keyword"}
            }
        },
        "settings": {
            "number_of_shards": 1,
            "number_of_replicas": 0
        }
    }

    if client.indices.exists(index=index_name):
        print(f"Index '{index_name}' already exists. Deleting...")
        client.indices.delete(index=index_name)

    client.indices.create(index=index_name, body=mapping)
    print(f"Index '{index_name}' created successfully.")


def load_sample_data(client: Elasticsearch, index_name: str) -> None:
    """Load sample data into the index."""
    data_file = Path(__file__).parent.parent / "data" / "sample_data.json"

    with open(data_file, "r", encoding="utf-8") as f:
        papers = json.load(f)

    for i, paper in enumerate(papers):
        client.index(index=index_name, id=i, document=paper)
        print(f"Indexed: {paper['title'][:50]}...")

    # Refresh index to make documents searchable immediately
    client.indices.refresh(index=index_name)
    print(f"\nSuccessfully indexed {len(papers)} papers.")


def main():
    es_host = os.getenv("ES_HOST", "http://localhost:9200")
    index_name = os.getenv("ES_INDEX", "scholarly_works")

    print(f"Connecting to Elasticsearch at {es_host}...")
    client = Elasticsearch(es_host)

    # Check connection
    if not client.ping():
        print("ERROR: Could not connect to Elasticsearch.")
        print("Make sure Elasticsearch is running: docker-compose up -d")
        sys.exit(1)

    print("Connected successfully!\n")

    create_index(client, index_name)
    load_sample_data(client, index_name)

    print("\nSetup complete! You can now run the chatbot with: streamlit run app.py")


if __name__ == "__main__":
    main()
