import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import socketio
from .schemas import ProcessRequest, ProcessResponse
from .db import init_db, get_session, Summary
from .llm import simplify_and_summarize
from .emailer import send_email

sio = socketio.AsyncServer(
    async_mode="asgi",
    cors_allowed_origins=["http://localhost:3000"]  # socket.io handles CORS
)
asgi_socket = socketio.ASGIApp(sio, socketio_path="/ws/socket.io")

app = FastAPI(title="MedChat Backend")

# Mount Socket.IO at /ws
app.mount("/ws", asgi_socket)

# Apply FastAPI CORS ONLY for normal REST APIs
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@sio.event
async def connect(sid, environ, auth):
    print("Socket connected:", sid)

@sio.event
async def disconnect(sid):
    print("Socket disconnected:", sid)

@sio.event
async def chat_message(sid, data):
    await sio.emit("chat_message", data)

@app.on_event("startup")
async def startup():
    init_db()
    print("DB ready.")

@app.post("/api/process", response_model=ProcessResponse)
async def process(req: ProcessRequest):
    simple, summary = simplify_and_summarize(req.transcript, req.patient_name, req.doctor_name)

    html = f"""
    <div style='font-family:system-ui,-apple-system,Segoe UI,Roboto,Arial'>
      <h2>Visit Summary</h2>
      <p><strong>Patient:</strong> {req.patient_name}<br/>
      <strong>Doctor:</strong> {req.doctor_name}</p>
      <h3>Plain-Language Rewrite</h3>
      <div style='white-space:pre-wrap'>{simple}</div>
      <h3>Structured Summary</h3>
      <div style='white-space:pre-wrap'>{summary}</div>
    </div>
    """

    with get_session() as s:
        rec = Summary(
            patient_name=req.patient_name,
            doctor_name=req.doctor_name,
            email_to=req.email_to,
            transcript=req.transcript,
            simplified_text=simple,
            summary_text=summary
        )
        s.add(rec)
        s.commit()
        s.refresh(rec)
        rec_id = rec.id

    status = "stored"
    if req.email_to:
        try:
            status = send_email("Your Clinical Visit Summary", html, req.email_to)
        except Exception as e:
            print("Email error:", e)
            status = "email_failed"

    return ProcessResponse(id=rec_id, status=status)

@app.get("/api/summaries")
def list_summaries():
    from sqlmodel import select
    with get_session() as s:
        rows = list(s.exec(select(Summary).order_by(Summary.created_at.desc())))
        return [
            {
                "id": r.id,
                "patient_name": r.patient_name,
                "doctor_name": r.doctor_name,
                "email_to": r.email_to,
                "created_at": r.created_at.isoformat()
            } for r in rows
        ]