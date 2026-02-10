import os
import httpx
from fastapi import UploadFile

MAX_AUDIO_BYTES = int(os.getenv("MAX_AUDIO_BYTES", "5242880"))
ALLOWED_TYPES = {"audio/wav", "audio/x-wav", "audio/mpeg", "audio/mp4", "audio/aac", "audio/ogg", "audio/webm"}


async def transcribe_audio(audio: UploadFile) -> str:
    if os.getenv("STT_DISABLED") == "1":
        return "(?? ?? ?????)"

    key_id = os.getenv("NCP_API_KEY_ID")
    key = os.getenv("NCP_API_KEY")
    if not key_id or not key:
        raise RuntimeError("NCP_API_KEY_ID/NCP_API_KEY ?? ??")

    url = os.getenv(
        "CLOVA_STT_URL",
        "https://naveropenapi.apigw.ntruss.com/recog/v1/stt",
    )

    if audio.content_type and audio.content_type not in ALLOWED_TYPES:
        raise RuntimeError("???? ?? ??? ??")

    content = await audio.read()
    if len(content) > MAX_AUDIO_BYTES:
        raise RuntimeError("??? ??? ?? ???")
    headers = {
        "X-NCP-APIGW-API-KEY-ID": key_id,
        "X-NCP-APIGW-API-KEY": key,
        "Content-Type": "application/octet-stream",
    }
    params = {"lang": "Kor"}

    with httpx.Client(timeout=20.0) as client:
        res = client.post(url, params=params, content=content, headers=headers)
        res.raise_for_status()
        data = res.json()

    text = data.get("text")
    return str(text).strip() if text else "(?? ?? ??)"
