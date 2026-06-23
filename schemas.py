from pydantic import BaseModel, Field
from typing import List, Optional, Any

# ==========================================
# 1. Direct & Group Chat Message Content
# ==========================================
class Profile(BaseModel):
    name: Optional[str] = None

class Contact(BaseModel):
    profile: Optional[Profile] = None
    wa_id: Optional[str] = None

class TextMessage(BaseModel):
    body: Optional[str] = None

class MessageContext(BaseModel):
    from_: Optional[str] = Field(None, alias="from")
    id: Optional[str] = None

class Message(BaseModel):
    id: str
    from_: str = Field(..., alias="from")
    timestamp: str
    type: str
    text: Optional[TextMessage] = None
    context: Optional[MessageContext] = None

# ==========================================
# 2. Resilient Group Event & Lifecycle Fields
# ==========================================
class ParticipantItem(BaseModel):
    wa_id: Optional[str] = None
    input: Optional[str] = None

class TextUpdate(BaseModel):
    text: Optional[str] = None
    update_successful: Optional[bool] = None

class ProfilePictureUpdate(BaseModel):
    mime_type: Optional[str] = None
    sha256: Optional[str] = None
    update_successful: Optional[bool] = None

class GroupEventError(BaseModel):
    code: Optional[Any] = None
    message: Optional[str] = None
    title: Optional[str] = None
    error_data: Optional[dict] = None

class GroupEvent(BaseModel):
    timestamp: str
    group_id: str
    type: str  # group_create, group_delete, group_participants_add, group_participants_remove, group_settings_update, group_suspend, etc.
    subject: Optional[str] = None
    invite_link: Optional[str] = None
    reason: Optional[str] = None
    initiated_by: Optional[str] = None
    request_id: Optional[str] = None
    join_approval_mode: Optional[str] = None
    join_request_id: Optional[str] = None
    wa_id: Optional[str] = None 
    
    # Nested arrays and objects from the Meta Group documentation schema
    added_participants: Optional[List[ParticipantItem]] = None
    removed_participants: Optional[List[ParticipantItem]] = None
    failed_participants: Optional[List[ParticipantItem]] = None
    group_subject: Optional[TextUpdate] = None
    group_description: Optional[TextUpdate] = None
    profile_picture: Optional[ProfilePictureUpdate] = None
    errors: Optional[List[GroupEventError]] = None

# ==========================================
# 3. Group Message Status Tracking
# ==========================================
class GroupStatusItem(BaseModel):
    id: str
    status: str
    timestamp: str
    recipient_id: str  
    recipient_type: str  
    recipient_participant_id: Optional[str] = None  
    participant_recipient_id: Optional[str] = None  
    conversation: Optional[dict] = None
    pricing: Optional[dict] = None

# ==========================================
# 4. Top-Level Core Wrappers
# ==========================================
class Value(BaseModel):
    messaging_product: str
    metadata: Optional[dict] = None
    contacts: Optional[List[Contact]] = None
    messages: Optional[List[Message]] = None
    statuses: Optional[List[GroupStatusItem]] = None  
    groups: Optional[List[GroupEvent]] = None  

class Change(BaseModel):
    field: str  
    value: Value

class Entry(BaseModel):
    id: str
    changes: List[Change]

class WhatsAppWebhookPayload(BaseModel):
    object: str
    entry: List[Entry]