# Backend

## Run (dev)
```bash
uvicorn app.main:app --reload --port 8080
```

## Env
```bash
set DATA_GO_KR_SERVICE_KEY=YOUR_KEY
set CLOVA_STUDIO_API_KEY=YOUR_CLOVA_STUDIO_KEY
set CLOVA_STUDIO_BASE_URL=https://clovastudio.stream.ntruss.com/v1/openai
set CLOVA_MODEL=HCX-005
set NCP_API_KEY_ID=YOUR_NCP_API_KEY_ID
set NCP_API_KEY=YOUR_NCP_API_KEY
set CLOVA_STT_URL=https://naveropenapi.apigw.ntruss.com/recog/v1/stt
set CLOVA_TTS_URL=https://naveropenapi.apigw.ntruss.com/tts-premium/v1/tts
set CLOVA_TTS_VOICE=nara
set MAX_AUDIO_BYTES=5242880
```

## Endpoints
- `GET /health`
- `POST /chat`
- `POST /stt`
- `POST /tts`

## Notes
- No storage of audio/transcripts
- STT/TTS uses Naver Cloud (CLOVA Speech/Voice)
- Real-time streaming uses WebSocket /ws/pharmacist
