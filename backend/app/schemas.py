from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class Physician(BaseModel):
    physician_id: int
    npi: int
    first_name: str
    last_name: str
    specialty: str
    state: str
    consent_opt_in: bool
    preferred_channel: str


class Message(BaseModel):
    message_id: int
    physician_id: int
    channel: str
    direction: str
    timestamp: datetime
    message_text: str
    campaign_id: str
    topic: str
    compliance_tag: str
    sentiment: str
    delivery_status: str
    response_latency_sec: Optional[float] = None
