def carica_provider():
    # Riserva finale senza API key (usata solo se le chiavi configurate vanno in limite)
    return [
        {
            "nome": "Pollinations Fallback (openai)",
            "base_url": "https://text.pollinations.ai/openai",
            "api_key": "free",
            "modello": "openai",
        }
    ]
  
