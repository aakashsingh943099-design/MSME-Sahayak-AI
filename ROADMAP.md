# MSME Sahayak AI — Short Roadmap

**GitHub:** [@aakashsingh943099-design](https://github.com/aakashsingh943099-design)  
**Project repository:** [MSME-Sahayak-AI](https://github.com/aakashsingh943099-design/MSME-Sahayak-AI)

**Goal:** Build a voice-first Udyam Registration navigator that prepares an evidence-based readiness pack and mock application or escalation. It will not submit real applications or claim approval.

| Phase | Schedule | Main work | Deliverable |
|---|---|---|---|
| 1. Research and planning | Days 1–4 | Review EY challenge, official sources, fictional MSME profiles, rules, workflow, and architecture. | Research summary, workflow, architecture |
| 2. UI/UX and backend | Days 5–10 | Build React UI, FastAPI APIs, PostgreSQL persistence, profiles, and secure document intake. | Connected frontend and backend |
| 3. AI and voice | Days 11–17 | Add Azure OpenAI adapter, Hindi/English/Hinglish voice, speech output, fact extraction, and clarification. | Voice-first assistant |
| 4. Regulatory intelligence | Days 18–25 | Ground requirements in official material, add FAISS retrieval, OCR, deterministic rules, and status-based checklists. | Source-grounded pathway and checklist |
| 5. Reports and escalation | Days 26–32 | Detect missing/conflicting evidence, draft mock submissions, escalate uncertainty, and generate auditable PDFs. | Readiness pack and mock submission/escalation |
| 6. Testing and submission | Days 33–42 | Test languages, changed facts, missing documents, ambiguity, escalation, latency, and cost; prepare presentation/demo. | Runnable prototype, test report, presentation, demo |

## Success checks

- Handle normal, changed-fact, incomplete, conflicting, and unresolved scenarios.
- Label requirements as applicable, conditional, inapplicable, or unresolved, with source references.
- Escalate low-confidence or ambiguous cases instead of guessing.
- Report latency, extraction quality, and estimated operating costs.
- Make zero real government submissions and zero approval claims.

## Current baseline

The existing prototype uses Flask with a browser UI, voice input, basic extraction, document checks, workflow tracking, PDF generation, and six visual designs. The React/FastAPI/PostgreSQL stack above is the planned target.
