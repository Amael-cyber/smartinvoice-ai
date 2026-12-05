from typing import List, Optional
from pydantic import BaseModel, Field


class InvalidInputError(Exception):
    """Levée lorsqu'un document d'entrée est vide, corrompu ou inexploitable."""


class ExtractedEntity(BaseModel):
    label: str = Field(..., min_length=1, description="Type d'entité extraite")
    value: str = Field(..., min_length=1, description="Valeur extraite")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Indice de confiance entre 0 et 1")


class AIAnalysisResult(BaseModel):
    invoice_number: Optional[str] = Field(default=None, description="Numéro de facture détecté")
    vendor_name: Optional[str] = Field(default=None, description="Nom du fournisseur")
    total_amount: Optional[float] = Field(default=None, ge=0.0, description="Montant total détecté")
    currency: str = Field(default="EUR", min_length=2, max_length=10, description="Devise")
    risk_score: float = Field(..., ge=0.0, le=100.0, description="Score de risque de 0 à 100")
    recommendation: str = Field(..., min_length=5, description="Action recommandée")
    summary: str = Field(..., min_length=10, description="Synthèse concise de l'analyse")
    entities: List[ExtractedEntity] = Field(default_factory=list, description="Entités clés extraites")
    latency_ms: int = Field(..., ge=0, description="Latence d'exécution en millisecondes")
