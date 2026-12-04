# Architecture Système & Modélisation — SmartInvoice AI

## 1. Architecture en Couches & Flux
- **Frontend** : dépôt de factures (PDF/texte), suivi des statuts et affichage du `risk_score`.
- **Backend Métier (Contrôleur → Service → Repository)** : validation des requêtes, règles de gestion, orchestration avec le service IA et accès PostgreSQL.
- **Micro-Service IA (`ai-service/`)** : extraction structurée, validation stricte des données et mesure de latence.
- **Base de Données (PostgreSQL 16)** : persistance relationnelle (3NF) et stockage du JSON structuré (`JSONB`).

## 2. Diagramme Entité-Relation (ERD)

```mermaid
erDiagram
    USERS ||--o{ DOCUMENTS : "dépose (1,n)"
    DOCUMENTS ||--o{ AI_ANALYSES : "génère (1,n)"
    USERS ||--o{ USER_ACTIONS_LOG : "effectue (1,n)"
    DOCUMENTS ||--o{ USER_ACTIONS_LOG : "concerne (0,n)"

    USERS {
        uuid id PK
        varchar email UK
        varchar hashed_password
        varchar role
        timestamp created_at
    }

    DOCUMENTS {
        uuid id PK
        uuid user_id FK
        varchar file_name
        varchar file_path
        int file_size_bytes
        timestamp uploaded_at
    }

    AI_ANALYSES {
        uuid id PK
        uuid document_id FK
        varchar model_version
        varchar invoice_number
        varchar vendor_name
        numeric total_amount
        varchar currency
        numeric score
        varchar recommendation
        jsonb raw_output_json
        varchar status
        int latency_ms
        timestamp created_at
        timestamp updated_at
    }

    USER_ACTIONS_LOG {
        uuid id PK
        uuid user_id FK
        uuid document_id FK
        varchar action
        timestamp timestamp
    }