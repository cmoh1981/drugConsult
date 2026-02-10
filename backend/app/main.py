from fastapi import FastAPI, WebSocket, UploadFile, File, HTTPException
from pydantic import BaseModel
import uuid

from .config import settings
from .services.data_go_kr import DataGoKrClient
from .rag import (
    extract_drug_name,
    build_context,
    determine_sources,
    render_context_text,
    build_response_text,
    should_escalate,
)
from .ws import ConnectionManager
from .stt import transcribe_audio
from .tts import synthesize_tts

app = FastAPI(title="Healthcare Voice Assistant API", version="0.1.0")
manager = ConnectionManager()


class ChatRequest(BaseModel):
    patient_text: str
    drug_name: str | None = None
    session_id: str | None = None


class ChatResponse(BaseModel):
    reply_text: str
    escalate: bool
    drug_name: str | None = None
    session_id: str | None = None


@app.get("/health")
def health():
    return {"ok": True}


@app.websocket("/ws/pharmacist")
async def pharmacist_ws(ws: WebSocket):
    await manager.connect(ws)
    try:
        while True:
            # keep alive / ignore incoming for now
            await ws.receive_text()
    except Exception:
        manager.disconnect(ws)


@app.post("/stt")
async def stt(audio: UploadFile = File(...)):
    try:
        text = await transcribe_audio(audio)
        return {"text": text}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/tts")
async def tts(payload: dict):
    text = payload.get("text")
    if not isinstance(text, str) or not text.strip():
        raise HTTPException(status_code=400, detail="text is required")
    try:
        audio_b64, mime = synthesize_tts(text)
        return {
            "mime": mime,
            "audio_base64": audio_b64.decode("utf-8"),
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/chat", response_model=ChatResponse)
async def chat(req: ChatRequest):
    client = DataGoKrClient(settings.data_go_kr_service_key)
    session_id = req.session_id or str(uuid.uuid4())
    drug_name = req.drug_name or extract_drug_name(req.patient_text)

    if not drug_name:
        reply = "약 이름을 확인하지 못했어요. 약사님께 연결해 드릴까요?"
        await manager.broadcast({"type": "message", "role": "patient", "text": req.patient_text, "session": session_id})
        await manager.broadcast({"type": "message", "role": "assistant", "text": reply, "session": session_id})
        await manager.broadcast({"type": "alert", "text": "약 이름 확인 필요"})
        return ChatResponse(
            reply_text=reply,
            escalate=True,
            drug_name=None,
            session_id=session_id,
        )

    context = build_context(drug_name, client)
    context_text = render_context_text(context)
    sources = determine_sources(context)
    reply = build_response_text(req.patient_text, context_text, sources)

    # Escalate if we failed to build a meaningful context or hit red-flag topics
    escalate = (
        "정확한 정보를 찾지 못" in reply
        or not context_text.strip()
        or should_escalate(req.patient_text)
    )

    await manager.broadcast({"type": "message", "role": "patient", "text": req.patient_text, "session": session_id})
    await manager.broadcast({"type": "message", "role": "assistant", "text": reply, "session": session_id})
    if escalate:
        await manager.broadcast({"type": "alert", "text": "약사 개입 필요"})

    return ChatResponse(reply_text=reply, escalate=escalate, drug_name=drug_name, session_id=session_id)
