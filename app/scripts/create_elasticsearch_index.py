from app.core.elasticsearch_client import es


# Define our Elasticsearch index name
INDEX_NAME = "pharmamind_chunks"


# Define the structure of our index
index_mapping = {
    "properties": {
        "chunk_id": {
            "type": "integer"
        },
        "document_id": {
            "type": "integer"
        },
        "chunk_index": {
            "type": "integer"
        },
        "chunk_text": {
            "type": "text"
        }
    }
}


def create_index():

    # Check whether the index already exists
    if es.indices.exists(index=INDEX_NAME):
        print(f"Index '{INDEX_NAME}' already exists.")
        return

    # Create a new Elasticsearch index
    es.indices.create(
        index=INDEX_NAME,
        mappings=index_mapping
    )

    print(f"Index '{INDEX_NAME}' created successfully!")


if __name__ == "__main__":
    create_index()