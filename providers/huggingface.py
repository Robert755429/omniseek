import os

MODELLI_HF = [
    "meta-llama/Llama-3.3-70B-Instruct",
    "Qwen/Qwen2.5-72B-Instruct",
    "mistralai/Mistral-7B-Instruct-v0.3",
]


def carica_provider():
    chiavi = [k.strip() for k in os.getenv("HF_KEYS", "").split(",") if k.strip()]
    pool = []
    for idx, key in enumerate(chiavi):
        for mod in MODELLI_HF:
            nome_mod = mod.split("/")[1]
            pool.append({
                "nome": f"Hugging Face #{idx + 1} ({nome_mod})",
                "base_url": "https://router.huggingface.co/v1",
                "api_key": key,
                "modello": mod,
            })
    return pool
    
