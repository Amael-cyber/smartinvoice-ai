import json
import re
import time
from pathlib import Path
from typing import Any

from models import AIAnalysisResult, InvalidInputError

MAX_CHARS = 8000
AMOUNT_PATTERN = (
    r"(?:Total\s*TTC|Total|Montant\s*TTC)\s*:\s*"
    r"([0-9]+(?:[ \t]*[0-9]{3})*(?:[.,][0-9]{1,2})?)"
)


class AIService:
    def __init__(self, model_version: str = "poc-heuristic-v1") -> None:
        self.model_version = model_version

    def _preprocess(self, raw_text: str) -> str:
        if raw_text is None or not raw_text.strip():
            raise InvalidInputError(
                "Le document d'entrée est vide ou ne contient aucun texte exploitable."
            )
        cleaned = re.sub(r"[ \t]+", " ", raw_text)
        cleaned = re.sub(r"\n{3,}", "\n\n", cleaned).strip()
        if len(cleaned) < 10:
            raise InvalidInputError(
                "Le texte extrait est trop court pour être analysé."
            )
        if len(cleaned) > MAX_CHARS:
            cleaned = cleaned[:MAX_CHARS]
        return cleaned

    def _extract_raw_dict(self, text: str) -> dict[str, Any]:
        inv_match = re.search(
            r"(?:FACTURE\s*N°|INV|FAC|Numéro)[\s:_-]*([A-Z0-9-]+)", text, re.IGNORECASE
        )
        vendor_match = re.search(
            r"(?:Fournisseur|Vendor)\s*:\s*(.+)", text, re.IGNORECASE
        )
        amount_match = re.search(AMOUNT_PATTERN, text, re.IGNORECASE)
        currency_match = re.search(r"\b(EUR|USD|GBP|TND)\b", text, re.IGNORECASE)

        invoice_number = inv_match.group(1).strip() if inv_match else None
        vendor_name = None
        if vendor_match:
            candidate_vendor = vendor_match.group(1).strip()
            if candidate_vendor and set(candidate_vendor) != {"?"}:
                vendor_name = candidate_vendor

        total_amount = None
        if amount_match:
            try:
                normalized_amount = (
                    amount_match.group(1)
                    .replace(" ", "")
                    .replace("\t", "")
                    .replace(",", ".")
                )
                total_amount = float(normalized_amount)
            except ValueError:
                total_amount = None

        currency = currency_match.group(1).upper() if currency_match else "EUR"

        risk_score = 10.0
        reasons: list[str] = []
        entities: list[dict[str, Any]] = []

        if invoice_number:
            entities.append(
                {"label": "invoice_number", "value": invoice_number, "confidence": 0.92}
            )
        else:
            risk_score += 25.0
            reasons.append("numéro de facture absent")

        if vendor_name:
            entities.append(
                {"label": "vendor_name", "value": vendor_name, "confidence": 0.90}
            )
        else:
            risk_score += 30.0
            reasons.append("fournisseur non identifié")

        if total_amount is not None:
            entities.append(
                {
                    "label": "total_amount",
                    "value": f"{total_amount:.2f}",
                    "confidence": 0.91,
                }
            )
            if total_amount >= 10000.0:
                risk_score += 35.0
                reasons.append("montant élevé à vérifier")
        else:
            risk_score += 30.0
            reasons.append("montant total manquant ou invalide")

        if currency != "EUR":
            risk_score += 15.0
            reasons.append(f"devise non standard ({currency})")

        if re.search(
            r"doublon|deuxième soumission|invalide|\?\?\?", text, re.IGNORECASE
        ):
            risk_score += 25.0
            reasons.append("indicateur d'anomalie ou doublon détecté")

        risk_score = max(0.0, min(100.0, round(risk_score, 2)))

        if risk_score >= 60.0:
            recommendation = "Revue manuelle prioritaire requise avant comptabilisation"
        elif risk_score >= 30.0:
            recommendation = "Vérification complémentaire recommandée"
        else:
            recommendation = "Validation standard possible"

        vendor_label = vendor_name or "fournisseur inconnu"
        invoice_label = invoice_number or "inconnue"
        attention = (
            f" — points d'attention : {', '.join(reasons)}."
            if reasons
            else " — aucune anomalie majeure."
        )
        summary = (
            f"Facture {invoice_label} ({vendor_label}) "
            f"avec score de risque {risk_score}/100{attention}"
        )

        payload = {
            "invoice_number": invoice_number,
            "vendor_name": vendor_name,
            "total_amount": total_amount,
            "currency": currency,
            "risk_score": risk_score,
            "recommendation": recommendation,
            "summary": summary,
            "entities": entities,
            "latency_ms": 0,
        }
        return json.loads(json.dumps(payload))

    def analyze(self, raw_text: str) -> AIAnalysisResult:
        start = time.perf_counter()
        prepared_text = self._preprocess(raw_text)
        raw_result = self._extract_raw_dict(prepared_text)
        elapsed_ms = int((time.perf_counter() - start) * 1000)
        raw_result["latency_ms"] = max(1, elapsed_ms)
        return AIAnalysisResult.model_validate(raw_result)


def run_poc(data_dir: Path) -> None:
    service = AIService()
    sample_files = sorted(data_dir.glob("*.txt"))

    if not sample_files:
        print(f"Aucun fichier .txt trouvé dans {data_dir}")
        return

    print(f"=== Exécution du PoC IA sur {len(sample_files)} échantillon(s) ===\n")
    for file_path in sample_files:
        try:
            content = file_path.read_text(encoding="utf-8")
            result = service.analyze(content)
            print(f"[OK] {file_path.name} ({result.latency_ms} ms)")
            print(result.model_dump_json(indent=2))
            print("-" * 60)
        except InvalidInputError as exc:
            print(f"[CAS LIMITE INTERCEPTÉ] {file_path.name} -> {exc}")
            print("-" * 60)


if __name__ == "__main__":
    project_root = Path(__file__).resolve().parent.parent
    run_poc(project_root / "data")