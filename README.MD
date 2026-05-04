# Lender Matching Platform

A policy-driven loan underwriting and lender matching platform built with FastAPI and PostgreSQL.

This system evaluates business loan applications against normalized lender underwriting policies extracted from real lender guideline documents.

---

# Features

* FastAPI backend
* PostgreSQL database
* Policy-driven underwriting engine
* Real lender guideline normalization
* Match scoring system
* Detailed rejection reasoning
* Structured underwriting criteria evaluation
* Extensible lender policy architecture
* JSON-based lender policy ingestion
* Unit tested matching engine
* RESTful APIs
* React + TypeScript frontend

---

# System Architecture

```text
User/Application
        ↓
FastAPI API Layer
        ↓
Underwriting Orchestrator
        ↓
Matching Engine
        ↓
Lender Policies (PostgreSQL)
        ↓
Eligibility Results + Fit Scoring
```

---

# Core Workflow

1. User submits a loan application
2. System loads normalized lender policies
3. Matching engine evaluates the application against each lender program
4. System calculates:

   * eligibility
   * fit score
   * rejection reasons
   * criteria evaluation details
5. Results are stored and returned

---

# Best Match Selection

Lenders are ranked by fit score after evaluation.

The top eligible lender program is considered the best match and is highlighted in the UI.

This allows users to quickly identify the most suitable lender based on their profile.

---

# Policy Normalization

Real lender guideline PDFs were manually normalized into structured policy objects.

Examples of normalized criteria:

* minimum FICO score
* minimum PayNet score
* years in business
* amount limits
* state restrictions
* industry exclusions
* equipment restrictions

More specialized lender-specific rules are stored in flexible `extra_rules` metadata fields.

---

# Tech Stack

## Backend

* FastAPI
* SQLAlchemy
* PostgreSQL
* Pydantic
* Pytest

## Frontend

* React
* TypeScript
* Tailwind CSS

## Database

* PostgreSQL 16

## Testing

* Pytest

---

# Project Structure

```text
lender-matching-platform/
│
├── backend/
│   ├── app/
│   │   ├── core/
│   │   ├── models/
│   │   ├── routes/
│   │   ├── schemas/
│   │   ├── services/
│   │   └── tests/
│   │
│   └── data/
│       └── normalized_policies.json
│
├── frontend/
│
├── docker-compose.yml
│
├── README.md
└── DECISIONS.md
```

---

# Database Setup

## Start PostgreSQL

```bash
docker compose up -d
```

---

# Environment Variables

Create:

```text
backend/.env
```

Example:

```env
DATABASE_URL=postgresql://postgres:postgres2402@localhost:5432/lender_matching
```

---

# Install Dependencies

## Backend

```bash
cd backend
pip install -r requirements.txt
```

## Frontend

```bash
cd frontend
npm install
```

---

# Run Application

## Backend

```bash
cd backend
uvicorn app.main:app --reload
```

Swagger docs:

```text
http://127.0.0.1:8000/docs
```

---

## Frontend

```bash
cd frontend
npm run dev
```

App available at:

```text
http://localhost:5173
```

---

# Frontend Features

* Loan application form
* Underwriting execution
* Matched and unmatched lenders display
* Fit score visualization
* Detailed rejection reasoning
* Expandable criteria evaluation
* Lender policy viewer

---

# API Endpoints

## Applications

```http
POST /applications
GET /applications
GET /applications/{id}
PUT /applications/{id}
DELETE /applications/{id}
```

---

## Lender Policies

```http
GET /lenders
```

---

## Underwriting

```http
POST /underwriting/run/{application_id}
GET /underwriting/applications/{application_id}/results
```

---

# Example Underwriting Response

```json
{
  "lender_name": "Stearns Bank",
  "program_name": "Tier 1",
  "eligible": false,
  "fit_score": 72.5,
  "reasons": [
    "Minimum FICO required is 725, but applicant has 680"
  ],
  "criteria_results": [
    {
      "criterion": "fico_score",
      "passed": false,
      "required": ">= 725",
      "actual": 680,
      "reason": "Minimum FICO required is 725, but applicant has 680"
    }
  ]
}
```

---

# Testing

Run tests:

```bash
cd backend
PYTHONPATH=. pytest
```

Expected result:

```text
4 passed
```

---

# Design Goals

* extensible underwriting engine
* policy-driven architecture
* deterministic lender evaluation
* explainable rejection reasoning
* separation of concerns
* testable business logic

---

# Simplifications

Due to time constraints, the following simplifications were made:

* Lender policies were manually normalized instead of building an automated PDF parsing pipeline
* Workflow orchestration with Hatchet was not implemented
* Fit scoring is deterministic and not weighted
* No authentication layer
* Lender policy editing is supported via API but not fully exposed in UI

These decisions allowed focusing on core underwriting logic, extensibility, and explainability.

---

# Future Improvements

* PDF ingestion pipeline
* OCR/document extraction
* async underwriting workflows with Hatchet
* weighted scoring models
* policy versioning
* lender admin UI
* audit logs
* retryable workflow orchestration
* approval recommendation AI layer

---
