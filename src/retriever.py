from src.embeddings import get_collection


def retrieve(query: str, n_results: int = 3) -> list[str]:
    collection = get_collection()
    results = collection.query(query_texts=[query], n_results=n_results)
    return results["documents"][0]
