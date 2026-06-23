from fastapi import FastAPI, HTTPException, Query, Response, status
from schemas import WhatsAppWebhookPayload
import os

app = FastAPI()

VERIFY_TOKEN = os.getenv("VERIFY_TOKEN")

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
        return Response(content=str(hub_challenge), media_type="text/plain")
    
    raise HTTPException(status_code=403, detail="Verification token mismatch")


@app.post("/webhook", status_code=status.HTTP_200_OK)
async def receive_whatsapp_message(payload: WhatsAppWebhookPayload):
    """
    Receives real-time messages and group events from WhatsApp webhook.
    """
    try:
        for entry in payload.entry:
            for change in entry.changes:
                
                # 1. Handle Group Lifecycle & Participant updates
                if change.field in ["group_lifecycle_update", "group_participants_update"]:
                    if change.value.groups:
                        for group_event in change.value.groups:
                            print(f"👥 Group Event Triggered! Group ID: {group_event.group_id} | Type: {group_event.type}")
                            if group_event.subject:
                                print(f"📝 Group Name/Subject: {group_event.subject}")
                                
                            # --- Next.js Dashboard Sync Placeholder ---
                            # Send via WebSocket to Next.js so the Manager sees the new group pop up!

                # 2. Handle Incoming Messages (Standard and Group status updates)
                elif change.field == "messages":
                    if change.value.messages:
                        for msg in change.value.messages:
                            sender_phone = msg.from_
                            message_body = msg.text.body if msg.text else "[Non-text message]"
                            timestamp = msg.timestamp
                            
                            print(f"📥 New Message from {sender_phone}: {message_body} at {timestamp}")
                            
                            # NOTE: If your business number is in a group, group messages 
                            # come through here. You can look at the payload's recipient fields
                            # to see if it belongs to a group id!
                            
                            # --- PHASE 1 ROUTING LOGIC PLACEHOLDER ---
                            # 1. Query DB: Is this sender_phone a known Worker or a Customer?
                            # 2. If Customer -> Save as new task, trigger WebSocket to Next.js
                            # 3. If Worker & text contains "Done" -> Mark task completed, trigger WebSocket to Next.js
                            
    except Exception as e:
        print(f"Error parsing group webhook payload: {e}")
        
    return {"status": "success"}