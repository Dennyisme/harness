import os


MOCK_FIX = """def add(a: int, b: int) -> int:
    return a + b
"""


def ask_llm(context: str) -> str:
    """Ask an LLM for corrected code, falling back to mock mode without an API key."""
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return _mock_response(context)

    try:
        from openai import OpenAI
    except ImportError:
        return _mock_response(context)

    client = OpenAI(api_key=api_key)
    response = client.responses.create(
        model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
        input=context,
    )
    corrected_code = response.output_text.strip()
    return corrected_code + "\n"


def _mock_response(context: str) -> str:
    """Return deterministic fixes so the harness works without an API key."""
    lowered = context.lower()
    if "reverse_string" in lowered or "string_utils" in lowered:
        return """def reverse_string(s):
    return s[::-1]
"""
    if "parse_price" in lowered or "csv_parser" in lowered:
        return """def parse_price(value):
    return float(value)
"""
    if "is_valid_password" in lowered or "password_validator" in lowered:
        return """def is_valid_password(password):
    return len(password) >= 8
"""
    if "total_price" in lowered or "shopping_cart" in lowered:
        return """def total_price(items):
    return sum(item["price"] for item in items)
"""
    return MOCK_FIX
