from sqlalchemy import String, ForeignKey, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime, timezone

from database.connection import Base


class Framework(Base):
    __tablename__ = "frameworks"

    id: Mapped[int] = mapped_column(primary_key=True)

    framework_id: Mapped[str] = mapped_column(
        String(150),
        unique=True,
        nullable=False
    )

    name: Mapped[str] = mapped_column(String(100))
    version: Mapped[str] = mapped_column(String(50))
    status: Mapped[str] = mapped_column(String(30))
    source_document: Mapped[str] = mapped_column(String(255))

    requirements: Mapped[list["Requirement"]] = relationship(
        back_populates="framework",
        cascade="all, delete-orphan"
    )


class Requirement(Base):
    __tablename__ = "requirements"

    id: Mapped[int] = mapped_column(primary_key=True)

    framework_id: Mapped[int] = mapped_column(
        ForeignKey("frameworks.id"),
        nullable=False
    )

    requirement: Mapped[str] = mapped_column(String)
    clause_id: Mapped[str] = mapped_column(String(100))
    clause_title: Mapped[str] = mapped_column(String(255))

    framework: Mapped["Framework"] = relationship(
        back_populates="requirements"
    )

class Document(Base):
    __tablename__ = "documents"

    id: Mapped[int] = mapped_column(primary_key=True)
    filename: Mapped[str] = mapped_column(String(255), nullable=False)
    content_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    blob_name: Mapped[str] = mapped_column(String(500), nullable=False)
    blob_url: Mapped[str] = mapped_column(String(1000), nullable=False)

    document_type: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )

    uploaded_at: Mapped[datetime] = mapped_column(
        DateTime(timezone = True),
        default=lambda: datetime.now(timezone.utc)
    )

class ComplianceAnalysis(Base):
    __tablename__ = "compliance_analyses"

    id: Mapped[int] = mapped_column(primary_key=True)
    run_id: Mapped[str] = mapped_column(
        String(100),
        unique=True,
        nullable=False
    )

    framework_id: Mapped[int] = mapped_column(
        ForeignKey("frameworks.id"),
        nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )

    status: Mapped[str] = mapped_column(
        String(30),
        nullable=False
    )

    framework: Mapped["Framework"] = relationship()
    documents: Mapped[list["Document"]] = relationship(
    secondary="compliance_analysis_documents"
    )

    results: Mapped[list["ComplianceResult"]] = relationship(
    back_populates="analysis",
    cascade="all, delete-orphan"
    )


class ComplianceAnalysisDocument(Base):
    __tablename__ = "compliance_analysis_documents"

    analysis_id: Mapped[int] = mapped_column(
        ForeignKey("compliance_analyses.id"),
        primary_key=True
    )

    document_id: Mapped[int] = mapped_column(
        ForeignKey("documents.id"),
        primary_key=True
    )


class ComplianceResult(Base):
    __tablename__ = "compliance_results"

    id: Mapped[int] = mapped_column(primary_key=True)

    analysis_id: Mapped[int] = mapped_column(
        ForeignKey("compliance_analyses.id"),
        nullable=False
    )

    clause_id: Mapped[str] = mapped_column(
        String(100)
    )

    requirement: Mapped[str] = mapped_column(
        String
    )

    status: Mapped[str] = mapped_column(
        String(50)
    )

    reason: Mapped[str] = mapped_column(
        String
    )

    evidence: Mapped[str] = mapped_column(
        String
    )

    analysis: Mapped["ComplianceAnalysis"] = relationship(
    back_populates="results"
    )