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
# MSME Sahayak AI — Development Roadmap

## Project goal

Build a voice-first Government Interface Navigator for one prescribed Indian MSME journey: Udyam Registration. It will gather business facts, identify missing information, explain requirements using official sources, prepare a document checklist and mock submission or escalation, and produce an auditable readiness pack.

The prototype must not submit information to a real government service, claim that an application was approved, or present uncertain eligibility as confirmed.

## Current starting point

The project currently has a Flask prototype with a browser interface, Udyam readiness flow, Hindi/English/Hinglish voice input, basic fact extraction, upload checks, conflict flags, requirement statuses, PDF report generation, and six selectable designs.

The planned React, FastAPI, and PostgreSQL stack is a target architecture, not the current implementation. Phase 2 should include a deliberate migration plan and preserve a runnable demo while the target stack is built.

## Phase 1: Research and Planning
**Duration: Days 1–4**

- Review EY Techathon 7.0 Problem Statement 3 and agree the scope is Udyam Registration only.
- Collect and record official government material, publication dates, source URLs, and relevant sections.
- Create fictional MSME profiles covering normal, missing-data, changed-fact, ambiguous, and ineligible scenarios.
- Identify required business facts, eligibility conditions, documents, prerequisites, and escalation cases.
- Map the end-to-end voice, document, review, and mock-report workflow.
- Design the target architecture, data model, privacy boundaries, and migration from the current Flask prototype.

**Output:** Research and source register, fictional profiles, workflow diagram, and target architecture.

**Exit check:** Every proposed regulatory rule has an official source or is explicitly marked unresolved.

## Phase 2: UI/UX and Backend
**Duration: Days 5–10**

- Design the landing page, business profile intake, guided dashboard, evidence review, and readiness pack views.
- Build the React frontend and accessible responsive interaction states.
- Develop the FastAPI backend and PostgreSQL data model for profiles, workflow state, evidence metadata, and audit history.
- Implement API contracts, validation, error handling, and session persistence.
- Implement document upload with file type and size limits and a safe storage strategy.
- Connect the UI and backend while retaining a runnable demo during migration.

**Output:** Working frontend and backend with persisted business profile and workflow state.

**Exit check:** A user can create a fictional profile, resume the workflow, upload evidence, and see an auditable state.

## Phase 3: AI and Voice Integration
**Duration: Days 11–17**

- Integrate Azure OpenAI through a replaceable service adapter and environment-based configuration.
- Implement Hindi and English voice input and a Hinglish interaction mode.
- Add text-to-speech for key prompts and confirmations, with a text fallback.
- Extract structured business information from speech and user-provided documents.
- Ask targeted clarification questions when required information is missing or uncertain.
- Require confirmation for sensitive or low-confidence extracted facts.
- Keep model-generated explanations separate from deterministic eligibility rules.

**Output:** Voice-first assistant that supports Hindi, English, and Hinglish and gathers business facts.

**Exit check:** Low-confidence speech or extraction is confirmed or escalated rather than silently accepted.

## Phase 4: Regulatory Intelligence
**Duration: Days 18–25**

- Build a versioned knowledge base from official government material.
- Implement retrieval with FAISS and show source references alongside explanations.
- Add OCR and document text extraction for supported uploads.
- Implement deterministic eligibility and pathway rules independently of model-generated text.
- Generate a business-specific document checklist.
- Mark each requirement as applicable, conditional, inapplicable, or unresolved.
- Record the source, effective date, and rule version behind each determination.

**Output:** Regulatory intelligence engine with source-grounded requirements and a transparent pathway.

**Exit check:** Missing facts or unsupported source material produce an unresolved state or human clarification, not a guessed conclusion.

## Phase 5: Reports and Human Escalation
**Duration: Days 26–32**

- Draft a mock government application using only confirmed facts.
- Identify missing information, prerequisites, and supporting documents.
- Detect and preserve conflicting values from speech, profile entries, and documents.
- Provide a human/authority escalation path for ambiguous requirements or eligibility.
- Generate a PDF readiness decision pack with sources, statuses, unresolved issues, and audit trail.
- Maintain an auditable activity history for changes, confirmations, and report generation.

**Output:** Complete regulatory-readiness decision pack and mock submission or escalation.

**Exit check:** Conflicts cannot be silently overwritten; reports clearly state they are mock-only and do not indicate approval.

## Phase 6: Testing and Final Submission
**Duration: Days 33–42**

- Test the end-to-end flow in Hindi, English, and Hinglish.
- Test changed business information and verify the applicable pathway is recomputed.
- Test missing, unreadable, unsupported, oversized, and conflicting documents.
- Test ambiguous eligibility, unmet requirements, and human escalation.
- Evaluate speech and document extraction with a documented test set and disclose failures.
- Measure response latency, model/API usage, OCR cost, and estimated operating costs.
- Prepare the presentation, runnable prototype, test report, and live or recorded demonstration.

**Output:** Final runnable prototype, testing and limitations report, presentation, and demonstration.

**Exit check:** Demonstration covers a normal case, changed facts, missing documents, a conflict, an unmet requirement, and an escalation. No real government submission is made.

## Demonstration scenarios

1. Complete a fictional profile with all required facts and show its readiness pack.
2. Change investment or turnover and show the classification/pathway being recalculated.
3. Omit a required fact or document and show the workflow asking for it.
4. Upload evidence that conflicts with a previously confirmed value and show review escalation.
5. Provide an ambiguous or unmet requirement and show an unresolved status and mock escalation.

## Evaluation measures

Record a baseline and results for:

- Correct extraction of business facts and confidence/confirmation rate
- Correct pathway and requirement status on reviewed test cases
- Contradiction detection and escalation rate
- Hindi, English, and Hinglish speech performance under declared conditions
- Workflow completion, error rate, and response latency
- Cost per completed readiness pack, including speech, model, OCR, and infrastructure
- Count of real submissions and unsupported approval claims (target: zero)

## Key safeguards

- Use fictional or masked data in demos and test fixtures.
- Do not log raw Aadhaar, PAN, or bank identifiers.
- Treat official sources and rules as versioned data with freshness checks.
- Keep deterministic decisions separate from generated explanations.
- Escalate conflicting, low-confidence, or unclear cases.
- Keep all outputs mock-only; do not connect an application submission action.
