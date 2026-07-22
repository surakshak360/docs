# Surakshak360 Technical Architecture 🏛️

This document details the workflow architecture, multi-modal feature extraction pipelines, graph fusion algorithms, geospatial clustering engines, and database schemas powering **Surakshak360**.

---

## 1. High-Level Architecture Overview

Surakshak360 implements a decoupled **Microservice Ecosystem** communicating via REST APIs and shared token authentication.

```mermaid
graph TD
    Client["Next.js Web Frontend (Port 3000)"]
    
    subgraph "Core Microservice Tier"
        Gateway["Backend Gateway (Port 8000)\nFastAPI + Supabase DB"]
        ScamIntel["Scam Intelligence Service (Port 8001)\nNLP + Audio Spectral + URL"]
        VisionAI["Vision AI Service (Port 8002)\nOCR + OpenCV Forgery + QR"]
        IntelFusion["Intelligence Fusion Engine (Port 8003)\nGraph Store + Hotspots + Evidence PDF"]
    end

    subgraph "Database & Storage Tier"
        Supabase["Supabase Cloud Database\n(public.users, public.cases, public.evidence)"]
        GraphStore["NetworkX / Neo4j Graph Store\n(Entities & Relationships)"]
    end

    Client -->|1. Auth & Case CRUD| Gateway
    Client -->|2. Direct AI Scan| ScamIntel
    Client -->|3. Direct AI Scan| VisionAI
    Client -->|4. Graph & Hotspot Queries| IntelFusion

    Gateway <-->|Sync Historical Cases| Supabase
    IntelFusion -->|5. Inter-Service Sync| Gateway
    IntelFusion <-->|Maintain Fraud Graph| GraphStore
```

---

## 2. Multi-Modal Intelligence Pipelines

### A. Scam Intelligence Pipeline (Port 8001)
- **Text & Digital Arrest Inspection (`/text`)**:
  - Uses regex and NLP keyword weightings to detect authority impersonation ("CBI", "Police", "Aadhaar", "Money Laundering", "Digital Arrest", "Warrant").
  - Computes a normalized Digital Arrest Threat Score between `0.0` and `1.0`.
  - Supports Indic language detection and translation fallback.
- **Audio Deepfake Inspection (`/audio`)**:
  - Extracts spectral audio features via Librosa: **MFCCs** (Mel-Frequency Cepstral Coefficients), **Chroma STFT**, **Spectral Centroid**, **Spectral Rolloff**, and **Zero Crossing Rate (ZCR)**.
  - Detects acoustic synthetic artifacts and voice cloning frequency anomalies.
- **Phishing URL Scanner (`/url`)**:
  - Parses domain age, TLD suspicion, homograph attacks, and similarity to legitimate banking domains (e.g. `sbi-netbanking-verify.net`).

### B. Vision AI Pipeline (Port 8002)
- **Counterfeit Currency Verification (`/currency`)**:
  - Uses **OpenCV** image processing for alignment, illumination normalization, and edge detection.
  - Extracts currency serial numbers using **Tesseract OCR**.
  - Calculates Structural Similarity Index (SSIM) and forgery suspicion scores against genuine Indian banknote templates.
- **Fake Warrant / Document Inspection (`/document`)**:
  - Scans official seals, signatures, typography consistency, and layout tampering indicators.
- **QR Code Inspection (`/qr`)**:
  - Decodes embedded UPI strings, payment handles, and malicious redirect links.

---

## 3. Intelligence Fusion & Fraud Network Engine (Port 8003)

### A. NetworkX & Neo4j-Ready Graph Schema
The Graph Store (`app/services/graph_store.py`) models crime syndicates as an entity relationship graph:

#### Node Types
- `:Person` (Name, ID)
- `:Account` (Bank Account, UPI ID)
- `:PhoneNumber` (Mobile Number)
- `:Device` (IMEI, MAC Address)
- `:IPAddress` (IPv4 / IPv6)
- `:Case` (Case ID)
- `:Location` (District, State)
- `:ScamTemplate` (Digital Arrest, OTP Fraud)

