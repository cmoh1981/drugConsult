# Ops Guide (MVP)

## 1) Backend (Cloud Run)
1. Create a GCP project (or use existing)
2. Enable billing
3. Build container from `backend` (FastAPI)
4. Deploy to Cloud Run (region: asia-northeast3)
5. Set environment variables:
   - DATA_GO_KR_SERVICE_KEY
   - CLOVA_STUDIO_API_KEY
   - CLOVA_STUDIO_BASE_URL (default: https://clovastudio.stream.ntruss.com/v1/openai)
   - CLOVA_MODEL (default: HCX-005)
   - NCP_API_KEY_ID
   - NCP_API_KEY
   - CLOVA_STT_URL (default: https://naveropenapi.apigw.ntruss.com/recog/v1/stt)
   - CLOVA_TTS_URL (default: https://naveropenapi.apigw.ntruss.com/tts-premium/v1/tts)
   - CLOVA_TTS_VOICE (default: nara)
   - MAX_AUDIO_BYTES (default: 5242880)

## 2) Dashboard
- The dashboard is static HTML/CSS/JS under `dashboard/`
- Host anywhere (Cloud Run static, Cloud Storage, or local file)
- Ensure it can reach the backend WebSocket: ws://<backend>/ws/pharmacist

## 3) Android
- Open `android/` in Android Studio
- Set `apiBase` to your Cloud Run URL
- Run on device/emulator

## 4) No-Storage Policy
- No audio/transcript persistence in backend
- Do not enable access logs that store request bodies

## 5) Common Issues
- STT/TTS keys missing: backend returns HTTP 400
- CORS or network errors: check Cloud Run ingress + firewall

