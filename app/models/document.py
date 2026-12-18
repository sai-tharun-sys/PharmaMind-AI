from sqlalchemy import String, Integer, DateTime, func, Text, BigInteger
from sqlalchemy.orm import Mapped, mapped_column

from app.database.connection import Base


class Document(Base):

    __tablename__ = "documents"

    document_id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    document_name: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )

    document_type: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True
    )

    research_project: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True
    )

    processing_status: Mapped[str] = mapped_column(
        String(50),
        default="pending"
    )

    storage_path: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    extracted_text_path: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    file_size: Mapped[int | None] = mapped_column(
        BigInteger,
        nullable=True
    )

    created_at: Mapped[DateTime] = mapped_column(
        DateTime,
        server_default=func.now()
    )

    
    document_category: Mapped[str | None] = mapped_column(
    String(50),
    nullable=True
)