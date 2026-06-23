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
    if hub_mode == "subscribe" and hub_verify_token == VERIFY_TOKEN:
        return Response(content=str(hub_challenge), media_type="text/plain")
    raise HTTPException(status_code=403, detail="Verification token mismatch")


@app.post("/webhook", status_code=status.HTTP_200_OK)
async def receive_whatsapp_message(payload: WhatsAppWebhookPayload):
    try:
        for entry in payload.entry:
            for change in entry.changes:
                
                # =======================================================================
                # PATH 1: Parse Meta Group Lifecycle/Participant/Settings Updates
                # =======================================================================
                if change.field in [
                    "group_lifecycle_update", 
                    "group_participants_update", 
                    "group_settings_update", 
                    "group_status_update"
                ]:
                    if change.value.groups:
                        for group_event in change.value.groups:
                            print(f"\n👥 [GROUP EVENT DETECTED]")
                            print(f"   • Event Category: {change.field}")
                            print(f"   • Target Group ID: {group_event.group_id}")
                            print(f"   • Action Type: {group_event.type}")
                            
                            if group_event.subject:
                                print(f"   • Title/Subject: {group_event.subject}")
                            if group_event.added_participants:
                                p_ids = [p.wa_id or p.input for p in group_event.added_participants if p.wa_id or p.input]
                                print(f"   • Added Participants: {p_ids}")
                            if group_event.removed_participants:
                                p_ids = [p.wa_id or p.input for p in group_event.removed_participants if p.wa_id or p.input]
                                print(f"   • Left/Removed: {p_ids}")
                            if group_event.group_subject and group_event.group_subject.update_successful:
                                print(f"   • Updated Title Text: {group_event.group_subject.text}")

                # =======================================================================
                # PATH 2: Parse Inbound Messages (Private & Group Chats) & Read Receipts
                # =======================================================================
                elif change.field == "messages":
                    
                    # 1. Process delivery/read tracking objects inside group channels
                    if change.value.statuses:
                        for status_item in change.value.statuses:
                            if status_item.recipient_type == "group":
                                group_id = status_item.recipient_id
                                actor = status_item.recipient_participant_id or status_item.participant_recipient_id
                                print(f"💬 [GROUP LOGS]: Channel {group_id} | Member {actor} marked message as '{status_item.status}'")

                    # 2. Process active incoming chat messages
                    if change.value.messages:
                        for msg in change.value.messages:
                            sender_phone = msg.from_
                            message_body = msg.text.body if msg.text else "[Non-text payload]"
                            timestamp = msg.timestamp
                            
                            # Check if the message context fields exist to identify group text strings
                            if msg.context and msg.context.from_:
                                print(f"📥 [GROUP CHAT TEXT] Group: {msg.from_} | Sender: {msg.context.from_} | Message: {message_body}")
                            else:
                                print(f"📥 [PRIVATE CHAT TEXT] Sender: {sender_phone} | Message: {message_body} at {timestamp}")
                            
    except Exception as e:
        print(f"❌ Execution Parsing Error: {e}")
        
    return {"status": "success"}