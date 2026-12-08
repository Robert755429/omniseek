import os
from flask import Flask, render_template, request, jsonify
from openai import OpenAI
from providers import ottieni_pool_ai

app = Flask(__name__)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat():
    dati = request.get_json(silent=True) or {}
    messaggio_utente = (dati.get("messaggio") or "").strip()
    memoria = dati.get("memoria") or {"profilo": "", "cronologia": []}

    if not messaggio_utente:
        return jsonify({"errore": "Scrivi un messaggio prima di inviare."}), 400

    pool_ai = ottieni_pool_ai()
    if not pool_ai:
        return jsonify({
            "errore": "Nessun provider AI disponibile."
        }), 500

    messaggi = [
        {
            "role": "system",
            "content": (
                "Sei OmniSeek, un assistente AI intelligente, utile e diretto.\n"
                f"Istruzioni e contesto sull'utente (dal file memoria): {memoria.get('profilo', 'Nessuna nota specifica.')}\n"
                "Continua il lavoro o la conversazione in modo fluido tenendo conto di tutta la cronologia precedente."
            ),
        }
    ]

    cronologia_valida = [
        {"role": m["role"], "content": m["content"]}
        for m in memoria.get("cronologia", [])[-14:]
        if m.get("role") in ("user", "assistant") and isinstance(m.get("content"), str)
    ]
    messaggi.extend(cronologia_valida)
    messaggi.append({"role": "user", "content": messaggio_utente})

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
                })
        except Exception:
            continue

    return jsonify({
        "errore": "Tutte le API nel pool hanno raggiunto il limite temporaneo."
    }), 429


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
    
