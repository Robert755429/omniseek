import os

MODELLI_FREE = [
    "meta-llama/llama-3.3-70b-instruct:free",
    "qwen/qwen3-235b-a22b:free",
    "deepseek/deepseek-r1:free",
    "mistralai/mistral-small-3.1-24b-instruct:free",
]


def carica_provider():
    chiavi = [k.strip() for k in os.getenv("OPENROUTER_KEYS", "").split(",") if k.strip()]
    pool = []
    for idx, key in enumerate(chiavi):
        for mod in MODELLI_FREE:
            nome_mod = mod.split("/")[1]
            pool.append({
                "nome": f"OpenRouter #{idx + 1} ({nome_mod})",
                "base_url": "https://openrouter.ai/api/v1",
                "api_key": key,
                "modello": mod,
            })
    return pool
    
