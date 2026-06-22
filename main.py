from fastapi import FastAPI, HTTPException, Query, Response, status
from schemas import WhatsAppWebhookPayload
import os

app = FastAPI()

# Phase 1: Hardcoded verification token (Move to .env later)
VERIFY_TOKEN = os.getenv("WHATSAPP_VERIFY_TOKEN", "my_super_secure_token_123")

@app.get("/webhook")
async def verify_webhook(
    hub_mode: str = Query(..., alias="hub.mode"),
    hub_challenge: int = Query(..., alias="hub.challenge"),
    hub_verify_token: str = Query(..., alias="hub.verify_token")
):
    """
    Handles Meta's webhook verification request.
    """
    if hub_mode == "subscribe" and hub_verify_token == VERIFY_TOKEN:
        # Must return the exact challenge integer as plain text
        return Response(content=str(hub_challenge), media_type="text/plain")
    
    raise HTTPException(status_code=403, detail="Verification token mismatch")


@app.post("/webhook", status_code=status.HTTP_200_OK)
async def receive_whatsapp_message(payload: WhatsAppWebhookPayload):
    """
    Receives real-time messages from both Customers and Workers.
    """
    # Meta requires a fast 200 OK response so they don't retry sending the webhook
    # We safely extract the nested fields
    try:
        for entry in payload.entry:
            for change in entry.changes:
                # Ensure the payload contains actual messages (and isn't just a status update)
                if change.value.messages:
                    for msg in change.value.messages:
                        sender_phone = msg.from_
                        message_body = msg.text.body if msg.text else ""
                        timestamp = msg.timestamp
                        
                        print(f"📥 New Message from {sender_phone}: {message_body} at {timestamp}")
                        
                        # --- PHASE 1 ROUTING LOGIC PLACEHOLDER ---
                        # 1. Query DB: Is this sender_phone a known Worker or a Customer?
                        # 2. If Customer -> Save as new task, trigger WebSocket to Next.js
                        # 3. If Worker & text contains "Done" -> Mark task completed, trigger WebSocket to Next.js
                        
    except Exception as e:
        print(f"Error parsing webhook payload: {e}")
        
    return {"status": "success"}