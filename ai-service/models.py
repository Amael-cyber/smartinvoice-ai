from datetime import datetime
from uuid import UUID, uuid4

from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import JSON, Column, DateTime, Float, Integer, String, Text
from sqlalchemy.dialects.postgresql import UUID as PG_UUID

from database import Base


class InvalidInputError(Exception):
    """Levée lorsqu'un document d'entrée est vide, corrompu ou inexploitable."""


class ExtractedEntity(BaseModel):
    label: str = Field(..., min_length=1, description="Type d'entité extraite")
    value: str = Field(..., min_length=1, description="Valeur extraite")
    confidence: float = Field(
        ..., ge=0.0, le=1.0, description="Indice de confiance entre 0 et 1"
    )


class AIAnalysisResult(BaseModel):
    invoice_number: str | None = Field(
        default=None, description="Numéro de facture détecté"
    )
    vendor_name: str | None = Field(default=None, description="Nom du fournisseur")
    total_amount: float | None = Field(
        default=None, ge=0.0, description="Montant total détecté"
    )
    currency: str = Field(
        default="EUR", min_length=2, max_length=10, description="Devise"
    )
    risk_score: float = Field(
        ..., ge=0.0, le=100.0, description="Score de risque de 0 à 100"
    )
    recommendation: str = Field(..., min_length=5, description="Action recommandée")
    summary: str = Field(
        ..., min_length=10, description="Synthèse concise de l'analyse"
    )
    entities: list[ExtractedEntity] = Field(
        default_factory=list, description="Entités clés extraites"
    )
    latency_ms: int = Field(
        ..., ge=0, description="Latence d'exécution en millisecondes"
    )


class AnalysisRequest(BaseModel):
    raw_text: str = Field(..., min_length=1, description="Texte brut de la facture")


class AnalysisResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    prediction: AIAnalysisResult
    latency_ms: float
    created_at: datetime


class InvoiceAnalysisORM(Base):
    __tablename__ = "invoice_analyses"

    id = Column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    raw_text = Column(Text, nullable=False)
    invoice_number = Column(String(120), nullable=True)
    vendor_name = Column(String(255), nullable=True)
    total_amount = Column(Float, nullable=True)
    currency = Column(String(16), nullable=False, default="EUR")
    risk_score = Column(Float, nullable=False)
    recommendation = Column(String(255), nullable=False)
    summary = Column(Text, nullable=False)
    entities = Column(JSON, nullable=False)
    latency_ms = Column(Integer, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
