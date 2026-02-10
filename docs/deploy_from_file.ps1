param(
  [Parameter(Mandatory=$true)]
  [string]$ProjectId,
  [string]$KeyFile = "C:\Users\ohbry\OneDrive\Apps\healthcare\docs\keys.template.txt"
)

$ErrorActionPreference = 'Stop'

if (!(Test-Path $KeyFile)) {
  throw "Key file not found: $KeyFile"
}

# Load key/value pairs
$envMap = @{}
Get-Content $KeyFile | ForEach-Object {
  $line = $_.Trim()
  if ($line -eq "" -or $line.StartsWith("#")) { return }
  $parts = $line.Split("=", 2)
  if ($parts.Length -eq 2) {
    $envMap[$parts[0]] = $parts[1]
  }
}

$required = @(
  "DATA_GO_KR_SERVICE_KEY",
  "CLOVA_STUDIO_API_KEY",
  "CLOVA_STUDIO_BASE_URL",
  "CLOVA_MODEL",
  "NCP_API_KEY_ID",
  "NCP_API_KEY",
  "CLOVA_STT_URL",
  "CLOVA_TTS_URL",
  "CLOVA_TTS_VOICE",
  "CLOVA_TTS_FORMAT",
  "CLOVA_TTS_SAMPLING_RATE",
  "MAX_AUDIO_BYTES"
)

foreach ($k in $required) {
  if (-not $envMap.ContainsKey($k)) { throw "Missing key in file: $k" }
}

$region = 'asia-northeast3'
$service = 'pharmacy-voice-api'

Write-Host "Setting gcloud project: $ProjectId" -ForegroundColor Cyan
gcloud config set project $ProjectId | Out-Null

gcloud services enable run.googleapis.com artifactregistry.googleapis.com | Out-Null

$envString = ($required | ForEach-Object { "$($_)=$($envMap[$_])" }) -join ","

Write-Host "Deploying Cloud Run service: $service" -ForegroundColor Cyan

gcloud run deploy $service `
  --source . `
  --region $region `
  --allow-unauthenticated `
  --port 8080 `
  --set-env-vars $envString |
  Out-Null

$serviceUrl = gcloud run services describe $service --region $region --format="value(status.url)"
Write-Host "Deployed URL: $serviceUrl" -ForegroundColor Green
Write-Host "Dashboard WebSocket: $($serviceUrl -replace '^https','wss')/ws/pharmacist" -ForegroundColor Green
