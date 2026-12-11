import io

import fitz  # PyMuPDF

from app.services.chat_service import EMERGENCY_BANNER


def make_pdf(text: str = "") -> bytes:
    doc = fitz.open()
    page = doc.new_page()
    if text:
        page.insert_text((72, 72), text)
    data = doc.tobytes()
    doc.close()
    return data


# ---------- basic endpoints ----------

def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "healthy"


def test_search(client):
    r = client.post("/search", json={"query": "what is diabetes"})
    assert r.status_code == 200
    assert r.json()["response"] == "MOCK AI RESPONSE"


def test_emergency_endpoint_flags_high_risk(client):
    r = client.post("/emergency", json={"symptoms": "severe chest pain"})
    assert r.status_code == 200
    assert r.json()["high_risk"] is True


# ---------- chat ----------

def test_chat_rejects_empty_message(client, session_id):
    r = client.post("/chat", json={"session_id": session_id, "message": ""})
    assert r.status_code == 422


def test_first_chat_message_gets_rag_sources(client, session_id):
    r = client.post("/chat", json={"session_id": session_id, "message": "What is hypertension?"})
    assert r.status_code == 200
    body = r.json()["response"]
    assert "MOCK AI RESPONSE" in body
    assert "## Sources" in body          # appended by the backend, not the model


def test_rag_context_is_sent_to_the_model(client, session_id, fake_gemini):
    client.post("/chat", json={"session_id": session_id, "message": "What is hypertension?"})
    assert "TRUSTED MEDICAL KNOWLEDGE" in fake_gemini[-1]


def test_emergency_banner_added_on_first_message(client, session_id):
    r = client.post("/chat", json={"session_id": session_id, "message": "I have chest pain"})
    assert r.json()["response"].startswith(EMERGENCY_BANNER.strip()[:30])


def test_emergency_in_followup_does_not_crash(client, session_id, fake_gemini):
    """Regression: follow-ups used to raise UnboundLocalError on emergencies."""
    client.post("/chat", json={"session_id": session_id, "message": "What is diabetes?"})
    r = client.post("/chat", json={"session_id": session_id, "message": "now I have chest pain"})
    assert r.status_code == 200
    assert "medical emergency" in r.json()["response"].lower()
    assert "This may be a medical emergency" in fake_gemini[-1]   # prompt got the note too


def test_sessions_are_isolated(client, session_id, fake_gemini):
    other = session_id + "-other"
    client.post("/chat", json={"session_id": session_id, "message": "I have diabetes"})
    client.post("/chat", json={"session_id": other, "message": "I like apples"})
    client.post("/chat", json={"session_id": other, "message": "tell me more"})
    last_prompt = fake_gemini[-1]
    assert "I like apples" in last_prompt
    assert "I have diabetes" not in last_prompt


# ---------- report upload ----------

def upload(client, session_id, name, data):
    return client.post(
        "/report/analyze",
        data={"session_id": session_id},
        files={"file": (name, io.BytesIO(data), "application/octet-stream")},
    )


def test_report_rejects_unsupported_extension(client, session_id):
    r = upload(client, session_id, "notes.txt", b"hello")
    assert r.status_code == 400


def test_report_rejects_oversized_file(client, session_id):
    r = upload(client, session_id, "big.pdf", b"0" * (10 * 1024 * 1024 + 1))
    assert r.status_code == 413


def test_scanned_pdf_gets_clear_error(client, session_id):
    r = upload(client, session_id, "scan.pdf", make_pdf(""))
    assert r.status_code == 422
    assert "No readable text" in r.json()["detail"]


def test_text_pdf_is_analyzed(client, session_id):
    r = upload(client, session_id, "report.pdf", make_pdf("Hemoglobin 9.1 g/dL"))
    assert r.status_code == 200
    assert r.json()["analysis"] == "MOCK AI RESPONSE"


def test_image_goes_to_vision(client, session_id):
    from PIL import Image
    buf = io.BytesIO()
    Image.new("RGB", (10, 10), "white").save(buf, format="PNG")
    r = upload(client, session_id, "scan.png", buf.getvalue())
    assert r.status_code == 200
    assert r.json()["analysis"] == "MOCK IMAGE ANALYSIS"
