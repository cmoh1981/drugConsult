import os
import httpx


DEFAULT_BASE_URL = "https://clovastudio.stream.ntruss.com/v1/openai"
DEFAULT_MODEL = "HCX-005"


def generate_reply(prompt: str) -> str:
    api_key = os.getenv("CLOVA_STUDIO_API_KEY")
    if not api_key:
        raise RuntimeError("CLOVA_STUDIO_API_KEY is not set")

    base_url = os.getenv("CLOVA_STUDIO_BASE_URL", DEFAULT_BASE_URL).rstrip("/")
    model = os.getenv("CLOVA_MODEL", DEFAULT_MODEL)

    url = f"{base_url}/chat/completions"
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": "너는 약국의 친절한 AI 도우미야."},
            {"role": "user", "content": prompt},
        ],
        "temperature": 0.3,
    }
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }

    with httpx.Client(timeout=15.0) as client:
        res = client.post(url, json=payload, headers=headers)
        res.raise_for_status()
        data = res.json()

    choices = data.get("choices") or []
    if choices:
        message = choices[0].get("message") or {}
        content = message.get("content")
        if content:
            return str(content).strip()

    return ""
