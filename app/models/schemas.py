from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
from uuid import UUID

class Message(BaseModel):
    id: UUID
    user_id: UUID
    user_name: str
    timestamp: datetime
    message: str

class SearchResponse(BaseModel):
    total: int
    page: int
    size: int
    results: List[Message]
