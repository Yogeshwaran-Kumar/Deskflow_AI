
from typing import List
import logging
from ai_service import analyze_ticket, AIAnalysis
from fastapi import (
    FastAPI,
    HTTPException,
    Response,
    status,
    Depends
)
from fastapi.middleware.cors import CORSMiddleware

from sqlalchemy import select
from sqlalchemy.orm import Session

# Database imports
from database import Base, engine, get_db

# Database model
from models import Ticket

# Pydantic schemas
from schemas import (
    TicketCreate,
    TicketUpdate,
    TicketResponse
)


# ---------------------------------------
# 1. CREATE DATABASE TABLES
# ---------------------------------------

Base.metadata.create_all(bind=engine)


# ---------------------------------------
# 2. CREATE FASTAPI APPLICATION
# ---------------------------------------

app = FastAPI(
    title="DeskFlow AI",
    description="IT HelpDesk and Ticket Management System",
    version="2.0.0"
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5500", "http://127.0.0.1:5500"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

logger = logging.getLogger(__name__)
# ---------------------------------------
# 3. BASIC ENDPOINTS
# ---------------------------------------

@app.get("/")
def home():
    return {
        "message": "Welcome to DeskFlow AI!"
    }


@app.get("/health")
def health_check():
    return {
        "status": "running",
        "application": "DeskFlow AI"
    }


# ---------------------------------------
# 4. CREATE TICKET - POST
# ---------------------------------------

@app.post(
    "/tickets",
    response_model=TicketResponse,
    status_code=status.HTTP_201_CREATED
)
def create_ticket(
    ticket_data: TicketCreate,
    db: Session = Depends(get_db)
):

    # Convert request data into SQLAlchemy object
    new_ticket = Ticket(
        **ticket_data.model_dump()
    )

    # Add ticket to database session
    db.add(new_ticket)

    # Save changes permanently
    db.commit()

    # Retrieve generated database ID
    db.refresh(new_ticket)

    return new_ticket


# ---------------------------------------
# 5. GET ALL TICKETS - GET
# ---------------------------------------

@app.get(
    "/tickets",
    response_model=List[TicketResponse]
)
def list_tickets(
    db: Session = Depends(get_db)
):

    query = select(Ticket).order_by(Ticket.id)

    tickets = db.scalars(query).all()

    return tickets


# ---------------------------------------
# 6. GET TICKET BY ID - GET
# ---------------------------------------

@app.get(
    "/tickets/{ticket_id}",
    response_model=TicketResponse
)
def get_ticket(
    ticket_id: int,
    db: Session = Depends(get_db)
):

    ticket = db.get(Ticket, ticket_id)

    if ticket is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found"
        )

    return ticket


# ---------------------------------------
# 7. UPDATE TICKET - PATCH
# ---------------------------------------

@app.patch(
    "/tickets/{ticket_id}",
    response_model=TicketResponse
)
def update_ticket(
    ticket_id: int,
    ticket_changes: TicketUpdate,
    db: Session = Depends(get_db)
):

    ticket = db.get(Ticket, ticket_id)

    if ticket is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found"
        )

    # Get only the fields provided by the client
    updates = ticket_changes.model_dump(
        exclude_unset=True
    )

    # Reject explicitly submitted null values
    if any(value is None for value in updates.values()):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Ticket fields cannot be null"
        )

    # Apply updates to the SQLAlchemy object
    for field, value in updates.items():
        setattr(ticket, field, value)

    # Save changes to PostgreSQL
    db.commit()

    db.refresh(ticket)

    return ticket


# ---------------------------------------
# 8. DELETE TICKET - DELETE
# ---------------------------------------

@app.delete(
    "/tickets/{ticket_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response
)
def delete_ticket(
    ticket_id: int,
    db: Session = Depends(get_db)
):

    ticket = db.get(Ticket, ticket_id)

    if ticket is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found"
        )

    # Delete database record
    db.delete(ticket)

    # Commit deletion
    db.commit()

    return Response(
        status_code=status.HTTP_204_NO_CONTENT
    )


@app.post(
    "/tickets/{ticket_id}/ai-suggestion",
    response_model=AIAnalysis
)
def generate_ai_suggestion(
    ticket_id: int,
    db: Session = Depends(get_db)
):
    # 1. Find the existing ticket
    ticket = db.get(Ticket, ticket_id)

    if ticket is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found"
        )

    try:
        # 2. Send ticket details to Gemini
        ai_result = analyze_ticket(
            title=ticket.title,
            description=ticket.description
        )

        # 3. Store AI-generated results in PostgreSQL
        ticket.ai_category = ai_result.category
        ticket.ai_priority = ai_result.suggested_priority
        ticket.ai_suggestion = ai_result.recommendation
        ticket.ai_confidence = ai_result.confidence

        # 4. Save changes
        db.commit()
        db.refresh(ticket)

        # 5. Return AI response
        return ai_result

    except Exception:
        db.rollback()

        logger.exception(
            "AI analysis failed for ticket ID %s",
            ticket_id
        )

        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="AI analysis failed. Check server logs."
        )
