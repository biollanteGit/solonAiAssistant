from openai import OpenAI

API_TIMEOUT = 30  # seconds


def create_client(api_key: str, base_url: str) -> OpenAI:
    return OpenAI(api_key=api_key, base_url=base_url, timeout=API_TIMEOUT)
