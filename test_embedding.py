from app.services.embedding_service import generate_embedding

sentence = "Medicines help control high blood pressure."

embedding = generate_embedding(sentence)

print("Embedding:", embedding)

print("Vector dimensions:", len(embedding))