from typing import Optional
from .client import get_es_client, get_index_name


def _format_results(hits: list) -> list[dict]:
    """Format Elasticsearch hits into clean results."""
    results = []
    for hit in hits:
        source = hit["_source"]
        results.append({
            "title": source.get("title", ""),
            "authors": source.get("authors", []),
            "abstract": source.get("abstract", ""),
            "year": source.get("year"),
            "doi": source.get("doi", ""),
            "keywords": source.get("keywords", []),
            "journal": source.get("journal", ""),
            "score": hit.get("_score"),
        })
    return results


def search_papers(query: str, max_results: int = 10) -> list[dict]:
    """
    Full-text search on title and abstract.

    Args:
        query: Search query string
        max_results: Maximum number of results to return

    Returns:
        List of matching papers
    """
    client = get_es_client()
    index = get_index_name()

    body = {
        "query": {
            "multi_match": {
                "query": query,
                "fields": ["title^2", "abstract", "keywords"],
                "type": "best_fields",
                "fuzziness": "AUTO"
            }
        },
        "size": max_results
    }

    response = client.search(index=index, body=body)
    return _format_results(response["hits"]["hits"])


def filter_by_author(author_name: str, max_results: int = 10) -> list[dict]:
    """
    Filter papers by author name.

    Args:
        author_name: Name of the author to search for
        max_results: Maximum number of results to return

    Returns:
        List of papers by the author
    """
    client = get_es_client()
    index = get_index_name()

    body = {
        "query": {
            "match": {
                "authors": {
                    "query": author_name,
                    "fuzziness": "AUTO"
                }
            }
        },
        "size": max_results
    }

    response = client.search(index=index, body=body)
    return _format_results(response["hits"]["hits"])


def filter_by_year(
    year: Optional[int] = None,
    year_from: Optional[int] = None,
    year_to: Optional[int] = None,
    max_results: int = 10
) -> list[dict]:
    """
    Filter papers by year or year range.

    Args:
        year: Exact year to filter
        year_from: Start year of range (inclusive)
        year_to: End year of range (inclusive)
        max_results: Maximum number of results to return

    Returns:
        List of papers matching the year criteria
    """
    client = get_es_client()
    index = get_index_name()

    if year is not None:
        query = {"term": {"year": year}}
    else:
        range_query = {}
        if year_from is not None:
            range_query["gte"] = year_from
        if year_to is not None:
            range_query["lte"] = year_to
        query = {"range": {"year": range_query}} if range_query else {"match_all": {}}

    body = {
        "query": query,
        "size": max_results,
        "sort": [{"year": "desc"}]
    }

    response = client.search(index=index, body=body)
    return _format_results(response["hits"]["hits"])


def filter_by_journal(journal_name: str, max_results: int = 10) -> list[dict]:
    """
    Filter papers by journal name.

    Args:
        journal_name: Name of the journal
        max_results: Maximum number of results to return

    Returns:
        List of papers from the journal
    """
    client = get_es_client()
    index = get_index_name()

    body = {
        "query": {
            "match": {
                "journal": {
                    "query": journal_name,
                    "fuzziness": "AUTO"
                }
            }
        },
        "size": max_results
    }

    response = client.search(index=index, body=body)
    return _format_results(response["hits"]["hits"])


def get_paper_details(doi: str) -> Optional[dict]:
    """
    Get full details of a paper by DOI.

    Args:
        doi: The DOI of the paper

    Returns:
        Paper details or None if not found
    """
    client = get_es_client()
    index = get_index_name()

    body = {
        "query": {
            "term": {
                "doi": doi
            }
        }
    }

    response = client.search(index=index, body=body)
    hits = response["hits"]["hits"]

    if hits:
        return _format_results(hits)[0]
    return None
