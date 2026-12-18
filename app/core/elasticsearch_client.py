import os

from elasticsearch import Elasticsearch


ELASTICSEARCH_URL = os.getenv(
    "ELASTICSEARCH_URL",
    "http://localhost:9200"
)

es = Elasticsearch(
    ELASTICSEARCH_URL,
    request_timeout=30
)


def check_elasticsearch_connection():

    try:

        if es.ping():

            print("Elasticsearch connected successfully!")

            return True

        print("Elasticsearch connection failed!")

        return False

    except Exception as error:

        print(
            f"Elasticsearch connection error: {error}"
        )

        return False