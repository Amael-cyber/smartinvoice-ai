from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from models import AIAnalysisResult, InvalidInputError
from poc_inference import AIService

app = FastAPI(
    title="SmartInvoice AI — Micro-Service IA",
    version="0.1.0",
    description="Extraction structurée, calcul du score de risque et mesure de latence.",
)

ai_service = AIService(model_version="poc-heuristic-v1")


class InvoiceInput(BaseModel):
    raw_text: str = Field(..., min_length=1, description="Contenu brut de la facture")


@app.get("/health")
def health_check() -> dict:
    return {"status": "ok", "model_version": ai_service.model_version}


@app.post("/predict", response_model=AIAnalysisResult)
def predict_invoice(payload: InvoiceInput) -> AIAnalysisResult:
    try:
        return ai_service.analyze(payload.raw_text)
    except InvalidInputError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Erreur interne du service IA : {exc}") from exc
