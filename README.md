# ClaimBack

**ClaimBack** audits rejected or short-settled Indian health insurance claims. A user uploads the insurer's rejection (or settlement) letter and the policy wording PDF; ClaimBack extracts key facts, checks them against policy clauses and IRDAI rules, verifies every quoted clause against the source PDF, and drafts an editable appeal pack.

> **Core principle:** The AI reads, code decides, and every quote is verified before the user sees it.

## Architecture Overview

- **Frontend:** Next.js (`frontend/`)
- **Backend:** FastAPI + SQLite (`backend/`)
- **Extraction:** PyMuPDF with OCR fallback and schema-validated LLM fact extraction (`backend/extraction/`)
- **Rule Engine:** Deterministic Python rules for IRDAI moratorium, pre-existing disease waiting period, and initial waiting period (`backend/rules/`)
- **Quote Verifier:** `rapidfuzz` candidate lookup + exact normalized match against source PDF pages (`backend/verifier/`)
- **Appeal Pack & Reminders:** Editable GRO appeal letter + Insurance Ombudsman annexure exported via WeasyPrint (`backend/pdf/`), plus escalation timeline reminders (`backend/scheduler/`)

## Documentation

See [docs/PRD.md](docs/PRD.md) for the full Product Requirements Document, team ownership, and PR plan.
