"use client";
import { useEffect, useState } from "react";
import {
  analyzeInvoice,
  deleteInvoice,
  listInvoices,
  type InvoiceAnalysisRecord,
} from "@/lib/api";

const SAMPLE_INVOICE =
  "Facture INV-2026-105 - Fournisseur ACME - Total: 1250.00 EUR";

function riskBadgeStyle(score: number): string {
  if (score >= 70) return "bg-red-100 text-red-800 border-red-200";
  if (score >= 35) return "bg-amber-100 text-amber-800 border-amber-200";
  return "bg-emerald-100 text-emerald-800 border-emerald-200";
}

export default function HomePage() {
  const [rawText, setRawText] = useState(SAMPLE_INVOICE);
  const [current, setCurrent] = useState<InvoiceAnalysisRecord | null>(null);
  const [history, setHistory] = useState<InvoiceAnalysisRecord[]>([]);
  const [loading, setLoading] = useState(false);
  const [loadingList, setLoadingList] = useState(true);
  const [deletingId, setDeletingId] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  async function refreshHistory() {
    setLoadingList(true);
    try {
      const items = await listInvoices();
      setHistory(items);
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Impossible de charger l'historique."
      );
    } finally {
      setLoadingList(false);
    }
  }

  useEffect(() => {
    refreshHistory();
  }, []);

  async function handleAnalyze(e: React.FormEvent) {
    e.preventDefault();
    setError(null);

    if (!rawText.trim()) {
      setError("Veuillez saisir le texte brut de la facture.");
      return;
    }

    setLoading(true);
    try {
      const created = await analyzeInvoice(rawText);
      setCurrent(created);
      await refreshHistory();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Erreur lors de l'analyse.");
    } finally {
      setLoading(false);
    }
  }

  async function handleDelete(id: string) {
    setError(null);
    setDeletingId(id);
    try {
      await deleteInvoice(id);
      if (current?.id === id) {
        setCurrent(null);
      }
      setHistory((prev) => prev.filter((item) => item.id !== id));
    } catch (err) {
      setError(err instanceof Error ? err.message : "Suppression impossible.");
    } finally {
      setDeletingId(null);
    }
  }

  return (
    <main className="min-h-screen bg-slate-50 text-slate-900 py-10 px-4">
      <div className="max-w-5xl mx-auto space-y-8">
        <header className="flex flex-col gap-1">
          <p className="text-xs font-semibold uppercase tracking-wider text-indigo-600">
            SmartInvoice AI • Séance 5
          </p>
          <h1 className="text-3xl font-bold tracking-tight">
            Analyse &amp; scoring de factures
          </h1>
          <p className="text-sm text-slate-600">
            Connecté à FastAPI (<code>/api/v1/analyze</code>) et PostgreSQL via
            SQLAlchemy.
          </p>
        </header>

        {error && (
          <div className="rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">
            {error}
          </div>
        )}

        <section className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <form
            onSubmit={handleAnalyze}
            className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm space-y-4"
          >
            <div className="flex items-center justify-between">
              <h2 className="font-semibold text-lg">Nouvelle analyse</h2>
              <button
                type="button"
                onClick={() => setRawText(SAMPLE_INVOICE)}
                className="text-xs text-indigo-600 hover:underline"
              >
                Exemple
              </button>
            </div>

            <textarea
              rows={6}
              value={rawText}
              onChange={(e) => setRawText(e.target.value)}
              placeholder="Collez ici le texte brut d'une facture..."
              className="w-full rounded-lg border border-slate-300 p-3 text-sm focus:border-indigo-500 focus:outline-none"
            />

            <button
              type="submit"
              disabled={loading}
              className="w-full rounded-lg bg-indigo-600 px-4 py-2.5 text-sm font-medium text-white hover:bg-indigo-700 disabled:opacity-50"
            >
              {loading ? "Analyse en cours..." : "Analyser et enregistrer"}
            </button>
          </form>

          <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm space-y-4">
            <h2 className="font-semibold text-lg">Résultat de l&apos;analyse</h2>

            {!current ? (
              <p className="text-sm text-slate-500">
                Soumettez une facture pour afficher l&apos;extraction et le score
                de risque.
              </p>
            ) : (
              <div className="space-y-4 text-sm">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <span className="font-mono text-xs text-slate-500">
                    ID: {current.id}
                  </span>
                  <span
                    className={`rounded-full border px-2.5 py-0.5 text-xs font-semibold ${riskBadgeStyle(
                      current.prediction.risk_score
                    )}`}
                  >
                    Risque : {current.prediction.risk_score}/100
                  </span>
                </div>

                <div className="grid grid-cols-2 gap-3 rounded-lg bg-slate-50 p-3">
                  <div>
                    <span className="text-xs text-slate-500">Numéro</span>
                    <p className="font-medium">
                      {current.prediction.invoice_number ?? "—"}
                    </p>
                  </div>
                  <div>
                    <span className="text-xs text-slate-500">Fournisseur</span>
                    <p className="font-medium">
                      {current.prediction.vendor_name ?? "Non identifié"}
                    </p>
                  </div>
                  <div>
                    <span className="text-xs text-slate-500">Montant</span>
                    <p className="font-medium">
                      {current.prediction.total_amount !== null
                        ? `${current.prediction.total_amount} ${
                            current.prediction.currency ?? ""
                          }`
                        : "—"}
                    </p>
                  </div>
                  <div>
                    <span className="text-xs text-slate-500">Latence</span>
                    <p className="font-medium">{current.latency_ms} ms</p>
                  </div>
                </div>

                <div>
                  <p className="text-xs font-semibold text-slate-500">
                    Recommandation
                  </p>
                  <p className="font-medium">{current.prediction.recommendation}</p>
                  <p className="text-slate-600 mt-1">
                    {current.prediction.summary}
                  </p>
                </div>

                {current.prediction.entities.length > 0 && (
                  <div className="flex flex-wrap gap-2">
                    {current.prediction.entities.map((ent, idx) => (
                      <span
                        key={`${ent.label}-${idx}`}
                        className="rounded-md bg-slate-100 px-2.5 py-1 text-xs text-slate-700"
                      >
                        {ent.label}: <strong>{ent.value}</strong> (
                        {Math.round(ent.confidence * 100)}%)
                      </span>
                    ))}
                  </div>
                )}
              </div>
            )}
          </div>
        </section>

        <section className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm space-y-4">
          <div className="flex items-center justify-between">
            <h2 className="font-semibold text-lg">
              Historique PostgreSQL ({history.length})
            </h2>
            <button
              type="button"
              onClick={refreshHistory}
              className="rounded-md border border-slate-300 px-3 py-1 text-xs hover:bg-slate-50"
            >
              Rafraîchir
            </button>
          </div>

          {loadingList ? (
            <p className="text-sm text-slate-500">Chargement...</p>
          ) : history.length === 0 ? (
            <p className="text-sm text-slate-500">
              Aucune analyse enregistrée pour le moment.
            </p>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full text-left text-sm border-collapse">
                <thead>
                  <tr className="border-b border-slate-200 text-xs text-slate-500">
                    <th className="py-2 pr-3">Facture</th>
                    <th className="py-2 pr-3">Montant</th>
                    <th className="py-2 pr-3">Risque</th>
                    <th className="py-2 pr-3">Créée le</th>
                    <th className="py-2 text-right">Action</th>
                  </tr>
                </thead>
                <tbody>
                  {history.map((item) => (
                    <tr
                      key={item.id}
                      onClick={() => setCurrent(item)}
                      className="border-b border-slate-100 hover:bg-slate-50 cursor-pointer"
                    >
                      <td className="py-2.5 pr-3 font-medium">
                        {item.prediction.invoice_number ?? item.id.slice(0, 8)}
                      </td>
                      <td className="py-2.5 pr-3">
                        {item.prediction.total_amount !== null
                          ? `${item.prediction.total_amount} ${
                              item.prediction.currency ?? ""
                            }`
                          : "—"}
                      </td>
                      <td className="py-2.5 pr-3">
                        <span
                          className={`rounded-full border px-2 py-0.5 text-xs font-medium ${riskBadgeStyle(
                            item.prediction.risk_score
                          )}`}
                        >
                          {item.prediction.risk_score}
                        </span>
                      </td>
                      <td className="py-2.5 pr-3 text-xs text-slate-500">
                        {new Date(item.created_at).toLocaleString("fr-FR")}
                      </td>
                      <td
                        className="py-2.5 text-right"
                        onClick={(e) => e.stopPropagation()}
                      >
                        <button
                          type="button"
                          disabled={deletingId === item.id}
                          onClick={() => handleDelete(item.id)}
                          className="rounded-md border border-red-200 px-2.5 py-1 text-xs text-red-700 hover:bg-red-50 disabled:opacity-50"
                        >
                          {deletingId === item.id ? "..." : "Supprimer"}
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </section>
      </div>
    </main>
  );
}
