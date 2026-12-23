const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_URL ?? "http://127.0.0.1:8000";

export interface InvoiceEntity {
  label: string;
  value: string;
  confidence: number;
}

export interface AIAnalysisResult {
  invoice_number: string | null;
  vendor_name: string | null;
  total_amount: number | null;
  currency: string | null;
  risk_score: number;
  recommendation: string;
  summary: string;
  entities: InvoiceEntity[];
  latency_ms: number;
}

export interface InvoiceAnalysisRecord {
  id: string;
  prediction: AIAnalysisResult;
  latency_ms: number;
  created_at: string;
}

export async function analyzeInvoice(rawText: string): Promise<InvoiceAnalysisRecord> {
  const res = await fetch(`${API_BASE_URL}/api/v1/analyze`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ raw_text: rawText }),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail ?? `Erreur HTTP ${res.status}`);
  }
  return res.json();
}

export async function listInvoices(): Promise<InvoiceAnalysisRecord[]> {
  const res = await fetch(`${API_BASE_URL}/api/v1/invoices`, { cache: "no-store" });
  if (!res.ok) throw new Error(`Erreur HTTP ${res.status}`);
  return res.json();
}

export async function deleteInvoice(id: string): Promise<void> {
  const res = await fetch(`${API_BASE_URL}/api/v1/invoices/${id}`, { method: "DELETE" });
  if (!res.ok && res.status !== 404) {
    throw new Error(`Erreur HTTP ${res.status}`);
  }
}
