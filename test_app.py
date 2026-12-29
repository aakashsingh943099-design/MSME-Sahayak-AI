import io

from app import app


def test_health():
    client = app.test_client()
    response = client.get("/health")
    assert response.status_code == 200
    assert response.get_json()["status"] == "success"


def test_guided_workflow_extracts_business_facts():
    client = app.test_client()
    created = client.post("/api/session")
    session_id = created.get_json()["session_id"]
    headers = {"X-Session-ID": session_id}

    response = client.post(
        "/api/chat",
        json={"message": "Business name is Asha Foods. Aadhaar 2345 6789 0123. PAN ABCDE1234F. Sole proprietorship."},
        headers=headers,
    )
    values = response.get_json()["values"]
    assert values["business_name"] == "Asha Foods"
    assert values["aadhaar"] == "234567890123"
    assert values["pan"] == "ABCDE1234F"
    assert values["org_type"] == "Sole Proprietorship"


def test_classification_changes_with_turnover_and_investment():
    client = app.test_client()
    created = client.post("/api/session")
    headers = {"X-Session-ID": created.get_json()["session_id"]}

    client.post(
        "/api/chat",
        json={"message": "Investment is 200 lakh. Turnover is 800 lakh."},
        headers=headers,
    )
    response = client.post(
        "/api/chat",
        json={"message": "Investment is 2000 lakh. Turnover is 8000 lakh."},
        headers=headers,
    )
    assert response.get_json()["values"]["msme_class"] == "Small"


def test_contradiction_is_marked():
    client = app.test_client()
    created = client.post("/api/session")
    headers = {"X-Session-ID": created.get_json()["session_id"]}
    response = client.post(
        "/api/chat",
        json={"message": "The PAN is missing but changed from the earlier PAN."},
        headers=headers,
    )
    assert response.status_code == 200
    assert response.get_json()["issues"]


def test_pdf_evidence_acceptance():
    client = app.test_client()
    created = client.post("/api/session")
    headers = {"X-Session-ID": created.get_json()["session_id"]}
    response = client.post(
        "/api/evidence",
        data={"file": (io.BytesIO(b"not-a-real-pdf"), "test.pdf")},
        headers=headers,
        content_type="multipart/form-data",
    )
    assert response.status_code == 200


def test_report_generates_mock_pdf():
    client = app.test_client()
    created = client.post("/api/session")
    headers = {"X-Session-ID": created.get_json()["session_id"]}
    response = client.post("/api/report", headers=headers)
    assert response.status_code == 200
    assert response.mimetype == "application/pdf"


def test_home_exposes_six_interface_design_options():
    client = app.test_client()
    response = client.get("/")
    assert response.status_code == 200
    page = response.get_data(as_text=True)
    assert page.count("<option value=") >= 9
    for design in ("civic", "ey", "indigo", "saffron", "midnight", "minimal"):
        assert f'value="{design}"' in page
