# Healthcare Voice Assistant (Korea)

## Scope (V1)
- Kotlin Android app (push-to-talk)
- Backend (Cloud Run Seoul) for STT -> RAG -> LLM -> TTS
- Web pharmacist dashboard (live stream, no storage)
- Korean only
- No conversation/voice storage (only minimal ops metrics)

## Data Sources (APIs)
- DUR 품목정보: https://apis.data.go.kr/1471000/DURPrdlstInfoService03
- DUR 성분정보: https://apis.data.go.kr/1471000/DURIrdntInfoService03
- e약은요: https://apis.data.go.kr/1471000/DrbEasyDrugInfoService
- 제품허가정보: https://apis.data.go.kr/1471000/DrugPrdtPrmsnInfoService07
- 복약지도 정보: https://apis.data.go.kr/B551182/msupCmpnMeftInfoService

## Privacy
- No storage of audio/transcripts
- Real-time streaming only

## Next Milestone
- Backend skeleton + API contracts
- Android app PTT UI
- Dashboard live stream UI


<!-- CI trigger -->
