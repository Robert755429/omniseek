import os


def carica_provider():
    chiavi = [k.strip() for k in os.getenv("CEREBRAS_KEYS", "").split(",") if k.strip()]
    return [
        {
            "nome": f"Cerebras #{idx + 1}",
            "base_url": "https://api.cerebras.ai/v1",
            "api_key": key,
            "modello": "llama-3.3-70b",
        }
        for idx, key in enumerate(chiavi)
    ]
  
