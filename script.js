let sessionId = null;
const checklist = [
    { id: "business_name", label: "Business name and address" },
    { id: "org_type", label: "Ownership and entity type" },
    { id: "aadhaar", label: "Aadhaar-linked proprietor details" },
    { id: "pan", label: "PAN details" },
    { id: "investment", label: "Plant and machinery investment" },
    { id: "turnover", label: "Annual turnover" },
    { id: "bank", label: "Bank and activity details" },
    { id: "documents", label: "Evidence review and readiness" }
];

const messages = document.getElementById("messages");
const statusLabel = document.getElementById("status");
window.lastState = { values: {}, step: 0, evidence: [], issues: [], requirements: [] };

function escapeHtml(value) {
    return String(value ?? "")
        .replaceAll("&", "&amp;")
        .replaceAll("<", "&lt;")
        .replaceAll(">", "&gt;")
        .replaceAll('"', "&quot;");
}

const designSelect = document.getElementById("design-select");
const savedDesign = localStorage.getItem("navigator-design") || "civic";

function applyDesign(design) {
    if (design === "civic") {
        document.body.removeAttribute("data-design");
    } else {
        document.body.setAttribute("data-design", design);
    }
    designSelect.value = design;
    localStorage.setItem("navigator-design", design);
}

designSelect.addEventListener("change", event => applyDesign(event.target.value));
applyDesign(savedDesign);

async function createSession() {
    const result = await fetch("/api/session", { method: "POST" });
    const data = await result.json();
    sessionId = data.session_id;
    window.lastState = data;
    renderChecklist();
    renderRequirements(data.requirements || []);
}

function headers() {
    return { "Content-Type": "application/json", "X-Session-ID": sessionId };
}

function addMessage(text, role) {
    const item = document.createElement("div");
    item.className = "message " + role;
    item.textContent = text;
    messages.appendChild(item);
    messages.scrollTop = messages.scrollHeight;
}

function renderChecklist() {
    const container = document.getElementById("checklist");
    const values = window.lastState.values || {};
    const step = window.lastState.step || 0;
    container.innerHTML = checklist.map((check, index) => {
        const complete = values[check.id] || index < step;
        return `<div class="check ${complete ? "complete" : index === step ? "active" : ""}">
            <span>${complete ? "✓" : index + 1}</span><p>${escapeHtml(check.label)}</p>
        </div>`;
    }).join("");
    document.getElementById("progress").style.width = `${Math.min(100, step / checklist.length * 100)}%`;
}

function renderIssues(issues) {
    const container = document.getElementById("issues");
    document.getElementById("issue-count").textContent = issues.length;
    container.innerHTML = issues.length
        ? issues.map(issue => `<p><span>!</span>${escapeHtml(issue)}</p>`).join("")
        : "<p>No unresolved issues detected.</p>";
}

function renderEvidence(items) {
    const container = document.getElementById("evidence-list");
    container.innerHTML = items.length ? items.map(item => `
        <article class="evidence-item">
            <div><strong>${escapeHtml(item.field)}</strong><small>${escapeHtml(item.source)}</small></div>
            <div><b>${escapeHtml(item.value)}</b><small>${escapeHtml(item.status)} · ${escapeHtml(item.confidence)}</small></div>
        </article>
    `).join("") : "<p class=\"empty\">No evidence uploaded.</p>";
}

function renderRequirements(items) {
    const container = document.getElementById("requirements");
    if (!container) return;
    container.innerHTML = items.map(item => `
        <article class="requirement ${item.status.toLowerCase().replace(" ", "-")}">
            <strong>${escapeHtml(item.name)}</strong><span>${escapeHtml(item.status)}</span>
        </article>
    `).join("");
}

document.getElementById("message-form").addEventListener("submit", async event => {
    event.preventDefault();
    const input = document.getElementById("message");
    const message = input.value.trim();
    if (!message) return;
    addMessage(message, "worker");
    input.value = "";
    statusLabel.textContent = "Processing";
    try {
        const result = await fetch("/api/chat", {
            method: "POST",
            headers: headers(),
            body: JSON.stringify({ message, language: document.getElementById("language").value })
        });
        const data = await result.json();
        window.lastState = data;
        addMessage(data.reply, "assistant");
        renderChecklist();
        renderIssues(data.issues || []);
        renderEvidence(data.evidence || []);
        renderRequirements(data.requirements || []);
        document.getElementById("current-title").textContent =
            data.current_check ? data.current_check.label : "Readiness pack ready";
        document.getElementById("report").disabled = !data.completed;
        statusLabel.textContent = data.completed ? "Review ready" : "Ready";
    } catch (error) {
        addMessage("Unable to process the business information. Please try again.", "assistant");
        statusLabel.textContent = "Error";
    }
});

document.getElementById("file").addEventListener("change", async event => {
    const file = event.target.files[0];
    if (!file) return;
    statusLabel.textContent = "Analyzing";
    const form = new FormData();
    form.append("file", file);
    try {
        const result = await fetch("/api/evidence", {
            method: "POST",
            headers: { "X-Session-ID": sessionId },
            body: form
        });
        const data = await result.json();
        window.lastState = {
            ...window.lastState,
            ...data,
            evidence: [...(window.lastState.evidence || []), data.evidence]
        };
        addMessage(`${file.name}: ${data.evidence.status}. ${data.evidence.quality || ""}`, "assistant");
        renderIssues(data.issues || []);
        renderEvidence([...(window.lastState.evidence || [])]);
        renderRequirements(data.requirements || []);
        renderChecklist();
        document.getElementById("report").disabled = !data.completed;
        statusLabel.textContent = data.completed ? "Review ready" : "Ready";
    } catch (error) {
        addMessage("Evidence upload failed.", "assistant");
        statusLabel.textContent = "Error";
    }
    event.target.value = "";
});

document.getElementById("mic").addEventListener("click", () => {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRecognition) {
        addMessage("Voice input is not supported in this browser. Type the business fact instead.", "assistant");
        return;
    }
    const recognition = new SpeechRecognition();
    const selectedLanguage = document.getElementById("language").value;
    recognition.lang = selectedLanguage === "hi-Latn-IN" ? "hi-IN" : selectedLanguage;
    recognition.interimResults = false;
    recognition.continuous = false;
    recognition.onstart = () => statusLabel.textContent = "Listening";
    recognition.onresult = event => {
        document.getElementById("message").value = event.results[0][0].transcript;
        statusLabel.textContent = "Ready";
        document.getElementById("message-form").requestSubmit();
    };
    recognition.onerror = () => {
        addMessage("Voice input was unclear. Please try again or type the information.", "assistant");
        statusLabel.textContent = "Ready";
    };
    recognition.start();
});

document.getElementById("report").addEventListener("click", async () => {
    const result = await fetch("/api/report", { method: "POST", headers: headers() });
    if (!result.ok) {
        addMessage("The PDF report could not be generated.", "assistant");
        return;
    }
    const blob = await result.blob();
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = "udyam-readiness-decision-pack.pdf";
    link.click();
    URL.revokeObjectURL(url);
});

createSession();
