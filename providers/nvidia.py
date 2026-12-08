import os

MODELLI_NVIDIA = [
    "meta/llama-3.3-70b-instruct",
    "nvidia/llama-3.3-nemotron-super-49b-v1",
]


def carica_provider():
    chiavi = [k.strip() for k in os.getenv("NVIDIA_KEYS", "").split(",") if k.strip()]
    pool = []
    for idx, key in enumerate(chiavi):
        for mod in MODELLI_NVIDIA:
            nome_mod = mod.split("/")[1]
            pool.append({
                "nome": f"NVIDIA NIM #{idx + 1} ({nome_mod})",
                "base_url": "https://integrate.api.nvidia.com/v1",
                "api_key": key,
                "modello": mod,
            })
    return pool
  
