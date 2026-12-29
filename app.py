import io
import os
import re
import time
import uuid
from datetime import datetime

from flask import Flask, jsonify, render_template, request, send_file

try:
    from PIL import Image, ImageStat
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False

try:
    from pypdf import PdfReader
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False

try:
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.platypus import Paragraph, Spacer, Table, TableStyle, SimpleDocTemplate
    REPORTLAB_AVAILABLE = True
except ImportError:
    REPORTLAB_AVAILABLE = False


app = Flask(__name__)
sessions = {}
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024

CHECKLIST = [
    {"id": "business_name", "label": "Business name and address", "prompt": "Share the legal business name and address.", "required": True},
    {"id": "org_type", "label": "Ownership and entity type", "prompt": "Is this a proprietorship, partnership, LLP, private limited company or HUF?", "required": True},
    {"id": "aadhaar", "label": "Aadhaar-linked proprietor details", "prompt": "Share the Aadhaar number and owner's name. Use a demo or masked value.", "required": True},
    {"id": "pan", "label": "PAN details", "prompt": "Share the PAN number and confirm it belongs to the business or proprietor.", "required": True},
    {"id": "investment", "label": "Plant and machinery investment", "prompt": "Enter the investment amount in lakh rupees.", "required": True},
    {"id": "turnover", "label": "Annual turnover", "prompt": "Enter the annual turnover in lakh rupees.", "required": True},
    {"id": "bank", "label": "Bank and activity details", "prompt": "Enter the bank account or IBAN-style demo account number and main business activity.", "required": True},
    {"id": "documents", "label": "Evidence review and readiness", "prompt": "Upload PAN/Aadhaar/bank evidence or confirm missing documents for escalation.", "required": True},
]

OFFICIAL_SOURCES = [
    ("Udyam Registration portal", "https://udyamregistration.gov.in/UdyamRegistration.aspx"),
    ("MSME Ministry Udyam pages", "https://msme.gov.in/entrepreneurs"),
    ("MSME classification notification", "https://www.pib.gov.in/PressReleasePage.aspx?PRID=2122438"),
]


def new_session():
    session = {
        "id": str(uuid.uuid4()),
        "created_at": datetime.utcnow().isoformat() + "Z",
        "task": "Udyam Registration Readiness",
        "step": 0,
        "language": "hi-IN",
        "values": {},
        "evidence": [],
        "issues": [],
        "audit": [],
        "requirements": [],
        "started_at": time.time(),
    }
    sessions[session["id"]] = session
    add_audit(session, "session_created", "Mock Udyam registration readiness journey started")
    return session


def add_audit(session, action, details):
    session["audit"].append({
        "time": datetime.utcnow().isoformat() + "Z",
        "action": action,
        "details": details,
    })


def get_or_create_session():
    session_id = request.headers.get("X-Session-ID")
    if session_id and session_id in sessions:
        return sessions[session_id]
    return new_session()


def extract_field(text, field):
    lower = text.lower()
    if field == "aadhaar":
        match = re.search(r"\b[2-9]\d{3}\s?\d{4}\s?\d{4}\b", text)
        return re.sub(r"\s+", "", match.group(0)) if match else None
    if field == "pan":
        match = re.search(r"\b[A-Z]{5}[0-9]{4}[A-Z]\b", text.upper())
        return match.group(0) if match else None
    if field == "investment":
        match = re.search(r"(?:investment|machine|machinery)[^0-9]{0,20}([0-9]+(?:\.[0-9]+)?)(?:\s*(?:lakh|lakhs|crore))?", lower)
        if match:
            amount = float(match.group(1))
            return amount * 100 if re.search(r"crore", match.group(0)) else amount
    if field == "turnover":
        match = re.search(r"(?:turnover|sales)[^0-9]{0,20}([0-9]+(?:\.[0-9]+)?)(?:\s*(?:lakh|lakhs|crore))?", lower)
        if match:
            amount = float(match.group(1))
            return amount * 100 if re.search(r"crore", match.group(0)) else amount
    if field == "bank":
        match = re.search(r"\b\d{9,18}\b", text)
        return match.group(0) if match else None
    if field == "org_type":
        for label in ("proprietorship", "sole proprietorship", "partnership", "llp", "private limited", "huf"):
            if re.search(r"\b" + re.escape(label) + r"\b", lower):
                return "Sole Proprietorship" if "proprietorship" in label else label.upper()
    if field == "business_name":
        match = re.search(r"(?:business|firm|company)\s+(?:name\s+)?(?:is|:)?\s*(.{3,80}?)(?:[,.]|\s+at\s+|$)", text, re.I)
        return match.group(1).strip() if match else None
    return None


