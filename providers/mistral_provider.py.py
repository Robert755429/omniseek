import os

MODELLI_MISTRAL = [
    "mistral-small-latest",
    "open-mistral-nemo",
]


def carica_provider():
    chiavi = [k.strip() for k in os.getenv("MISTRAL_KEYS", "").split(",") if k.strip()]
    pool = []
    for idx, key in enumerate(chiavi):
        for mod in MODELLI_MISTRAL:
            pool.append({
                "nome": f"Mistral #{idx + 1} ({mod})",
                "base_url": "https://api.mistral.ai/v1",
                "api_key": key,
                "modello": mod,
            })
    return pool
