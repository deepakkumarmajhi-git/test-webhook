from pydantic import BaseModel, Field
from typing import List, Optional

# ==========================================
# 1. Private & Group Chat Message Schemas
# ==========================================
class Profile(BaseModel):
    name: str

class Contact(BaseModel):
    profile: Profile
    wa_id: str

class TextMessage(BaseModel):
    body: str

# Context layer to extract Group ID when a message arrives INSIDE a group chat
class MessageContext(BaseModel):
    from_: Optional[str] = Field(None, alias="from")
    id: Optional[str] = None

class Message(BaseModel):
    id: str
    from_: str = Field(..., alias="from")
    timestamp: str
    type: str
    text: Optional[TextMessage] = None
    context: Optional[MessageContext] = None  # Populated when a message is sent in a group context

# ==========================================
# 2. Group Message Status Schemas
# ==========================================
class GroupStatusItem(BaseModel):
    id: str
    status: str
    timestamp: str
    recipient_id: str  
    recipient_type: str  
    recipient_participant_id: Optional[str] = None  
    participant_recipient_id: Optional[str] = None  

# ==========================================
# 3. New: Detailed Group Event & Lifecycle Schemas
# ==========================================
class ParticipantItem(BaseModel):
    wa_id: Optional[str] = None
    input: Optional[str] = None

class TextUpdate(BaseModel):
    text: str
    update_successful: bool

class GroupEvent(BaseModel):
    timestamp: str
    group_id: str
    type: str  # group_create, group_participants_add, group_participants_remove, group_settings_update, group_suspend
    subject: Optional[str] = None
    invite_link: Optional[str] = None
    reason: Optional[str] = None
    initiated_by: Optional[str] = None
    
    # Participant lists mapping to documentation fields
    added_participants: Optional[List[ParticipantItem]] = None
    removed_participants: Optional[List[ParticipantItem]] = None
    
    # Setting changes mapping to documentation fields
    group_subject: Optional[TextUpdate] = None
    group_description: Optional[TextUpdate] = None

# ==========================================
# 4. Top-Level Core Structural Components
# ==========================================
class Value(BaseModel):
    messaging_product: str
    contacts: Optional[List[Contact]] = None
    messages: Optional[List[Message]] = None
    statuses: Optional[List[GroupStatusItem]] = None  
    groups: Optional[List[GroupEvent]] = None  

class Change(BaseModel):
    field: str  # messages, group_lifecycle_update, group_participants_update, group_settings_update, group_status_update
    value: Value

class Entry(BaseModel):
    id: str
    changes: List[Change]

class WhatsAppWebhookPayload(BaseModel):
    object: str
    entry: List[Entry]