import os
from src.loader import load_pdf
from src.chunker import chunk_text
from src.embeddings import store_embeddings, get_collection
from src.rag_pipeline import run_rag_pipeline

DATA_PATH = "data/resume.pdf"


def ingest():
    print("Loading and indexing document...")
    text = load_pdf(DATA_PATH)
    chunks = chunk_text(text)
    store_embeddings(chunks)
    print(f"Indexed {len(chunks)} chunks into ChromaDB.\n")


def already_ingested() -> bool:
    try:
        collection = get_collection()
        return collection.count() > 0
    except Exception:
        return False


def main():
    if not already_ingested():
        ingest()
    else:
        print("ChromaDB already populated. Skipping ingestion.\n")

    print("=" * 50)
    print("  RAG Customer Support Assistant")
    print("  Type 'exit' to quit")
    print("=" * 50 + "\n")

    while True:
        try:
            question = input("You: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nGoodbye!")
            break

        if not question:
            continue

        if question.lower() == "exit":
            print("Goodbye!")
            break

        answer = run_rag_pipeline(question)
        print(f"\nAssistant: {answer}\n")


if __name__ == "__main__":
    main()
