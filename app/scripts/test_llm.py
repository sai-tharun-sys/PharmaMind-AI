from app.core.llm_client import generate_text


prompt = """
You are PharmaMind AI, a pharmaceutical research
document assistant.

Explain what Retrieval-Augmented Generation (RAG)
means in three simple sentences.
"""


answer = generate_text(prompt)


print("\nPharmaMind AI Response:")
print("-----------------------------")
print(answer)