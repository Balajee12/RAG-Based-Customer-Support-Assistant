import chromadb
from chromadb.utils.embedding_functions import SentenceTransformerEmbeddingFunction

CHROMA_PATH = "chroma_db"
COLLECTION_NAME = "rag_docs"

embedding_fn = SentenceTransformerEmbeddingFunction(model_name="all-MiniLM-L6-v2")


def get_client():
    return chromadb.PersistentClient(path=CHROMA_PATH)


def get_collection():
    client = get_client()
    return client.get_or_create_collection(name=COLLECTION_NAME, embedding_function=embedding_fn)


def reset_collection() -> None:
    client = get_client()
    try:
        client.delete_collection(name=COLLECTION_NAME)
    except Exception:
        pass
    client.get_or_create_collection(name=COLLECTION_NAME, embedding_function=embedding_fn)


def store_embeddings(chunks: list[str]) -> None:
    collection = get_collection()
    existing = collection.count()
    ids = [str(existing + i) for i in range(len(chunks))]
    collection.add(documents=chunks, ids=ids)
