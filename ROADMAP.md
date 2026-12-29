# MSME Sahayak AI — Roadmap

**GitHub:** [@aakashsingh943099-design](https://github.com/aakashsingh943099-design)  
**Repository:** [MSME-Sahayak-AI](https://github.com/aakashsingh943099-design/MSME-Sahayak-AI)  
**Goal:** Guide a fictional Indian MSME through Udyam registration readiness and produce a source-backed checklist, mock submission or escalation, and auditable PDF pack.

## Delivery plan

1. **Research and scope — Days 1–4**  
   Review EY Problem Statement 3; confirm Udyam as the only journey; gather official sources, rules, document requirements, fictional business profiles, edge cases, and privacy needs.  
   **Deliverable:** Source register, workflow, architecture.

2. **UI, API, and data — Days 5–10**  
   Build the responsive React UI (six design options), FastAPI backend, PostgreSQL profile/workflow storage, and secure evidence upload.  
   **Deliverable:** Connected app with persistent business profiles and workflow.

3. **AI and voice — Days 11–17**  
   Integrate Azure OpenAI; support Hindi, English, and Hinglish speech input/output; extract business facts; ask for missing details and confirm uncertain values.  
   **Deliverable:** Voice-first intake and clarification.

4. **Documents and regulatory rules — Days 18–25**  
   Analyze photos and documents with image checks/OCR; retrieve official guidance with FAISS; apply deterministic eligibility rules; explain requirements and build a tailored checklist with applicable, conditional, inapplicable, and unresolved statuses.  
   **Deliverable:** Evidence-grounded pathway and requirements.

5. **Validation, escalation, and reports — Days 26–32**  
   Detect missing, conflicting, ambiguous, or unmet requirements; track changes and evidence; escalate uncertain cases; draft a mock application/escalation; generate an auditable PDF decision pack.  
   **Deliverable:** Review-ready mock submission and readiness report.

6. **Testing and final demo — Days 33–42**  
   Test all three language modes, changed facts, missing/invalid documents, conflicts, ambiguous eligibility, unmet requirements, and escalation; measure accuracy, latency, and cost; prepare presentation and live/recorded demo.  
   **Deliverable:** Runnable prototype, evaluation report, presentation, demo.

## Completion checks

- Correctly request missing business facts and supporting documents.
- Ground regulatory explanations and pathway decisions in official sources and deterministic rules.
- Recalculate the pathway when business facts change.
- Preserve conflicts for review; escalate uncertainty rather than guessing.
- Never submit to government or claim registration approval.

## Current prototype

The current app is a Flask prototype with browser UI, voice input, basic extraction, image/PDF checks, workflow tracking, PDF generation, and six designs. React, FastAPI, PostgreSQL, Azure OpenAI, and FAISS are planned upgrades.
