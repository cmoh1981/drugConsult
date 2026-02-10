# Android App (Kotlin)

## Run
- Open `C:\Users\ohbry\OneDrive\Apps\healthcare\android` in Android Studio
- Sync Gradle
- Run on emulator/device

## Permissions
- `RECORD_AUDIO` required for PTT

## Notes
- API base: `http://10.0.2.2:8080`
- PTT records audio as `.m4a` and sends to `/stt`
- `/tts` returns base64 WAV audio (placeholder)
