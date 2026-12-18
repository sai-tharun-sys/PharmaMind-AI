from langgraph.store.postgres import PostgresStore

from app.core.config import DATABASE_URL


# Convert SQLAlchemy URL into a standard PostgreSQL DSN
POSTGRES_DSN = DATABASE_URL.set(
    drivername="postgresql"
).render_as_string(
    hide_password=False
)


# Define a namespace for PharmaMind AI user memories
def get_user_memory_namespace(user_id: str):

    return (
        "pharmamind_ai",
        "users",
        user_id,
        "preferences"
    )


# Save a user's preference
def save_user_preference(
    user_id: str,
    preference_key: str,
    preference_value: dict
):

    namespace = get_user_memory_namespace(user_id)

    with PostgresStore.from_conn_string(
        POSTGRES_DSN
    ) as store:

        # Create memory tables if they do not exist
        store.setup()

        # Save the preference
        store.put(
            namespace,
            preference_key,
            preference_value
        )

        return True


# Retrieve a user's preference
def get_user_preference(
    user_id: str,
    preference_key: str
):

    namespace = get_user_memory_namespace(user_id)

    with PostgresStore.from_conn_string(
        POSTGRES_DSN
    ) as store:

        # Ensure the store schema is initialized
        store.setup()

        # Retrieve saved preference
        memory = store.get(
            namespace,
            preference_key
        )

        if memory is None:
            return None

        return memory.value