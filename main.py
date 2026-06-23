from fastapi import FastAPI, HTTPException, Query, Response, Request, status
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
async def receive_raw_payload(request: Request):
    """
    Receives ANY payload from Meta dynamically and prints the exact JSON structure.
    """
    try:
        # Capture the raw incoming JSON without Pydantic validation
        payload = await request.json()
        
        print("\n📥 ======= [RAW META WEBHOOK PAYLOAD] =======")
        import json
        print(json.dumps(payload, indent=2))
        print("=============================================\n")
        
    except Exception as e:
        print(f"❌ Error reading raw request body: {e}")
        
    return {"status": "success"}