def classify_msmse(investment_lakh, turnover_lakh):
    try:
        investment = float(investment_lakh)
        turnover = float(turnover_lakh)
    except (TypeError, ValueError):
        return "Unresolved", "Investment or turnover is missing or invalid."

    if investment <= 250 and turnover <= 1000:
        return "Micro", None
    if investment <= 2500 and turnover <= 10000:
        return "Small", None
    if investment <= 12500 and turnover <= 50000:
        return "Medium", None
    return "Outside MSME limits or unresolved", "The provided limits exceed the configured MSME classification bands. Escalate for official clarification."


def recompute_requirements(session):
    values = session["values"]
    requirements = [
        {"name": "Aadhaar of the authorized proprietor/promoter", "status": "Applicable", "source": OFFICIAL_SOURCES[0][1]},
        {"name": "Valid PAN linked to the applicant", "status": "Applicable", "source": OFFICIAL_SOURCES[0][1]},
        {"name": "Bank account details", "status": "Applicable", "source": OFFICIAL_SOURCES[0][1]},
        {"name": "Main business activity and NIC code", "status": "Applicable", "source": OFFICIAL_SOURCES[0][1]},
    ]
    org = str(values.get("org_type", "")).lower()
    if org and org not in ("", "sole proprietorship"):
        requirements.append({"name": "Entity PAN and incorporation or registration document", "status": "Conditional", "source": OFFICIAL_SOURCES[1][1]})
    else:
        requirements.append({"name": "Entity incorporation document", "status": "Inapplicable", "source": OFFICIAL_SOURCES[1][1]})

    turnover = values.get("turnover")
    if turnover is not None:
        try:
            if float(turnover) > 400:
                requirements.append({"name": "GSTIN where GST registration is applicable", "status": "Conditional", "source": OFFICIAL_SOURCES[1][1]})
            else:
                requirements.append({"name": "GSTIN", "status": "Unresolved", "source": OFFICIAL_SOURCES[1][1]})
        except ValueError:
            requirements.append({"name": "GSTIN", "status": "Unresolved", "source": OFFICIAL_SOURCES[1][1]})
    else:
        requirements.append({"name": "GSTIN", "status": "Unresolved", "source": OFFICIAL_SOURCES[1][1]})

    session["requirements"] = requirements


def contradiction_risk(text):
    lower = text.lower()
    contradiction_markers = [
        ("aadhaar" in lower and "not" in lower),
        ("pan" in lower and "missing" in lower),
        ("gst" in lower and "not applicable" in lower and "required" in lower),
        ("changed" in lower and "from" in lower),
    ]
    if any(contradiction_markers):
        return "Conflicting or changed business information requires confirmation before the pathway is finalized."
    return None


def evidence_conflict(session, field, value):
    existing = session["values"].get(field)
    if existing is not None and str(existing).strip() != str(value).strip():
        issue = f"Conflicting {field.replace('_', ' ')}: existing '{existing}' differs from document or voice value '{value}'."
        return issue
    return None


def update_workflow_step(session):
    for index, check in enumerate(CHECKLIST):
        if check["id"] not in session["values"]:
            session["step"] = index
            return
    session["step"] = len(CHECKLIST)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/health")
