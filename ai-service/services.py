from uuid import UUID

from sqlalchemy.orm import Session

from models import AIAnalysisResult, AnalysisResponse, InvoiceAnalysisORM
from poc_inference import AIService


class InvoiceAnalysisService:
    def __init__(self, ai_service: AIService) -> None:
        self.ai_service = ai_service

    def _to_response(self, row: InvoiceAnalysisORM) -> AnalysisResponse:
        prediction = AIAnalysisResult(
            invoice_number=row.invoice_number,
            vendor_name=row.vendor_name,
            total_amount=row.total_amount,
            currency=row.currency,
            risk_score=row.risk_score,
            recommendation=row.recommendation,
            summary=row.summary,
            entities=row.entities,
            latency_ms=row.latency_ms,
        )
        return AnalysisResponse(
            id=row.id,
            prediction=prediction,
            latency_ms=float(row.latency_ms),
            created_at=row.created_at,
        )

    def analyze_and_persist(self, db: Session, raw_text: str) -> AnalysisResponse:
        result = self.ai_service.analyze(raw_text)
        row = InvoiceAnalysisORM(
            raw_text=raw_text,
            invoice_number=result.invoice_number,
            vendor_name=result.vendor_name,
            total_amount=result.total_amount,
            currency=result.currency,
            risk_score=result.risk_score,
            recommendation=result.recommendation,
            summary=result.summary,
            entities=[e.model_dump() for e in result.entities],
            latency_ms=result.latency_ms,
        )
        db.add(row)
        db.commit()
        db.refresh(row)
        return self._to_response(row)

    def list_analyses(self, db: Session) -> list[AnalysisResponse]:
        rows = (
            db.query(InvoiceAnalysisORM)
            .order_by(InvoiceAnalysisORM.created_at.desc())
            .all()
        )
        return [self._to_response(r) for r in rows]

    def get_analysis(self, db: Session, analysis_id: UUID) -> AnalysisResponse | None:
        row = (
            db.query(InvoiceAnalysisORM)
            .filter(InvoiceAnalysisORM.id == analysis_id)
            .first()
        )
        return self._to_response(row) if row else None

    def delete_analysis(self, db: Session, analysis_id: UUID) -> bool:
        row = (
            db.query(InvoiceAnalysisORM)
            .filter(InvoiceAnalysisORM.id == analysis_id)
            .first()
        )
        if not row:
            return False
        db.delete(row)
        db.commit()
        return True
