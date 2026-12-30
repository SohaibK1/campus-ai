
from pathlib import Path
import chromadb
from sentence_transformers import SentenceTransformer
from langchain_text_splitters import RecursiveCharacterTextSplitter

from utils import EMBEDDING_MODEL, CHROMA_DIR, COLLECTION_NAME

DATA_DIR = Path("data")


def main():
    print("Loading embedding model...")
    embedder = SentenceTransformer(EMBEDDING_MODEL)

    print("Connecting to ChromaDB...")
    client = chromadb.PersistentClient(path=CHROMA_DIR)

    collection = client.get_or_create_collection(
        name=COLLECTION_NAME
    )

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=700,
        chunk_overlap=120
    )

    ids, docs, metas = [], [], []

    for path in sorted(DATA_DIR.glob("*")):
        if path.suffix.lower() not in {".txt", ".md"}:
            continue

        text = path.read_text(encoding="utf-8")

        for i, chunk in enumerate(splitter.split_text(text)):
            ids.append(f"{path.stem}-{i}")
            docs.append(chunk)
            metas.append({
                "source": path.name,
                "chunk": i
            })

    if not docs:
        print("No .txt or .md documents found in data/.")
        return

    print(f"Generating embeddings for {len(docs)} chunks...")

    embeddings = embedder.encode(
        docs,
        normalize_embeddings=True
    ).tolist()

    print("Storing documents in ChromaDB...")

    for start in range(0, len(docs), 64):
        end = start + 64

        collection.upsert(
            ids=ids[start:end],
            documents=docs[start:end],
            metadatas=metas[start:end],
            embeddings=embeddings[start:end]
        )

    print(
        f"Successfully ingested {len(docs)} chunks "
        f"into {COLLECTION_NAME!r}."
    )


if __name__ == "__main__":
    main()
