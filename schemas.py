from pydantic import BaseModel, Field
from typing import List, Optional


class Profile(BaseModel):
    name: str

class Contact(BaseModel):
    profile: Profile
    wa_id: str

class TextMessage(BaseModel):
    body: str

class Message(BaseModel):
    id: str
    from_: str = Field(..., alias="from")  # 'from' is a reserved keyword in Python
    timestamp: str
    type: str
    text: Optional[TextMessage] = None

class Value(BaseModel):
    messaging_product: str
    contacts: Optional[List[Contact]] = None
    messages: Optional[List[Message]] = None

class Change(BaseModel):
    field: str
    value: Value

class Entry(BaseModel):
    id: str
    changes: List[Change]

class WhatsAppWebhookPayload(BaseModel):
    object: str
    entry: List[Entry]