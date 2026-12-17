
import json
from pathlib import Path

DATA_FILE = Path(__file__).resolve().parents[1] / "data" / "research_data.json"


def search_research(query: str):
    """Search the local research knowledge base."""

    if not isinstance(query, str):
        raise ValueError("Query must be text.")

    query = query.strip()
    if not query:
        raise ValueError("Query cannot be empty.")

    if len(query) > 500:
        raise ValueError("Query cannot exceed 500 characters.")

    with open(DATA_FILE, "r", encoding="utf-8") as file:
        records = json.load(file)

    keywords = query.lower().split()
    results = []

    for record in records:
        searchable_text = (
            record["topic"] + " " + record["content"] + " " + record["type"]
        ).lower()

        if any(keyword in searchable_text for keyword in keywords):
            results.append(record)

    return {
        "query": query,
        "total_results": len(results),
        "results": results,
        "source": "Local research dataset; not live internet research"
    }


