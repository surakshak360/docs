# Surakshak360 Component & Repository Organization 📁

This document explains the codebase organization, service responsibilities, repository breakdown, and how microservices connect to form **Surakshak360**.

---

## 1. Directory & Service Decomposition

Surakshak360 is organized into modular service directories, each handling a distinct operational domain:

```
surakshak360/
├── backend/                # API Gateway & Supabase DB Bridge (Port 8000)
├── scam-intelligence/     # Text NLP, Audio Deepfake & URL Scanner (Port 8001)
├── vision/                # Currency Counterfeit, OCR & Image AI (Port 8002)
├── intelligence/          # Graph Fusion, Hotspots & Evidence Briefs (Port 8003)
├── frontend/              # Next.js 16 Turbopack Web Dashboard (Port 3000)
├── docs/                  # System documentation, architecture & test suite
├── start-services.py      # Microservice orchestrator launcher
└── test_*.py              # E2E integration test scripts
```

---

## 2. Microservice Responsibility Matrix

### 🟢 1. Backend Gateway (`backend/`)
- **Port**: `8000`
- **Role**: Master API Gateway & Cloud DB Bridge.
- **Key Modules**:
  - `app/api/v1/routes/auth.py`: JWT user registration, login, session validation.
  - `app/api/v1/routes/cases.py`: Case creation, status updates, evidence attachment.
  - `app/api/v1/deps.py`: Auth dependency injection supporting citizen, officer, and inter-service admin tokens.
  - `app/core/database.py`: Supabase Cloud DB client initializer.

### 🟡 2. Scam Intelligence (`scam-intelligence/`)
- **Port**: `8001`
- **Role**: NLP Text Analysis & Deepfake Voice Processing.
- **Key Modules**:
  - `app/api/routes/text.py`: Digital arrest pattern recognition, keyword weighting, threat scoring.
  - `app/api/routes/audio.py`: Librosa spectral feature extraction (MFCCs, Chroma, ZCR) for voice cloning detection.
  - `app/api/routes/url.py`: Phishing URL domain risk assessment.

### 🔵 3. Vision AI (`vision/`)
- **Port**: `8002`
- **Role**: Computer Vision, OCR & Forgery Inspection.
- **Key Modules**:
  - `app/api/routes/currency.py`: OpenCV Indian banknote template alignment & forgery scoring.
  - `app/api/routes/document.py`: Legal document & warrant OCR extraction via Tesseract.
  - `app/api/routes/qr.py`: Embedded UPI & URL QR code scanner.

### 🟣 4. Intelligence Engine (`intelligence/`)
- **Port**: `8003`
- **Role**: Graph Analytics, Cross-Case Linkage & Evidence Generation.
- **Key Modules**:
  - `app/services/graph_store.py`: In-memory NetworkX graph store implementing Neo4j entity schema.
  - `app/services/backend_client.py`: Queries `http://localhost:8000/v1/cases` with `service_token` to sync historical cases.
  - `app/services/fusion.py`: Multi-modal weighted risk fusion calculation.
  - `app/services/geospatial.py`: DBSCAN spatial crime hotspot clustering.
  - `app/services/evidence.py`: ReportLab court evidence PDF & JSON brief generator.

### 💻 5. Next.js Web Frontend (`frontend/`)
- **Port**: `3000`
- **Role**: Unified User Interface for Citizens & Law Enforcement.
- **Key Modules**:
  - `lib/api.ts`: Multi-service API client configured for ports 8000, 8001, 8002, 8003.
  - `components/shared/ai-scanner.tsx`: Multi-modal AI threat scanner tool.
  - `app/(dashboard)/officer/network/page.tsx`: Interactive Fraud Network Canvas.
  - `app/(dashboard)/officer/map/page.tsx`: Geospatial crime cluster map.
  - `components/officer/intelligence-fusion-panel.tsx`: Court evidence PDF/JSON generator panel.

---

## 3. How Repositories & Services Are Connected

```
                               ┌───────────────────────────┐
                               │  Next.js Frontend (3000)  │
                               └─────────────┬─────────────┘
                                             │
      ┌──────────────────────────────────────┼──────────────────────────────────────┐
      │ (api.backend)                        │ (api.scam / api.vision)               │ (api.intelligence)
      ▼                                      ▼                                      ▼
┌───────────────────────────┐  ┌───────────────────────────┐  ┌───────────────────────────┐
│ Backend Gateway (8000)    │  │ Scam (8001) & Vision (8002)│  │ Intelligence Engine (8003)│
└─────────────┬─────────────┘  └───────────────────────────┘  └─────────────┬─────────────┘
              │                                                             │
              │ ◄────────── GET /v1/cases (Bearer service_token) ───────────┤ (Sync Graph)
              ▼                                                             │
┌───────────────────────────┐                                               │
│ Supabase Cloud PostgreSQL │                                               │
└───────────────────────────┘                                               ▼
                                                              ┌───────────────────────────┐
                                                              │ NetworkX Fraud Graph      │
                                                              └───────────────────────────┘
```

1. **Frontend to Microservices**:
   - `lib/api.ts` defines dedicated sub-clients: `api.backend` (8000), `api.scam` (8001), `api.vision` (8002), `api.intelligence` (8003).
2. **Intelligence Engine to Backend Gateway Sync**:
   - During `/fuse` operations, `intelligence/app/services/backend_client.py` queries `http://localhost:8000/v1/cases` using an internal `service_token`.
   - The Backend Gateway recognizes `service_token` and grants `role: admin`, returning all historical cases across police stations to populate the Graph Store.

---

## 4. Test Suite & Verification Scripts

The system includes automated test suites across all tiers:

- **Microservice Orchestrator**: `python start-services.py`
- **Individual Microservices Verification**: `python test_individual_microservices.py`
- **Intelligence Engine Graph Verification**: `python test_intelligence_engine.py`
- **Supabase Cloud DB Verification**: `python test_supabase_integration.py`
- **Backend Unit Tests**: `python -m pytest backend/tests/`
- **Intelligence Unit Tests**: `pytest intelligence/tests/`
- **Frontend Build Validation**: `npm run build` in `frontend/`
