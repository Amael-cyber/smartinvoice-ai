from fastapi.testclient import TestClient

import services
from app import app

client = TestClient(app)


def test_health_endpoint():
    res = client.get("/health")
    assert res.status_code == 200


def test_analyze_invoice_nominal_with_mock(monkeypatch):
    def fake_analyze(raw_text: str):
        return {
            "invoice_number": "INV-2026-001",
            "vendor_name": "ACME",
            "total_amount": 1250.0,
            "currency": "EUR",
            "risk_score": 15,
            "recommendation": "Validation standard",
            "summary": "Mock result",
            "entities": [
                {"label": "invoice_number", "value": "INV-2026-001", "confidence": 0.99}
            ],
            "latency_ms": 12.0,
        }

    for attr in ("analyze_invoice", "analyze_text", "run_analysis"):
        if hasattr(services, attr):
            monkeypatch.setattr(services, attr, fake_analyze)
            break

    res = client.post(
        "/api/v1/analyze",
        json={
            "raw_text": "Facture INV-2026-001 - Fournisseur ACME - Total: 1250.00 EUR"
        },
    )
    assert res.status_code == 201
    body = res.json()
    assert "id" in body
    assert body["prediction"]["risk_score"] >= 0


def test_analyze_invoice_422_on_empty_payload():
    res = client.post("/api/v1/analyze", json={"raw_text": "   "})
    assert res.status_code == 422


def test_list_invoices_endpoint():
    res = client.get("/api/v1/invoices")
    assert res.status_code == 200
    assert isinstance(res.json(), list)
