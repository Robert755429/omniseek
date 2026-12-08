import os


def carica_provider():
    chiavi = [k.strip() for k in os.getenv("GITHUB_KEYS", "").split(",") if k.strip()]
    return [
        {
            "nome": f"GitHub Models #{idx + 1}",
            "base_url": "https://models.inference.ai.azure.com",
            "api_key": key,
            "modello": "gpt-4o-mini",
        }
        for idx, key in enumerate(chiavi)
    ]
  
