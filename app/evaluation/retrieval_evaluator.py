def calculate_recall(expected_chunks, retrieved_chunks):

    expected = set(expected_chunks)
    retrieved = set(retrieved_chunks)

    if not expected:
        return 0.0

    relevant_retrieved = expected.intersection(retrieved)

    return len(relevant_retrieved) / len(expected)


def calculate_precision(expected_chunks, retrieved_chunks):

    expected = set(expected_chunks)
    retrieved = set(retrieved_chunks)

    if not retrieved:
        return 0.0

    relevant_retrieved = expected.intersection(retrieved)

    return len(relevant_retrieved) / len(retrieved)


def evaluate_retrieval(expected_chunks, retrieved_chunks):

    recall = calculate_recall(
        expected_chunks,
        retrieved_chunks
    )

    precision = calculate_precision(
        expected_chunks,
        retrieved_chunks
    )

    return {
        "expected_chunks": expected_chunks,
        "retrieved_chunks": retrieved_chunks,
        "recall": recall,
        "precision": precision
    }