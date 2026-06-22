from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import PlainTextResponse
import os
import json
from datetime import datetime

app = FastAPI()

VERIFY_TOKEN = os.getenv("VERIFY_TOKEN")


@app.get("/webhook")
async def verify_webhook(request: Request):
    mode = request.query_params.get("hub.mode")
    challenge = request.query_params.get("hub.challenge")
    token = request.query_params.get("hub.verify_token")

    if mode == "subscribe" and token == VERIFY_TOKEN:
        print("Webhook Verified")
        return PlainTextResponse(challenge)

    raise HTTPException(status_code=403, detail="Invalid verification token")


@app.post("/webhook")
async def webhook(request: Request):
    payload = await request.json()

    print("\n===== WHATSAPP WEBHOOK =====")
    print(datetime.now())
    print(json.dumps(payload, indent=2))

    return {"status": "received"}