import os
import requests
from flask import Flask, render_template, request, jsonify
from openai import OpenAI

app = Flask(__name__)


def ottieni_pool_ai():
    pool = []

    # 1. Chiavi OpenRouter (separate da virgola nelle variabili d'ambiente)
    chiavi_or = [k.strip() for k in os.getenv("OPENROUTER_KEYS", "").split(",") if k.strip()]
    modelli_or = [
        "meta-llama/llama-3.3-70b-instruct:free",
        "qwen/qwen3-235b-a22b:free",
        "deepseek/deepseek-r1:free",
        "mistralai/mistral-small-3.1-24b-instruct:free",
    ]
    for idx, key in enumerate(chiavi_or):
        for mod in modelli_or:
            nome_mod = mod.split("/")[1]
            pool.append({
                "nome": f"OpenRouter #{idx + 1} ({nome_mod})",
                "base_url": "https://openrouter.ai/api/v1",
                "api_key": key,
                "modello": mod,
            })

    # 2. Chiavi Cerebras (separate da virgola)
    chiavi_cerebras = [k.strip() for k in os.getenv("CEREBRAS_KEYS", "").split(",") if k.strip()]
    for idx, key in enumerate(chiavi_cerebras):
        pool.append({
            "nome": f"Cerebras #{idx + 1}",
            "base_url": "https://api.cerebras.ai/v1",
            "api_key": key,
            "modello": "llama-3.3-70b",
        })

    # 3. Token GitHub Models (separati da virgola)
    chiavi_gh = [k.strip() for k in os.getenv("GITHUB_KEYS", "").split(",") if k.strip()]
    for idx, key in enumerate(chiavi_gh):
        pool.append({
            "nome": f"GitHub Models #{idx + 1}",
            "base_url": "https://models.inference.ai.azure.com",
            "api_key": key,
            "modello": "gpt-4o-mini",
        })

    return pool


def cerca_sul_web(query):
    fonti_strutturate = []

    # Tentativo 1: Chiavi Tavily (separate da virgola)
    chiavi_tavily = [k.strip() for k in os.getenv("TAVILY_KEYS", "").split(",") if k.strip()]
    for key in chiavi_tavily:
        try:
            res = requests.post(
                "https://api.tavily.com/search",
                json={"api_key": key, "query": query, "search_depth": "basic", "max_results": 5},
                timeout=8,
            )
            if res.status_code == 200:
                for r in res.json().get("results", []):
                    fonti_strutturate.append({
                        "titolo": r.get("title", "Fonte web"),
                        "url": r.get("url", ""),
                        "estratto": r.get("content", ""),
                    })
                if fonti_strutturate:
                    return fonti_strutturate
        except Exception:
            continue

    # Tentativo 2: Chiavi Brave Search (separate da virgola)
    chiavi_brave = [k.strip() for k in os.getenv("BRAVE_KEYS", "").split(",") if k.strip()]
    for key in chiavi_brave:
        try:
            res = requests.get(
                "https://api.search.brave.com/res/v1/web/search",
                headers={"Accept": "application/json", "X-Subscription-Token": key},
                params={"q": query, "count": 5},
                timeout=8,
            )
            if res.status_code == 200:
                for r in res.json().get("web", {}).get("results", []):
                    fonti_strutturate.append({
                        "titolo": r.get("title", "Fonte web"),
                        "url": r.get("url", ""),
                        "estratto": r.get("description", ""),
                    })
                if fonti_strutturate:
                    return fonti_strutturate
        except Exception:
            continue

    return fonti_strutturate


def formatta_fonti_per_prompt(fonti):
    if not fonti:
        return "Nessuna fonte web recuperata in tempo reale."
    blocchi = []
    for i, f in enumerate(fonti, start=1):
        blocchi.append(
            f"[{i}] Titolo: {f['titolo']}\nURL: {f['url']}\nEstratto: {f['estratto']}"
        )
    return "\n---\n".join(blocchi)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/cerca", methods=["POST"])
def cerca():
    dati = request.get_json(silent=True) or {}
    domanda = (dati.get("domanda") or "").strip()
    memoria = dati.get("memoria") or {"profilo": "", "cronologia": []}

    if not domanda:
        return jsonify({"errore": "Inserisci una domanda o una parola chiave."}), 400

    fonti_web = cerca_sul_web(domanda)
    contesto_web = formatta_fonti_per_prompt(fonti_web)
    pool_ai = ottieni_pool_ai()

    if not pool_ai:
        return jsonify({
            "errore": "Nessuna API Key configurata nelle variabili d'ambiente di Render."
        }), 500

    messaggi = [
        {
            "role": "system",
            "content": (
                "Sei OmniSeek, un assistente di ricerca web multi-motore.\n"
                f"Profilo utente: {memoria.get('profilo', 'Risposte chiare, accurate e in italiano.')}\n"
                "Usa le fonti web fornite qui sotto per rispondere in italiano. "
                "Cita i riferimenti numerici come [1], [2] quando usi una fonte e non inventare URL.\n\n"
                f"FONTI WEB:\n{contesto_web}"
            ),
        }
    ]

    # Passa gli ultimi 8 messaggi salvati nella memoria condivisa per continuità
    cronologia_valida = [
        {"role": m["role"], "content": m["content"]}
        for m in memoria.get("cronologia", [])[-8:]
        if m.get("role") in ("user", "assistant") and isinstance(m.get("content"), str)
    ]
    messaggi.extend(cronologia_valida)
    messaggi.append({"role": "user", "content": domanda})

    for provider in pool_ai:
        try:
            client = OpenAI(
                base_url=provider["base_url"],
                api_key=provider["api_key"],
            )
            risposta = client.chat.completions.create(
                model=provider["modello"],
                messages=messaggi,
                timeout=25,
            )
            testo = risposta.choices[0].message.content
            if testo:
                return jsonify({
                    "risposta": testo,
                    "provider_usato": provider["nome"],
                    "fonti": fonti_web,
                })
        except Exception:
            continue

    return jsonify({
        "errore": "Tutte le API nel pool hanno raggiunto il limite temporaneo o non sono raggiungibili."
    }), 429


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
  
