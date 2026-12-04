INSERT INTO users (id, email, hashed_password, role)
VALUES (
    '11111111-1111-1111-1111-111111111111',
    'compta@smartinvoice.local',
    'hashed_demo_password',
    'ACCOUNTANT'
)
ON CONFLICT (email) DO NOTHING;

INSERT INTO documents (id, user_id, file_name, file_path, file_size_bytes)
VALUES (
    '22222222-2222-2222-2222-222222222222',
    '11111111-1111-1111-1111-111111111111',
    'facture_demo_001.txt',
    'data/facture_demo_001.txt',
    320
)
ON CONFLICT DO NOTHING;

INSERT INTO ai_analyses (
    document_id,
    model_version,
    invoice_number,
    vendor_name,
    total_amount,
    currency,
    score,
    recommendation,
    raw_output_json,
    status,
    latency_ms
)
VALUES (
    '22222222-2222-2222-2222-222222222222',
    'poc-v1',
    'FAC-2026-001',
    'Atelier du Nord SARL',
    850.00,
    'EUR',
    15.00,
    'Validation automatique recommandée',
    '{"invoice_number": "FAC-2026-001", "vendor_name": "Atelier du Nord SARL", "total_amount": 850.00, "currency": "EUR", "risk_score": 15.0}'::jsonb,
    'EN_ATTENTE',
    620
)
ON CONFLICT DO NOTHING;

INSERT INTO user_actions_log (user_id, document_id, action)
VALUES (
    '11111111-1111-1111-1111-111111111111',
    '22222222-2222-2222-2222-222222222222',
    'SEED_INITIAL_DATA'
);