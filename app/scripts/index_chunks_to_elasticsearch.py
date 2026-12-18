from elasticsearch.helpers import bulk

from app.core.elasticsearch_client import es
from app.database.connection import SessionLocal
from app.models.document_chunk import DocumentChunk


# Elasticsearch index name
INDEX_NAME = "pharmamind_chunks"


def index_chunks():

    # Open PostgreSQL database session
    db = SessionLocal()

    try:

        # Retrieve all chunks from PostgreSQL
        chunks = db.query(DocumentChunk).all()

        print(f"Total chunks found: {len(chunks)}")

        # Prepare chunks for Elasticsearch
        actions = []

        for chunk in chunks:

            action = {
                "_index": INDEX_NAME,

                # Use chunk_id as the Elasticsearch document ID
                "_id": str(chunk.chunk_id),

                "_source": {
                    "chunk_id": chunk.chunk_id,
                    "document_id": chunk.document_id,
                    "chunk_index": chunk.chunk_index,
                    "chunk_text": chunk.chunk_text
                }
            }

            actions.append(action)

        # Send all chunks to Elasticsearch
        if actions:
            success, errors = bulk(es, actions)

            print(f"Successfully indexed: {success}")
            print(f"Indexing errors: {len(errors)}")

        else:
            print("No chunks available for indexing.")

        # Make indexed data immediately searchable
        es.indices.refresh(index=INDEX_NAME)

        print("Elasticsearch indexing completed!")

    except Exception:
        print("Error occurred while indexing chunks.")
        raise

    finally:
        # Close PostgreSQL session
        db.close()


if __name__ == "__main__":
    index_chunks()