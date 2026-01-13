import os
from elasticsearch import Elasticsearch
from dotenv import load_dotenv

load_dotenv()

_client = None


def get_es_client() -> Elasticsearch:
    """Get or create Elasticsearch client singleton."""
    global _client
    if _client is None:
        es_host = os.getenv("ES_HOST", "http://localhost:9200")
        _client = Elasticsearch(
            es_host,
            verify_certs=False,
            ssl_show_warn=False
        )
    return _client


def get_index_name() -> str:
    """Get the index name from environment."""
    return os.getenv("ES_INDEX", "scholarly_works")
