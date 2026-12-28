import os
from fastapi import FastAPI, Request, Response
from fastapi.responses import PlainTextResponse
import httpx

# Importa o agente e a função que limpa a resposta do Gemini
from bot import agente, extrair_texto

app = FastAPI(title="Bot WhatsApp IA")

# Token que você inventa para validar o Webhook na Meta
VERIFY_TOKEN = os.getenv("WHATSAPP_VERIFY_TOKEN", "meu_token_secreto_123")
# Preencheremos essas duas quando configurarmos o app na Meta
WHATSAPP_TOKEN = os.getenv("WHATSAPP_TOKEN", "")
PHONE_NUMBER_ID = os.getenv("WHATSAPP_PHONE_NUMBER_ID", "")


@app.get("/")
def health_check():
    return {"status": "online", "bot": "Bot WhatsApp IA rodando"}


# 1. Rota para a Meta validar que o seu servidor é verdadeiro
@app.get("/webhook")
def verify_webhook(request: Request):
    mode = request.query_params.get("hub.mode")
    token = request.query_params.get("hub.verify_token")
    challenge = request.query_params.get("hub.challenge")

    if mode == "subscribe" and token == VERIFY_TOKEN:
        return PlainTextResponse(content=challenge, status_code=200)
    return Response(content="Token inválido", status_code=403)


# 2. Rota que recebe as mensagens reais do WhatsApp
@app.post("/webhook")
async def receive_message(request: Request):
    body = await request.json()

    try:
        entry = body["entry"][0]["changes"][0]["value"]
        if "messages" not in entry:
            return {"status": "ignorado"}

        mensagem = entry["messages"][0]
        numero_cliente = mensagem["from"]
        texto_cliente = mensagem["text"]["body"]

        # Usa o número do cliente como thread_id para memória separada
        config = {"configurable": {"thread_id": numero_cliente}}
        resultado = agente.invoke(
            {"messages": [("user", texto_cliente)]},
            config=config,
        )
        resposta_bot = extrair_texto(resultado["messages"][-1].content)

        # Envia a resposta de volta para o WhatsApp
        if WHATSAPP_TOKEN and PHONE_NUMBER_ID:
            url = f"https://graph.facebook.com/v21.0/{PHONE_NUMBER_ID}/messages"
            headers = {
                "Authorization": f"Bearer {WHATSAPP_TOKEN}",
                "Content-Type": "application/json",
            }
            payload = {
                "messaging_product": "whatsapp",
                "to": numero_cliente,
                "type": "text",
                "text": {"body": resposta_bot},
            }
            async with httpx.AsyncClient() as client:
                await client.post(url, headers=headers, json=payload)

        return {"status": "ok", "resposta_gerada": resposta_bot}

    except Exception as e:
        print(f"Erro ao processar webhook: {e}")
        return {"status": "erro", "detalhe": str(e)}