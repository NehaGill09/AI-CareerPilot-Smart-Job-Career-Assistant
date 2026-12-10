import httpx
from .config import settings

async def generate_text(system_prompt: str, user_prompt: str) -> str | None:
    if not settings.ai_api_key:
        return None
    base = settings.ai_base_url.rstrip("/")
    headers = {"Authorization": f"Bearer {settings.ai_api_key}", "Content-Type": "application/json"}
    payload = {
        "model": settings.ai_model,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        "temperature": 0.4,
    }
    try:
        async with httpx.AsyncClient(timeout=45) as client:
            response = await client.post(f"{base}/chat/completions", headers=headers, json=payload)
            response.raise_for_status()
            data = response.json()
            return data["choices"][0]["message"]["content"].strip()
    except (httpx.HTTPError, KeyError, IndexError, TypeError, ValueError):
        return None
