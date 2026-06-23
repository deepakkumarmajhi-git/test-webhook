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
    try:
        for entry in payload.entry:
            for change in entry.changes:
                
                # =======================================================================
                # PATH 1: Handle ALL Group Metadata Actions (Lifecycle, Members, Settings)
                # =======================================================================
                if change.field in [
                    "group_lifecycle_update", 
                    "group_participants_update", 
                    "group_settings_update", 
                    "group_status_update"
                ]:
                    if change.value.groups:
                        for group_event in change.value.groups:
                            print(f"\n [GROUP EVENT DETECTED]")
                            print(f"   • Field Event Category: {change.field}")
                            print(f"   • Target Group ID: {group_event.group_id}")
                            print(f"   • Action Type: {group_event.type}")
                            
                            # Log Contextual Details depending on exact Meta event variant
                            if group_event.subject:
                                print(f"   • New Title/Subject Created: {group_event.subject}")
                            if group_event.invite_link:
                                print(f"   • Generated Invite URL: {group_event.invite_link}")
                            if group_event.added_participants:
                                p_ids = [p.wa_id or p.input for p in group_event.added_participants]
                                print(f"   • Added Participants: {p_ids}")
                            if group_event.removed_participants:
                                p_ids = [p.wa_id or p.input for p in group_event.removed_participants]
                                print(f"   • Removed Participants / Left: {p_ids}")
                            if group_event.group_subject and group_event.group_subject.update_successful:
                                print(f"   • Updated Subject Title Text: {group_event.group_subject.text}")
                                
                            # --- Next.js Real-time Dashboard Sync Point ---
                            # Broadcast this parsed group_event dictionary out over WebSockets here!

                # =======================================================================
                # PATH 2: Handle Messaging Core Elements (Private Threads & Inbound Texts)
                # =======================================================================
                elif change.field == "messages":
                    
                    # Log internal group read/delivery receipts
                    if change.value.statuses:
                        for status_item in change.value.statuses:
                            if status_item.recipient_type == "group":
                                group_id = status_item.recipient_id
                                actor = status_item.recipient_participant_id or status_item.participant_recipient_id
                                print(f"[GROUP LOGS]: Chat Channel {group_id} | Account {actor} marked message as '{status_item.status}'")

                    # Log standard inbound message content
                    if change.value.messages:
                        for msg in change.value.messages:
                            sender_phone = msg.from_
                            message_body = msg.text.body if msg.text else "[Non-text payload]"
                            timestamp = msg.timestamp
                            
                            # Look inside the metadata block to verify if this string text was typed within a group thread
                            if msg.context and msg.context.from_:
                                print(f"[GROUP CHAT TEXT] Channel context ID: {msg.from_} | Sender: {msg.context.from_} | Message: {message_body}")
                            else:
                                print(f"[PRIVATE CHAT TEXT] Direct Account: {sender_phone} | Message: {message_body} at {timestamp}")
                            
                            # --- Task Dashboard Assignment Engine ---
                            # Match sender phone numbers with team status flags here!
                            
    except Exception as e:
        print(f"Error compiling webhook group schemas: {e}")
        
    return {"status": "success"}