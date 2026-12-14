
from sqlalchemy import (
    CheckConstraint,
    Integer,
    String,
    Text, DateTime, func, Float
)

from sqlalchemy.orm import Mapped, mapped_column

from database import Base


class Ticket(Base):

    __tablename__ = "tickets"

    __table_args__ = (
        CheckConstraint(
            "priority IN ('low', 'medium', 'high', 'urgent')",
            name="check_ticket_priority"
        ),
        CheckConstraint(
            "status IN ('open', 'in_progress', 'resolved')",
            name="check_ticket_status"
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True
    )

    title: Mapped[str] = mapped_column(
        String(120),
        nullable=False
    )

    description: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    priority: Mapped[str] = mapped_column(
        String(20),
        default="medium",
        nullable=False
    )

    status: Mapped[str] = mapped_column(
        String(20),
        default="open",
        nullable=False
    )

    created_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    updated_at: Mapped[DateTime] = mapped_column(
            DateTime(timezone=True),
            server_default=func.now(),
            onupdate=func.now(),
            nullable=False
        )

    ai_category: Mapped[str | None] = mapped_column(
        String(30),
        nullable=True
    )
    ai_priority: Mapped[str | None] = mapped_column(
        String(20),
        nullable=True
    )
    ai_suggestion: Mapped[str | None] = mapped_column(
        Text, nullable=True
    )
    ai_confidence: Mapped[float | None] = mapped_column(
        Float, nullable=True)           