#### Relationship Types
- `(:Person)-[:OWNS]->(:Account)`
- `(:Person)-[:USES]->(:PhoneNumber)`
- `(:PhoneNumber)-[:CALLS]->(:Person)`
- `(:Case)-[:INVOLVES]->(:Entity)`
- `(:Case)-[:MATCHES]->(:ScamTemplate)`
- `(:Case)-[:OCCURRED_AT]->(:Location)`

### B. Cross-Case Linkage & Fusion Math
When a new case or evidence artifact is submitted, `POST /fuse` executes:
1. **Indicator Extraction**: Pulls phone numbers, bank accounts, UPI handles, and IPs from the incoming report.
2. **Graph Correlation**: Queries historical cases sharing identical entities using Breadth-First Traversal (BFS).
3. **Deterministic Weighted Risk Fusion**:
   $$S_{\text{overall}} = w_{\text{scam}} \cdot S_{\text{scam}} + w_{\text{vision}} \cdot S_{\text{vision}} + w_{\text{graph}} \cdot S_{\text{graph}}$$
   where
    - $w_{\text{scam}} = 0.40$
    - $w_{\text{vision}} = 0.35$
    - $w_{\text{graph}} = 0.25$

---

## 4. Geospatial Hotspot Clustering (DBSCAN)

The Hotspots service (`app/services/geospatial.py`) clusters spatial crime incidents:
- Uses **Density-Based Spatial Clustering of Applications with Noise (DBSCAN)** with Earth surface Haversine metric.
- Groups incidents within a specified radius (e.g. $\epsilon = 5\,\text{km}$, $\text{min\_samples} = 2$).
- Computes cluster centroids, threat risk levels (`CRITICAL`, `HIGH`, `MEDIUM`), and primary crime tactics per district.

---

## 5. Court Evidence Brief Generator (PDF & JSON)

The Evidence module (`app/services/evidence.py`) produces legal briefs for judicial proceedings:
- **PDF Brief (ReportLab)**:
  - Formatted heading with Surakshak360 crest and verification QR code.
  - Executive case summary, reporter metadata, and risk score indicator bar.
  - Linked historical case list and extracted fraud indicators (phone/account/UPI).
  - Actionable 3-tier recommendation engine:
    - **Citizen**: Defensive financial security steps.
    - **Officer**: Statutory frozen accounts and notice issuance.
    - **Analyst**: Graph expansion queries and sub-network inspection.
- **JSON Package**: Machine-readable JSON metadata payload containing complete graph nodes, edge lists, and model confidence scores.

---

## 6. Supabase Cloud DB Schema

When active, the Backend Gateway (`http://localhost:8000`) persists data in Supabase Cloud PostgreSQL:

```sql
-- Users Table
CREATE TABLE public.users (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  email TEXT UNIQUE NOT NULL,
  phone TEXT,
  password_hash TEXT NOT NULL,
  role TEXT DEFAULT 'citizen',
  language TEXT DEFAULT 'en',
  is_verified BOOLEAN DEFAULT true,
  created_at TIMESTAMPTZ DEFAULT now(),
  last_login TIMESTAMPTZ DEFAULT now()
);

-- Cases Table
CREATE TABLE public.cases (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  reporter_id TEXT NOT NULL,
  type TEXT NOT NULL,
  status TEXT DEFAULT 'new',
  priority TEXT DEFAULT 'high',
  source TEXT DEFAULT 'web',
  summary TEXT,
  risk_score FLOAT DEFAULT 0.0,
  location JSONB,
  assigned_officer TEXT,
  created_at TIMESTAMPTZ DEFAULT now(),
  updated_at TIMESTAMPTZ DEFAULT now()
);

-- Evidence Table
CREATE TABLE public.evidence (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  case_id TEXT NOT NULL,
  type TEXT NOT NULL,
  file_name TEXT,
  text_content TEXT,
  ml_results JSONB,
  intelligence_output JSONB,
  created_at TIMESTAMPTZ DEFAULT now()
);
```
