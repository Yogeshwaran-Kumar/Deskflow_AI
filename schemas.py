from typing import Literal, Optional
from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict

class TicketCreate(BaseModel):
    title: str = Field(min_length=5, max_length=120)
    description: str = Field(min_length=10, max_length=1000)

    priority: Literal[
        "low", "medium", "high", "urgent"
    ] = "medium"


# Model for updating an existing ticket
class TicketUpdate(BaseModel):
    title: Optional[str] = Field(
        default=None, min_length=5, max_length=120
    )

    description: Optional[str] = Field(
        default=None, min_length=10, max_length=1000
    )

    priority: Optional[
        Literal["low", "medium", "high", "urgent"]
    ] = None

    status: Optional[
        Literal["open", "in_progress", "resolved"]
    ] = None


# Model for the API response
# Defines the response field order
class TicketResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    title: str
    description: str
    priority: Literal["low", "medium", "high", "urgent"]
    status: Literal["open", "in_progress", "resolved"]
    created_at: datetime
    updated_at: datetime
    ai_category: Optional[str] = None
    ai_priority: Optional[str] = None
    ai_suggestion: Optional[str] = None
    ai_confidence: Optional[float] = None
    