def health():
    return jsonify({
        "status": "success",
        "message": "Government Interface Navigator is running",
        "capabilities": ["voice_text", "image_validation", "pdf_analysis", "workflow_tracking", "pdf_report"],
    })


@app.route("/api/session", methods=["POST"])
def create_session():
    session = new_session()
    recompute_requirements(session)
    return jsonify({
        "session_id": session["id"],
        "task": session["task"],
        "step": session["step"],
        "current_check": CHECKLIST[0],
        "values": session["values"],
        "issues": session["issues"],
        "evidence": session["evidence"],
        "audit": session["audit"],
        "requirements": session["requirements"],
        "completed": False,
    })


@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}
    message = (data.get("message") or "").strip()
    if not message:
        return jsonify({"status": "error", "message": "Please enter a business fact."}), 400

    session = get_or_create_session()
    session["language"] = data.get("language", session["language"])
    add_audit(session, "spoken_or_typed_note", message)

    extracted = False
    for field in ("aadhaar", "pan", "investment", "turnover", "bank", "org_type", "business_name"):
        value = extract_field(message, field)
        if value is not None:
            conflict = evidence_conflict(session, field, value)
            if conflict:
                session["issues"].append(conflict)
                add_audit(session, "evidence_conflict", conflict)
                if field not in ("aadhaar", "pan", "bank", "business_name"):
                    session["values"][field] = value
                    session["evidence"].append({
                        "field": field,
                        "value": value,
                        "source": "Voice or text note",
                        "confidence": 0.88,
                        "status": "updated",
                    })
                    add_audit(session, field + "_updated", str(value))
                    continue
                continue
            session["values"][field] = value
            session["evidence"].append({
                "field": field,
                "value": value,
                "source": "Voice or text note",
                "confidence": 0.88,
                "status": "extracted",
            })
            add_audit(session, field + "_extracted", str(value))
            extracted = True

    if re.search(r"\b(?:main )?activity (?:is |:)?([a-z][a-z &/-]{2,60})", message, re.I):
        match = re.search(r"\b(?:main )?activity (?:is |:)?([a-z][a-z &/-]{2,60})", message, re.I)
        session["values"]["activity"] = match.group(1).strip()
    if re.search(r"\b(?:address|at)\s*(?:is|:)?\s*([A-Za-z0-9, ./-]{5,100})", message, re.I):
        match = re.search(r"\b(?:address|at)\s*(?:is|:)?\s*([A-Za-z0-9, ./-]{5,100})", message, re.I)
        session["values"]["address"] = match.group(1).strip()

    if re.search(r"\b(?:confirm|yes|haan|ha|done|confirmed|pura|bilkul|theek hai|sahi hai)\b", message, re.I):
        if session["step"] < len(CHECKLIST):
            check = CHECKLIST[session["step"]]
            session["values"][check["id"]] = "Confirmed"
            add_audit(session, "check_confirmed", check["label"])
            session["step"] += 1

    update_workflow_step(session)

    issue = contradiction_risk(message)
    if issue:
        session["issues"].append(issue)
        add_audit(session, "contradiction_detected", issue)

    recompute_requirements(session)
    if "investment" in session["values"] and "turnover" in session["values"]:
        classification, classification_issue = classify_msmse(session["values"]["investment"], session["values"]["turnover"])
        session["values"]["msme_class"] = classification
        add_audit(session, "classification_determined", classification)
        if classification_issue:
            session["issues"].append(classification_issue)

    completed = session["step"] >= len(CHECKLIST)
    current = None if completed else CHECKLIST[session["step"]]
    selected_language = session["language"]
    if completed:
        reply = "Readiness pack complete. Generate the mock application or escalation for human review."
    elif extracted:
        reply = "I extracted and recorded the business information. " + (current["prompt"] if current else "")
    else:
        reply = current["prompt"] if current else "No more questions."
    if selected_language == "hi-IN":
        if completed:
            reply = "तैयारी पैक पूरा है। मानव समीक्षा के लिए mock आवेदन या escalation तैयार करें।"
        elif extracted:
            reply = "मैंने व्यवसाय की जानकारी दर्ज कर ली है। " + (
                "उदाहरण: " + current["prompt"] if current else ""
            )
    if issue:
        reply += " I found a possible conflict and marked it for confirmation."

    session["issues"] = list(dict.fromkeys(session["issues"]))
    return jsonify({
        "status": "success",
        "session_id": session["id"],
        "reply": reply,
        "step": session["step"],
        "current_check": current,
        "values": session["values"],
        "issues": session["issues"],
        "evidence": session["evidence"],
        "audit": session["audit"],
        "requirements": session["requirements"],
        "completed": completed,
    })


