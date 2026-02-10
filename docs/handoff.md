# Handoff

## 1) Backend Deploy (Cloud Run)
Use `docs/deploy.ps1`.

Example:
```powershell
cd C:\Users\ohbry\OneDrive\Apps\healthcare\backend
..\docs\deploy.ps1 -ProjectId YOUR_GCP_PROJECT_ID -DataGoKey YOUR_DATA_GO_KR_KEY -ClovaStudioKey YOUR_CLOVA_STUDIO_KEY -NcpKeyId YOUR_NCP_API_KEY_ID -NcpKey YOUR_NCP_API_KEY
```

It prints:
- Cloud Run URL
- WebSocket URL

## 2) Dashboard (Emergent)
You can upload `dashboard/` to Emergent.
To point it at your backend WebSocket, open the dashboard with:
```
?ws=wss://YOUR-CLOUD-RUN-URL/ws/pharmacist
```

## 3) Android
- Open `android/` in Android Studio
- Set `apiBase` in `MainActivity.kt` to your Cloud Run URL
- Build APK

## 4) No-Storage Policy
- No audio/transcript stored
- Ensure request logs do not include bodies

## 5) If Something Breaks
- Check environment variables
- Verify CLOVA STT/TTS credentials
- Test `/health`, `/chat`, `/stt`, `/tts`
