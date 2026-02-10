param(
  [Parameter(Mandatory=$true)]
  [string]$ProjectId,
  [Parameter(Mandatory=$true)]
  [string]$DataGoKey,
  [Parameter(Mandatory=$true)]
  [string]$ClovaStudioKey,
  [Parameter(Mandatory=$true)]
  [string]$NcpKeyId,
  [Parameter(Mandatory=$true)]
  [string]$NcpKey
)

$ErrorActionPreference = 'Stop'

$region = 'asia-northeast3'
$service = 'pharmacy-voice-api'
$base = 'https://clovastudio.stream.ntruss.com/v1/openai'
$clovaModel = 'HCX-005'
$sttUrl = 'https://naveropenapi.apigw.ntruss.com/recog/v1/stt'
$ttsUrl = 'https://naveropenapi.apigw.ntruss.com/tts-premium/v1/tts'
$ttsVoice = 'nara'
$maxAudio = '5242880'

Write-Host "Setting gcloud project: $ProjectId" -ForegroundColor Cyan
gcloud config set project $ProjectId | Out-Null

gcloud services enable run.googleapis.com artifactregistry.googleapis.com | Out-Null

Write-Host "Deploying Cloud Run service: $service" -ForegroundColor Cyan

gcloud run deploy $service `
  --source . `
  --region $region `
  --allow-unauthenticated `
  --port 8080 `
  --set-env-vars "DATA_GO_KR_SERVICE_KEY=$DataGoKey,CLOVA_STUDIO_API_KEY=$ClovaStudioKey,CLOVA_STUDIO_BASE_URL=$base,CLOVA_MODEL=$clovaModel,NCP_API_KEY_ID=$NcpKeyId,NCP_API_KEY=$NcpKey,CLOVA_STT_URL=$sttUrl,CLOVA_TTS_URL=$ttsUrl,CLOVA_TTS_VOICE=$ttsVoice,MAX_AUDIO_BYTES=$maxAudio" |
  Out-Null

$serviceUrl = gcloud run services describe $service --region $region --format="value(status.url)"
Write-Host "Deployed URL: $serviceUrl" -ForegroundColor Green
Write-Host "Dashboard WebSocket: $($serviceUrl -replace '^https','wss')/ws/pharmacist" -ForegroundColor Green
