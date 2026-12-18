import os

from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI


# 1. Locate project root

BASE_DIR = Path(__file__).resolve().parents[2]


# 2. Load environment variables

load_dotenv(BASE_DIR / ".env")


# 3. Store initialized client

client = None


# 4. Initialize OpenAI client

def get_llm_client():

    global client

    if client is not None:
        return client

    api_key = os.getenv("OPENAI_API_KEY")

    if not api_key:
        raise RuntimeError(
            "OPENAI_API_KEY is missing from the .env file."
        )

    client = OpenAI(
        api_key=api_key
    )

    return client


# 5. Generate text using OpenAI Responses API

def generate_text(prompt: str) -> str:

    if not isinstance(prompt, str) or not prompt.strip():
        raise ValueError(
            "LLM prompt cannot be empty."
        )

    llm = get_llm_client()

    model = os.getenv(
        "OPENAI_MODEL",
        "gpt-6-luna"
    ).strip()

    if not model:
        raise RuntimeError(
            "OPENAI_MODEL is not configured."
        )

    print(f"Using OpenAI model: {model}")

    try:

        response = llm.responses.create(
            model=model,
            input=prompt
        )

        generated_text = response.output_text

        if not isinstance(generated_text, str):
            raise RuntimeError(
                "OpenAI returned an invalid response."
            )

        if not generated_text.strip():
            raise RuntimeError(
                "OpenAI returned an empty response."
            )

        return generated_text.strip()

    except Exception as error:

        print(
            "LLM generation failed:",
            type(error).__name__
        )

        raise