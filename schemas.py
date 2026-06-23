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

# --- New: Group Message Status & Participant Context ---
class GroupStatusItem(BaseModel):
    id: str
    status: str  # "sent", "delivered", "read"
    timestamp: str
    recipient_id: str  # This is the unique GROUP_ID (e.g. 120363...)
    recipient_type: str  # Will equal "group"
    recipient_participant_id: Optional[str] = None  # Who read/sent it in the group
    participant_recipient_id: Optional[str] = None  # Alternative Meta alias for delivery

class Value(BaseModel):
    messaging_product: str
    contacts: Optional[List[Contact]] = None
    messages: Optional[List[Message]] = None
    statuses: Optional[List[GroupStatusItem]] = None  # Added to track group tracking logs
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