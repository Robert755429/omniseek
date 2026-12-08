from . import cerebras, fallback_free, huggingface, nvidia, openrouter


def ottieni_pool_ai():
    pool = []
    pool.extend(openrouter.carica_provider())
    pool.extend(huggingface.carica_provider())
    pool.extend(cerebras.carica_provider())
    pool.extend(nvidia.carica_provider())
    pool.extend(fallback_free.carica_provider())
    return pool
