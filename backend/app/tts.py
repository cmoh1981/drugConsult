import base64
import os
import httpx


def synthesize_tts(text: str) -> tuple[bytes, str]:
    if os.getenv("TTS_DISABLED") == "1":
        return base64.b64encode(b""), "audio/wav"

    key_id = os.getenv("NCP_API_KEY_ID")
    key = os.getenv("NCP_API_KEY")
    if not key_id or not key:
        raise RuntimeError("NCP_API_KEY_ID/NCP_API_KEY ?? ??")

    url = os.getenv(
        "CLOVA_TTS_URL",
        "https://naveropenapi.apigw.ntruss.com/tts-premium/v1/tts",
    )
    speaker = os.getenv("CLOVA_TTS_VOICE", "nara")
    format_ = os.getenv("CLOVA_TTS_FORMAT", "wav")
    sampling = os.getenv("CLOVA_TTS_SAMPLING_RATE", "16000")

    headers = {
        "X-NCP-APIGW-API-KEY-ID": key_id,
        "X-NCP-APIGW-API-KEY": key,
        "Content-Type": "application/x-www-form-urlencoded",
    }
    data = {
        "speaker": speaker,
        "text": text,
        "format": format_,
        "sampling-rate": sampling,
    }

    with httpx.Client(timeout=20.0) as client:
        res = client.post(url, data=data, headers=headers)
        res.raise_for_status()
        audio = res.content

    if not audio:
        raise RuntimeError("TTS ??? ?????")

    return base64.b64encode(audio), f"audio/{format_}"
