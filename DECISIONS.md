# Architectural Decisions

This document explains the key architectural and technical decisions made during the implementation of the lender matching platform.

---

# 1. Policy-Driven Underwriting Architecture

## Decision

I designed the underwriting system to be policy-driven instead of hardcoding lender-specific logic directly into the application.

Lender requirements are normalized into structured policy objects stored in PostgreSQL.

---

## Why

This approach makes the system significantly more extensible.

New lenders or underwriting programs can be added without modifying the matching engine itself.

The evaluation engine simply reads structured policies and applies deterministic validation rules.

---

## Benefits

* scalable underwriting architecture
* easier lender onboarding
* cleaner separation of concerns
* reusable matching logic
* easier testing and maintenance

---

# 2. Manual Policy Normalization

## Decision

The provided lender PDF documents were manually normalized into structured JSON policy objects.

Policies are stored in data/normalized_policies.json and seeded into PostgreSQL at application startup.

The normalized policies are stored in:

```text id="1ezjlwm"
data/normalized_policies.json
```

---

## Why

The assignment emphasized underwriting evaluation and extensibility more than document parsing accuracy.

Building a fully reliable PDF extraction pipeline within the assignment timeframe would likely reduce focus on the core underwriting engine.

Manual normalization ensured:

* accurate policy interpretation
* consistent structure
* deterministic matching behavior

---

## Future Improvement

A future version could include:

* OCR processing
* PDF parsing pipelines
* AI-assisted policy extraction
* human validation workflows
* workflow status tracking (pending / completed / failed)

---

# 3. Structured Rules vs Flexible Metadata

## Decision

I separated underwriting rules into two categories:

### Structured deterministic rules

Stored in dedicated columns:

* minimum FICO
* minimum PayNet
* years in business
* amount limits
* state restrictions
* equipment restrictions

### Flexible lender-specific rules

Stored in:

```text id="5qz13u"
extra_rules
```

JSON metadata fields.

---

## Why

Some lender requirements are highly specialized and vary significantly between lenders.

Examples:

* trucking fleet size requirements
* bankruptcy discharge windows
* comparable debt requirements
* GPS requirements
* underwriting review conditions

Storing these in flexible metadata avoids overcomplicating the database schema while preserving future extensibility.

---

# 4. Matching Engine Isolation

## Decision

The underwriting evaluation logic was isolated into a dedicated matching engine service.

```text id="stny0d"
services/matching_engine.py
```

---

## Why

This keeps business logic independent from:

* FastAPI routes
* database access
* external services

---

## Benefits

* easier unit testing
* deterministic evaluation
* reusable underwriting logic
* cleaner architecture

---

# 5. Unit Testing Strategy

## Decision

The matching engine was tested using pure unit tests without database dependencies.

---

## Why

The underwriting engine is deterministic business logic and does not require database interaction to validate correctness.

Using isolated tests made validation:

* faster
* simpler
* deterministic

---

## Benefits

* fast test execution
* isolated business validation
* easier debugging
* reduced infrastructure complexity

---

# 6. Rejection Reason Transparency

## Decision

The system returns detailed rejection reasons and criterion-level evaluation results.

Example:

```json id="zh9i75"
{
  "criterion": "fico_score",
  "passed": false,
  "required": ">= 700",
  "actual": 640,
  "reason": "Minimum FICO required is 700, but applicant has 640"
}
```

---

## Why

Explainability is critical in underwriting systems.

Returning detailed reasoning improves:

* transparency
* debugging
* underwriting review workflows
* user understanding

---

# 7. Fit Score Calculation

## Decision

Fit scores are calculated based on the percentage of passed underwriting criteria.

---

## Why

This provides a simple deterministic ranking mechanism for lender matching.

---

## Future Improvement

Future versions could introduce weighted scoring models where some criteria are more important than others.

Example:

* FICO weighting
* debt exposure weighting
* industry risk weighting

---

# 8. Database Choice

## Decision

PostgreSQL was selected as the primary database.

---

## Why

PostgreSQL provides:

* strong JSON support
* reliable relational modeling
* scalability
* strong compatibility with underwriting-style structured data

---

# 9. SQLAlchemy Choice

## Decision

SQLAlchemy ORM was selected instead of SQLModel.

---

## Why

SQLAlchemy provides greater flexibility and explicit control over relationships, queries, and future scalability requirements.

This project benefits from more explicit ORM modeling due to the complexity of underwriting rules and future extensibility considerations.

---

# 10. Simplifications Made

To prioritize the core underwriting engine within the assignment timeframe, several simplifications were intentionally made.

Examples:

* manual PDF normalization instead of automated extraction
* deterministic rule evaluation only
* limited advanced underwriting logic
* no asynchronous workflow orchestration yet
* no authentication layer
* no lender admin UI yet

---

# 11. Future Improvements

Potential future improvements include:

* Hatchet workflow orchestration
* asynchronous underwriting pipelines
* retryable evaluation workflows
* policy versioning
* audit logs
* lender administration dashboard
* AI-assisted policy extraction
* weighted fit scoring
* automated document ingestion
* approval recommendation AI systems
* real-time underwriting pipelines
