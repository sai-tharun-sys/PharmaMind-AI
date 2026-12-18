from app.core.llm_client import get_llm_client


# Initialize OpenAI client
client = get_llm_client()

# Retrieve models available to this API key
models = client.models.list()

print("\nModels available to your API key:")
print("-----------------------------------")

for model in models:
    if model.id.startswith("gpt-"):
        print(model.id)