from typing import Optional

import chromadb
from langchain_google_genai import GoogleGenerativeAIEmbeddings

from config import CHROMA_COLLECTION_NAME, CHROMA_DB_PATH, EMBEDDING_DIMENSIONS, EMBEDDING_MODEL

_client: Optional[chromadb.PersistentClient] = None
_embeddings: Optional[GoogleGenerativeAIEmbeddings] = None


def get_chroma_client() -> chromadb.PersistentClient:
    global _client
    if _client is None:
        _client = chromadb.PersistentClient(path=CHROMA_DB_PATH)
    return _client


def get_embedding_fn() -> GoogleGenerativeAIEmbeddings:
    global _embeddings
    if _embeddings is None:
        _embeddings = GoogleGenerativeAIEmbeddings(
            model=EMBEDDING_MODEL,
            output_dimensionality=EMBEDDING_DIMENSIONS,
        )
    return _embeddings


def get_or_create_collection() -> chromadb.Collection:
    client = get_chroma_client()
    return client.get_or_create_collection(
        name=CHROMA_COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"},
    )


def add_chunks(chunks: list[str], metadatas: Optional[list[dict]] = None) -> int:
    if not chunks:
        return 0
    collection = get_or_create_collection()
    embed_fn = get_embedding_fn()
    embeddings = embed_fn.embed_documents(chunks)
    ids = [f"chunk_{collection.count() + i}" for i in range(len(chunks))]
    collection.add(
        ids=ids,
        documents=chunks,
        embeddings=embeddings,
        metadatas=metadatas or [{"source": "upload"} for _ in chunks],
    )
    return len(chunks)


def query_chunks(query: str, top_k: int = 5) -> list[dict]:
    collection = get_or_create_collection()
    if collection.count() == 0:
        return []
    embed_fn = get_embedding_fn()
    query_embedding = embed_fn.embed_query(query)
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=min(top_k, collection.count()),
        include=["documents", "distances", "metadatas"],
    )
    output = []
    for i in range(len(results["ids"][0])):
        output.append({
            "id": results["ids"][0][i],
            "text": results["documents"][0][i],
            "distance": results["distances"][0][i],
            "metadata": results["metadatas"][0][i],
        })
    return output


def is_collection_populated() -> bool:
    collection = get_or_create_collection()
    return collection.count() > 0
