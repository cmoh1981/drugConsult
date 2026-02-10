# Architecture Draft

## Flow
1. Android app records voice (push-to-talk)
2. Backend STT (Vertex AI Chirp, Seoul)
3. Drug entity extraction
4. RAG via 공공데이터 API (e약은요 + DUR 품목/성분 + 제품허가 + 복약지도)
5. Gemini text response (Seoul)
6. TTS (Chirp) -> audio response
7. Live stream transcript to pharmacist dashboard (no storage)

## Data Sources
- DUR 품목정보: https://apis.data.go.kr/1471000/DURPrdlstInfoService03
- DUR 성분정보: https://apis.data.go.kr/1471000/DURIrdntInfoService03
- e약은요: https://apis.data.go.kr/1471000/DrbEasyDrugInfoService
- 제품허가정보: https://apis.data.go.kr/1471000/DrugPrdtPrmsnInfoService07
- 복약지도 정보: https://apis.data.go.kr/B551182/msupCmpnMeftInfoService

## Escalation
- Always available button
- Auto-escalate on red-flag keywords
