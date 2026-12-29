-- SQLite-compatible roadmap data for MSME Sahayak AI.

CREATE TABLE IF NOT EXISTS project_metadata (
    project_key TEXT PRIMARY KEY,
    github_id TEXT NOT NULL,
    repository_url TEXT NOT NULL,
    goal TEXT NOT NULL
);

INSERT OR REPLACE INTO project_metadata
    (project_key, github_id, repository_url, goal)
VALUES
    ('msme-sahayak-ai',
     'aakashsingh943099-design',
     'https://github.com/aakashsingh943099-design/MSME-Sahayak-AI',
     'Guide a fictional Indian MSME through Udyam registration readiness and produce a source-backed checklist, mock submission or escalation, and auditable PDF pack.');

CREATE TABLE IF NOT EXISTS roadmap_phases (
    phase_no INTEGER PRIMARY KEY,
    phase_name TEXT NOT NULL,
    day_start INTEGER NOT NULL,
    day_end INTEGER NOT NULL,
    work_summary TEXT NOT NULL,
    deliverable TEXT NOT NULL,
    CHECK (phase_no BETWEEN 1 AND 6),
    CHECK (day_start > 0 AND day_end >= day_start)
);

INSERT OR REPLACE INTO roadmap_phases
    (phase_no, phase_name, day_start, day_end, work_summary, deliverable)
VALUES
    (1, 'Research and scope', 1, 4,
     'Review EY challenge; confirm Udyam only; gather official sources, rules, documents, fictional profiles, edge cases, privacy needs, workflow, and architecture.',
     'Source register, workflow, and architecture'),
    (2, 'UI, API, and data', 5, 10,
     'Build responsive React UI with six designs, FastAPI backend, PostgreSQL profiles and workflow, and secure evidence upload.',
     'Connected app with persisted profiles and workflow'),
    (3, 'AI and voice', 11, 17,
     'Integrate Azure OpenAI; support Hindi, English, and Hinglish speech input/output; extract facts; ask for missing details and confirm uncertain values.',
     'Voice-first intake and clarification'),
    (4, 'Documents and regulatory rules', 18, 25,
     'Analyze images and documents with validation/OCR; retrieve official guidance using FAISS; apply deterministic rules; create source-backed requirements and checklists.',
     'Evidence-grounded pathway and requirement statuses'),
    (5, 'Validation, escalation, and reports', 26, 32,
     'Detect missing, conflicting, ambiguous, or unmet requirements; track evidence and changes; escalate uncertainty; draft mock submission; generate auditable PDF.',
     'Mock submission or escalation and readiness pack'),
    (6, 'Testing and final demo', 33, 42,
     'Test languages, changed facts, missing/invalid documents, conflicts, ambiguity, and escalation; measure quality, latency, and costs; prepare presentation/demo.',
     'Runnable prototype, evaluation report, presentation, and demo');

CREATE TABLE IF NOT EXISTS project_requirements (
    requirement_id TEXT PRIMARY KEY,
    category TEXT NOT NULL,
    requirement TEXT NOT NULL
);

INSERT OR REPLACE INTO project_requirements
    (requirement_id, category, requirement)
VALUES
    ('journey', 'Scope', 'Support one prescribed journey: Udyam registration.'),
    ('official-grounding', 'Regulatory', 'Use official sources; show references and keep eligibility rules deterministic.'),
    ('business-intake', 'Workflow', 'Collect business facts, ask for missing information, and recalculate when facts change.'),
    ('voice-languages', 'AI and voice', 'Support Hindi, English, and Hinglish voice/text, with clear prompts and confirmations.'),
    ('document-analysis', 'Evidence', 'Analyze images and PDFs; validate evidence and extract facts with uncertainty disclosed.'),
    ('conflict-detection', 'Evidence', 'Detect incomplete, changed, or conflicting information; preserve conflicts for review.'),
    ('checklist-status', 'Regulatory', 'Generate a tailored document checklist with applicable, conditional, inapplicable, and unresolved statuses.'),
    ('human-escalation', 'Safety', 'Escalate ambiguous eligibility, unmet requirements, and low-confidence evidence.'),
    ('decision-pack', 'Reports', 'Generate mock submission/escalation, audit trail, and PDF readiness pack.'),
    ('evaluation', 'Testing', 'Test changed facts, missing documents, language performance, latency, and operating costs.'),
    ('mock-only', 'Authority boundary', 'Never submit to government or claim registration approval.');

SELECT phase_no, phase_name, day_start, day_end, work_summary, deliverable
FROM roadmap_phases
ORDER BY phase_no;

SELECT requirement_id, category, requirement
FROM project_requirements
ORDER BY category, requirement_id;
