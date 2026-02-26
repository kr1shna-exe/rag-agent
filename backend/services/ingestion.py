from langchain_experimental.text_splitter import SemanticChunker

from db.sqlite_db import execute_sql_statements
from db.vector_db import add_chunks, get_embedding_fn

TOKEN_OVERLAP = 50


def _estimate_tokens(text: str) -> int:
    return len(text.split())


def _add_overlap(chunks: list[str], overlap_tokens: int = TOKEN_OVERLAP) -> list[str]:
    """Post-process semantically-split chunks to add token overlap at boundaries."""
    if len(chunks) <= 1:
        return chunks

    overlapped = []
    for i, chunk in enumerate(chunks):
        prefix = ""
        suffix = ""
        if i > 0:
            prev_words = chunks[i - 1].split()
            prefix = " ".join(prev_words[-overlap_tokens:]) + " "
        if i < len(chunks) - 1:
            next_words = chunks[i + 1].split()
            suffix = " " + " ".join(next_words[:overlap_tokens])
        overlapped.append(prefix + chunk + suffix)
    return overlapped


def semantic_chunk_documents(documents: list[str]) -> list[str]:
    embed_fn = get_embedding_fn()
    chunker = SemanticChunker(
        embeddings=embed_fn,
        breakpoint_threshold_type="percentile",
    )
    all_chunks: list[str] = []
    for doc in documents:
        raw_chunks = chunker.split_text(doc)
        overlapped = _add_overlap(raw_chunks)
        all_chunks.extend(overlapped)
    return all_chunks


def ingest_sql(statements: list[str]) -> int:
    return execute_sql_statements(statements)


def ingest_documents(documents: list[str]) -> tuple[int, int]:
    chunks = semantic_chunk_documents(documents)
    metadatas = [{"source": "upload", "chunk_index": i} for i in range(len(chunks))]
    added = add_chunks(chunks, metadatas)
    return len(documents), added
