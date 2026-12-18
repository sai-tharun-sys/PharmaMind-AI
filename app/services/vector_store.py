
import json
import numpy as np
import faiss

from pathlib import Path
from sentence_transformers import SentenceTransformer

from app.database.connection import SessionLocal
from app.models.document_chunk import DocumentChunk


# 1. Define project directories

BASE_DIR = Path(__file__).resolve().parents[2]

VECTOR_STORE_DIR = BASE_DIR / ".data" / "faiss"

FAISS_INDEX_PATH = VECTOR_STORE_DIR / "index.faiss"

MAPPING_PATH = VECTOR_STORE_DIR / "chunk_mapping.json"


# 2. Load embedding model

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

model = SentenceTransformer(MODEL_NAME)


# 3. Build FAISS index

def build_faiss_index():

    db = SessionLocal()

    try:

        chunks = (
            db.query(DocumentChunk)
            .order_by(
                DocumentChunk.document_id,
                DocumentChunk.chunk_index
            )
            .all()
        )

        if not chunks:
            print("No document chunks found.")
            return

        texts = [
            chunk.chunk_text
            for chunk in chunks
        ]

        embeddings = model.encode(
            texts,
            convert_to_numpy=True,
            normalize_embeddings=True
        )

        embeddings = np.asarray(
            embeddings,
            dtype="float32"
        )

        dimension = embeddings.shape[1]

        index = faiss.IndexFlatIP(dimension)

        index.add(embeddings)

        mapping = [
            {
                "chunk_id": chunk.chunk_id,
                "document_id": chunk.document_id
            }
            for chunk in chunks
        ]

        VECTOR_STORE_DIR.mkdir(
            parents=True,
            exist_ok=True
        )

        faiss.write_index(
            index,
            str(FAISS_INDEX_PATH)
        )

        MAPPING_PATH.write_text(
            json.dumps(mapping, indent=4),
            encoding="utf-8"
        )

        print("FAISS index created successfully.")
        print("Total vectors:", index.ntotal)
        print("Vector dimensions:", dimension)

    finally:
        db.close()


# 4. Search similar document chunks

def search_similar_chunks(
    query: str,
    top_k: int = 5,
    document_id: int | None = None
):

    if not FAISS_INDEX_PATH.exists():
        raise FileNotFoundError(
            "FAISS index not found. Build the index first."
        )

    if not MAPPING_PATH.exists():
        raise FileNotFoundError(
            "Chunk mapping file not found."
        )

    index = faiss.read_index(
        str(FAISS_INDEX_PATH)
    )

    mapping = json.loads(
        MAPPING_PATH.read_text(encoding="utf-8")
    )

    if index.ntotal == 0:
        return []

    # Generate query embedding

    query_embedding = model.encode(
        [query],
        convert_to_numpy=True,
        normalize_embeddings=True
    )

    query_embedding = np.asarray(
        query_embedding,
        dtype="float32"
    )

    # Identify FAISS positions belonging to the requested document

    if document_id is not None:

        allowed_positions = [
            position
            for position, item in enumerate(mapping)
            if item["document_id"] == document_id
        ]

    else:

        allowed_positions = list(range(index.ntotal))

    if not allowed_positions:
        return []

    # Reconstruct only the allowed document vectors

    allowed_vectors = np.vstack([
        index.reconstruct(position)
        for position in allowed_positions
    ]).astype("float32")

    # Create a temporary index for the filtered vectors

    filtered_index = faiss.IndexFlatIP(
        index.d
    )

    filtered_index.add(
        allowed_vectors
    )

    search_limit = min(
        top_k,
        filtered_index.ntotal
    )

    scores, positions = filtered_index.search(
        query_embedding,
        search_limit
    )

    # Retrieve matching chunks from PostgreSQL

    db = SessionLocal()

    try:

        results = []

        for score, filtered_position in zip(
            scores[0],
            positions[0]
        ):

            if filtered_position == -1:
                continue

            original_position = allowed_positions[
                filtered_position
            ]

            chunk_info = mapping[
                original_position
            ]

            chunk_id = chunk_info["chunk_id"]

            chunk = (
                db.query(DocumentChunk)
                .filter(
                    DocumentChunk.chunk_id == chunk_id
                )
                .first()
            )

            if chunk is None:
                continue

            results.append({
                "chunk_id": chunk.chunk_id,
                "document_id": chunk.document_id,
                "chunk_index": chunk.chunk_index,
                "similarity_score": float(score),
                "chunk_text": chunk.chunk_text
            })

        return results

    finally:
        db.close()
