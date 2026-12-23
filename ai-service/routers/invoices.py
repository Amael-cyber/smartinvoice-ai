from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database import get_db
from models import (
    AIAnalysisResult,
    AnalysisRequest,
    AnalysisResponse,
    InvalidInputError,
)
from poc_inference import AIService
from services import InvoiceAnalysisService

router = APIRouter(prefix="/api/v1", tags=["Invoices & AI"])

_ai_service = AIService(model_version="poc-heuristic-v1")


def get_analysis_service() -> InvoiceAnalysisService:
    return InvoiceAnalysisService(_ai_service)


@router.post(
    "/predict",
    response_model=AIAnalysisResult,
    summary="Inférence IA seule (compatibilité Séance 3)",
)
def predict_legacy(
    payload: AnalysisRequest,
    service: InvoiceAnalysisService = Depends(get_analysis_service),
) -> AIAnalysisResult:
    try:
        return service.ai_service.analyze(payload.raw_text)
    except InvalidInputError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        ) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur interne du service IA : {exc}",
        ) from exc


@router.post(
    "/analyze",
    response_model=AnalysisResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Analyser et persister une facture",
)
def analyze_invoice(
    payload: AnalysisRequest,
    db: Session = Depends(get_db),
    service: InvoiceAnalysisService = Depends(get_analysis_service),
) -> AnalysisResponse:
    try:
        return service.analyze_and_persist(db, payload.raw_text)
    except InvalidInputError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        ) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur interne du service IA : {exc}",
        ) from exc


@router.get(
    "/invoices",
    response_model=list[AnalysisResponse],
    summary="Lister les analyses persistées",
)
def list_invoices(
    db: Session = Depends(get_db),
    service: InvoiceAnalysisService = Depends(get_analysis_service),
) -> list[AnalysisResponse]:
    return service.list_analyses(db)


@router.get(
    "/invoices/{analysis_id}",
    response_model=AnalysisResponse,
    summary="Détail d'une analyse persistée",
)
def get_invoice(
    analysis_id: UUID,
    db: Session = Depends(get_db),
    service: InvoiceAnalysisService = Depends(get_analysis_service),
) -> AnalysisResponse:
    item = service.get_analysis(db, analysis_id)
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Analyse introuvable",
        )
    return item


@router.delete(
    "/invoices/{analysis_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Supprimer une analyse persistée",
)
def delete_invoice(
    analysis_id: UUID,
    db: Session = Depends(get_db),
    service: InvoiceAnalysisService = Depends(get_analysis_service),
) -> None:
    deleted = service.delete_analysis(db, analysis_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Analyse introuvable",
        )
