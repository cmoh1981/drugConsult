import os
from pydantic import BaseModel


class Settings(BaseModel):
    data_go_kr_service_key: str | None = None
    clova_studio_api_key: str | None = None
    clova_studio_base_url: str | None = None
    clova_model: str | None = None
    ncp_api_key_id: str | None = None
    ncp_api_key: str | None = None
    stt_url: str | None = None
    tts_url: str | None = None
    tts_voice: str | None = None


settings = Settings(
    data_go_kr_service_key=os.getenv("DATA_GO_KR_SERVICE_KEY"),
    clova_studio_api_key=os.getenv("CLOVA_STUDIO_API_KEY"),
    clova_studio_base_url=os.getenv("CLOVA_STUDIO_BASE_URL"),
    clova_model=os.getenv("CLOVA_MODEL"),
    ncp_api_key_id=os.getenv("NCP_API_KEY_ID"),
    ncp_api_key=os.getenv("NCP_API_KEY"),
    stt_url=os.getenv("CLOVA_STT_URL"),
    tts_url=os.getenv("CLOVA_TTS_URL"),
    tts_voice=os.getenv("CLOVA_TTS_VOICE"),
)
