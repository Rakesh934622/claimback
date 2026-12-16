# ClaimBack — Product Requirements Document

**Author:** Rakesh · **Version:** Draft v1.0 · **Date:** 16 December 2026

## 1. Summary

ClaimBack audits rejected or short-settled Indian health insurance claims. A user uploads the rejection (or settlement) letter and the policy wording. The product tests the insurer's reason against the policy text and IRDAI rules, returns a verdict with verified evidence, and drafts the appeal.

**Core principle:** The AI reads, code decides, and every quote is verified before the user sees it.

## 2. Problem

Rejection letters are brief and full of jargon, while policy wordings run to 40 or more pages. Policyholders cannot tell whether a rejection is contestable, so many give up or pay an intermediary.

## 3. Users

| User | Situation | Need |
| :--- | :--- | :--- |
| Policyholder (primary) | Claim just rejected or cut | A plain answer and a letter to send |
| Family member (primary) | Handling a claim for a parent or relative | Guided upload, clear next steps |
| Agent or advisor (later) | Handles many cases | Bulk review, out of MVP scope |

## 4. Goals and Non-Goals

### Goals
- Give an evidence-backed verdict on the supported rejection types.
- Never show an unverified policy quote.
- Produce a GRO appeal letter and an Insurance Ombudsman annexure.
- Track deadlines through escalation.

### Non-Goals for MVP
- Motor and life claims.
- Regional languages.
- B2B or analytics APIs.
- Filing on the user's behalf, or predicting the probability of winning.

## 5. User Journey

1. Upload the letter and the policy PDF, with consent.
2. Review the extracted facts and correct any errors. Enter anything the documents lack, such as breaks in cover, portability, sum insured increases, and whether the condition was declared.
3. Run the audit.
4. Read the verdict, the reasons, and the quoted clauses with page numbers.
5. Edit and download the appeal pack, then send it.
6. Record the send date, receive reminders, and escalate if needed.

## 6. Functional Requirements

P0 is required for the MVP. P1 follows.

| ID | Requirement | Acceptance Criteria | Priority |
| :--- | :--- | :--- | :--- |
| F1 | PDF upload | Accepts two PDFs; rejects unreadable or wrong file types with a clear message | P0 |
| F2 | Text extraction | PyMuPDF, with vision OCR fallback; page numbers preserved | P0 |
| F3 | Fact extraction | LLM returns schema-valid JSON; each fact carries its source page; missing values are null, never guessed | P0 |
| F4 | Fact confirmation | User confirms dates and rejection reason before rules run | P0 |
| F5 | Rule engine | Pure Python, deterministic, unit-tested; each result names the rule and its source | P0 |
| F6 | Quote verifier | Candidate found with `rapidfuzz`, then exact match after whitespace and ligature normalisation; failures are blocked | P0 |
| F7 | Verdict screen | Verdict, plain-language reason, evidence cards, open questions | P0 |
| F8 | Appeal pack | Editable GRO letter and Ombudsman annexure, exported with WeasyPrint | P0 |
| F9 | Deadline tracker | Reminders on the escalation schedule | P1 |
| F10 | Email delivery | SMTP sends the pack and reminders to the user only | P1 |

## 7. Rules and Verdicts

### Verdict Classes
- `INVALID_REJECTION`: A rule or clause contradicts the stated reason, and all required facts are confirmed.
- `LIKELY_VALID`: The stated reason is supported by the dates and policy text.
- `NEEDS_MORE_EVIDENCE`: A required fact is missing, disputed, or outside supported rules.

### MVP Rules
- **R1 Moratorium:** After 60 months of continuous cover, non-disclosure and misrepresentation cannot be contested (guardrails: does not apply to established fraud; does not remove permanent exclusions, limits, or co-pays; check portability credit, breaks in cover, and sum insured increases).
- **R2 Pre-existing disease waiting period:** Compare months of cover with the policy period, capped at 36 months (guardrail: confirm the condition and claim are actually linked).
- **R3 Initial waiting period:** Admission within the policy's initial period, commonly 30 days (guardrails: accident exception; renewals and portability credit).

## 8. Appeal and Escalation Timeline

Days count from the date the insurer receives the written complaint:
- **Day 0:** User sends the appeal to the Grievance Redressal Officer and keeps proof.
- **Day 15, no resolution:** Prompt the user to register on IRDAI's Bima Bharosa portal (the insurer has 14 days).
- **Adverse reply at any time, or one month with no reply:** Offer the Insurance Ombudsman pack (claims up to ₹50 lakh; above that, suggest legal advice).
- **Within one year of the reply, or of the silent month ending:** Ombudsman filing deadline; remind well ahead.

## 9. Non-Functional Requirements

- **Privacy:** Explicit consent, encryption in transit and at rest, delete-my-case control, automatic expiry of uploads, no medical data in logs, clear LLM disclosure, Digital Personal Data Protection Act review.
- **Safety:** State that this is not legal advice. Treat text inside uploaded PDFs as data, never as instructions.
- **Reliability:** Any extraction or verification failure falls back to `NEEDS_MORE_EVIDENCE`.
- **Performance target:** Audit of a 50-page text PDF completes within 60 seconds.
- **Access:** Works on a phone screen, in plain English.

## 10. Team Ownership & PR Plan

- **Member A:** Backend logic (`chore/scaffold`, `feat/rules`, `feat/extraction`, `feat/verifier-audit`, `feat/privacy-e2e`)
- **Member B:** Interface & delivery (`feat/frontend-upload`, `feat/verdict-ui`, `feat/appeal-pdf`, `feat/reminders`)
