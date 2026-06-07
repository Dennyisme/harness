import os


MOCK_FIX = """def add(a: int, b: int) -> int:
    return a + b
"""


def ask_llm(context: str) -> str:
    """Ask an LLM for corrected code, falling back to mock mode without an API key."""
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return MOCK_FIX

    try:
        from openai import OpenAI
    except ImportError:
        return MOCK_FIX

    client = OpenAI(api_key=api_key)
    response = client.responses.create(
        model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
        input=context,
    )
    corrected_code = response.output_text.strip()
    return corrected_code + "\n"
