
from typing import Dict, List, Literal, Optional
#from uuid import uuid4

from fastapi import FastAPI, HTTPException, Response, status # Backend Framework
from pydantic import BaseModel, Field                        # Data Validation


# --------------------------------------------------
# 1. CREATE FASTAPI APPLICATION
# --------------------------------------------------

app = FastAPI(
    title="DeskFlow AI",
    description="IT HelpDesk and Ticket Management System",
    version="1.0.1"
)


# --------------------------------------------------
# 2. BASIC ENDPOINTS
# --------------------------------------------------

@app.get("/")
def home():
    return {"Hi Yogesh, Welcome to DeskFlow AI!"}


@app.get("/health")
def health_check():
    return {
        "status": "running",
        "application": "DeskFlow AI"
    }


# --------------------------------------------------
# 3. PYDANTIC DATA MODELS
# --------------------------------------------------

# Model for creating a new ticket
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
    id: int
    title: str
    description: str
    priority: Literal["low", "medium", "high", "urgent"]
    status: Literal["open", "in_progress", "resolved"]


# --------------------------------------------------
# 4. TEMPORARY DATA STORAGE
# --------------------------------------------------

tickets_by_id: Dict[int, TicketResponse] = {}

next_ticket_id = 1


# --------------------------------------------------
# 5. CREATE TICKET - POST
# --------------------------------------------------

@app.post(
    "/tickets",
    response_model=TicketResponse,
    status_code=status.HTTP_201_CREATED
)
def create_ticket(ticket_data: TicketCreate) -> TicketResponse:

    global next_ticket_id

    ticket = TicketResponse(
        id=next_ticket_id,
        title=ticket_data.title,
        description=ticket_data.description,
        priority=ticket_data.priority,
        status="open"
    )

    tickets_by_id[ticket.id] = ticket

    next_ticket_id += 1

    return ticket


# --------------------------------------------------
# 6. GET ALL TICKETS - GET
# --------------------------------------------------

@app.get(
    "/tickets",
    response_model=List[TicketResponse]
)
def list_tickets() -> List[TicketResponse]:

    return list(tickets_by_id.values())


# --------------------------------------------------
# 7. GET ONE TICKET - GET BY ID
# --------------------------------------------------

@app.get(
    "/tickets/{ticket_id}",
    response_model=TicketResponse
)
def get_ticket(ticket_id: int) -> TicketResponse:

    ticket = tickets_by_id.get(ticket_id)

    if ticket is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found"
        )

    return ticket


# --------------------------------------------------
# 8. UPDATE TICKET - PATCH
# --------------------------------------------------

@app.patch(
    "/tickets/{ticket_id}",
    response_model=TicketResponse
)
def update_ticket(
    ticket_id: int,
    ticket_changes: TicketUpdate
) -> TicketResponse:

    ticket = tickets_by_id.get(ticket_id)

    if ticket is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found"
        )

    updates = ticket_changes.model_dump(
        exclude_unset=True
    )

    # Reject fields explicitly submitted as null
    if any(value is None for value in updates.values()):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Ticket fields cannot be null"
        )

    # Combine existing ticket data with new changes
    updated_ticket = TicketResponse.model_validate(
        {
            **ticket.model_dump(),
            **updates
        }
    )

    tickets_by_id[ticket_id] = updated_ticket

    return updated_ticket


# --------------------------------------------------
# 9. DELETE TICKET - DELETE
# --------------------------------------------------

@app.delete(
    "/tickets/{ticket_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response
)
def delete_ticket(ticket_id: int) -> Response:

    if ticket_id not in tickets_by_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found"
        )

    del tickets_by_id[ticket_id]

    return Response(
        status_code=status.HTTP_204_NO_CONTENT
    )
