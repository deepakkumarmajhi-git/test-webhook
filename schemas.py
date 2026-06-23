from pydantic import BaseModel, Field
from typing import List, Optional


class Profile(BaseModel):
    name: str

class Contact(BaseModel):
    profile: Profile
    wa_id: str

# --- Existing Message Schemas ---
class TextMessage(BaseModel):
    body: str

class Message(BaseModel):
    id: str
    from_: str = Field(..., alias="from")  # 'from' is a reserved keyword in Python
    timestamp: str
    type: str
    text: Optional[TextMessage] = None

# --- New Group Metadata Schemas ---
class GroupEvent(BaseModel):
    timestamp: str
    group_id: str
    type: str  # e.g., "group_create", "group_participants_add", "group_participants_remove"
    subject: Optional[str] = None
    invite_link: Optional[str] = None

class Value(BaseModel):
    messaging_product: str
    contacts: Optional[List[Contact]] = None
    messages: Optional[List[Message]] = None
    groups: Optional[List[GroupEvent]] = None  # Captures Group lifecycle/participant events

class Change(BaseModel):
    field: str  # Can be "messages", "group_lifecycle_update", "group_participants_update"
    value: Value

class Entry(BaseModel):
    id: str
    changes: List[Change]

class WhatsAppWebhookPayload(BaseModel):
    object: str
    entry: List[Entry]