@app.route("/api/evidence", methods=["POST"])
def evidence():
    session = get_or_create_session()
    file = request.files.get("file")
    if not file or not file.filename:
        return jsonify({"status": "error", "message": "Please attach an image or document."}), 400

    content = file.read()
    filename = file.filename
    ext = os.path.splitext(filename.lower())[1]
    if len(content) > 10 * 1024 * 1024:
        return jsonify({"status": "error", "message": "The attached file exceeds the 10 MB limit."}), 413
    allowed_extensions = (".jpg", ".jpeg", ".png", ".webp", ".pdf")
    if ext not in allowed_extensions:
        return jsonify({"status": "error", "message": "Only JPG, PNG, WEBP or PDF files are accepted."}), 415
    evidence = {
        "field": "document",
        "value": filename,
        "source": "Upload",
        "confidence": 0.0,
        "status": "unreadable",
        "quality": "unknown",
    }

    if ext in (".jpg", ".jpeg", ".png", ".webp") and PIL_AVAILABLE:
        try:
            image = Image.open(io.BytesIO(content)).convert("L")
            width, height = image.size
            variance = ImageStat.Stat(image).var[0]
            quality = "clear" if width >= 800 and height >= 600 and variance >= 25 else "needs_review"
            evidence.update({
                "field": "identity_or_business_document",
                "confidence": 0.94 if quality == "clear" else 0.55,
                "status": "accepted" if quality == "clear" else "needs_review",
                "quality": quality,
                "dimensions": f"{width}x{height}",
            })
            if quality != "clear":
                session["issues"].append("Uploaded document image needs review or recapture.")
            session["evidence"].append(evidence)
            add_audit(session, "document_image_checked", quality)
        except Exception:
            evidence.update({"quality": "invalid-image", "status": "unreadable"})
            session["issues"].append("Uploaded document image could not be read.")
            session["evidence"].append(evidence)

    elif ext == ".pdf" and PDF_AVAILABLE:
        try:
            reader = PdfReader(io.BytesIO(content))
            text = "\n".join((page.extract_text() or "") for page in reader.pages)
            evidence.update({
                "quality": "readable" if text.strip() else "unreadable",
                "confidence": 0.88 if text.strip() else 0.20,
                "status": "accepted" if text.strip() else "unreadable",
                "extracted_text_preview": text.strip()[:500],
            })
            for field in ("aadhaar", "pan", "business_name"):
                value = extract_field(text, field)
                if value:
                    conflict = evidence_conflict(session, field, value)
                    if conflict:
                        session["issues"].append(conflict)
                        add_audit(session, "evidence_conflict", conflict)
                        continue
                    session["values"][field] = value
                    session["evidence"].append({
                        "field": field,
                        "value": value,
                        "source": filename,
                        "confidence": 0.84,
                        "status": "extracted",
                    })
            if not text.strip():
                session["issues"].append("Document text is unreadable or scanned without text.")
            session["evidence"].append(evidence)
            add_audit(session, "document_analyzed", filename)
        except Exception:
            evidence.update({"quality": "invalid-pdf", "status": "unreadable"})
            session["issues"].append("Uploaded PDF could not be read.")
            session["evidence"].append(evidence)
    else:
        evidence.update({"quality": "unsupported", "status": "unreadable"})
        session["issues"].append("Unsupported or unreadable evidence: " + filename)
        session["evidence"].append(evidence)

    recompute_requirements(session)
    session["issues"] = list(dict.fromkeys(session["issues"]))
    completed = session["step"] >= len(CHECKLIST)
    return jsonify({
        "status": "success",
        "evidence": evidence,
        "issues": session["issues"],
        "values": session["values"],
        "step": session["step"],
        "requirements": session["requirements"],
        "completed": completed,
    })


