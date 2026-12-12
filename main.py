
from typing import List

from fastapi import (
    FastAPI,
    HTTPException,
    Response,
    status,
    Depends
)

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