@app.route("/api/report", methods=["POST"])
def report():
    session = get_or_create_session()
    if not REPORTLAB_AVAILABLE:
        return jsonify({"status": "error", "message": "PDF report generation dependency is unavailable."}), 503

    recompute_requirements(session)
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    styles = getSampleStyleSheet()
    story = [
        Paragraph("Udyam Regulatory-Readiness Decision Pack", styles["Title"]),
        Spacer(1, 12),
        Paragraph("<b>Journey:</b> Udyam (MSME) registration", styles["Normal"]),
        Paragraph("<b>Session:</b> " + session["id"], styles["Normal"]),
        Paragraph("<b>Generated:</b> " + datetime.utcnow().isoformat() + "Z", styles["Normal"]),
        Paragraph("<b>Authority boundary:</b> This is a mock readiness pack only. It does not submit a registration, certify eligibility or imply approval.", styles["Normal"]),
        Spacer(1, 16),
        Paragraph("Business Facts", styles["Heading2"]),
    ]

    fact_rows = [["Fact", "Value", "Status"]]
    for check in CHECKLIST:
        value = session["values"].get(check["id"], "Missing")
        fact_rows.append([check["label"], str(value), "Confirmed" if check["id"] in session["values"] else "Unresolved"])
    table = Table(fact_rows, colWidths=[180, 200, 90])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0f766e")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    story.extend([table, Spacer(1, 16), Paragraph("Requirements", styles["Heading2"])])

    req_rows = [["Requirement", "Status", "Source"]]
    for item in session["requirements"]:
        req_rows.append([item["name"], item["status"], item["source"]])
    req_table = Table(req_rows, colWidths=[220, 80, 170])
    req_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0f766e")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    story.extend([req_table, Spacer(1, 16), Paragraph("Mock Submission Draft", styles["Heading2"])])
    draft = (
        "Application for Udyam registration readiness. Applicant: "
        + str(session["values"].get("business_name", "[missing business name]"))
        + ". Entity type: "
        + str(session["values"].get("org_type", "[missing]"))
        + ". This draft contains no signed declaration and must not be submitted."
    )
    story.append(Paragraph(draft, styles["Normal"]))

    story.extend([Spacer(1, 16), Paragraph("Unresolved Issues and Escalations", styles["Heading2"])])
    if session["issues"]:
        for issue in session["issues"]:
            story.append(Paragraph("• " + issue, styles["Normal"]))
    else:
        story.append(Paragraph("No unresolved issues detected.", styles["Normal"]))

    story.extend([Spacer(1, 16), Paragraph("Official Sources", styles["Heading2"])])
    for name, url in OFFICIAL_SOURCES:
        story.append(Paragraph(name + ": " + url, styles["Normal"]))

    story.extend([Spacer(1, 16), Paragraph("Auditable Trail", styles["Heading2"])])
    for entry in session["audit"]:
        story.append(Paragraph(entry["time"] + " - " + entry["action"] + ": " + entry["details"], styles["Normal"]))

    add_audit(session, "report_generated", "Mock PDF decision pack generated")
    doc.build(story)
    buffer.seek(0)
    return send_file(
        buffer,
        mimetype="application/pdf",
        as_attachment=True,
        download_name="udyam-readiness-decision-pack.pdf",
    )


if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)
