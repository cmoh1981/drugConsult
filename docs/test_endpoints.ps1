param(
  [Parameter(Mandatory=$true)]
  [string]$ServiceUrl
)

$ErrorActionPreference = 'Stop'

Write-Host "Testing /health" -ForegroundColor Cyan
Invoke-RestMethod "$ServiceUrl/health" | Out-Host

Write-Host "Testing /chat" -ForegroundColor Cyan
$body = @{ patient_text = "타이레놀 복용 후 커피 마셔도 되나요?" } | ConvertTo-Json
Invoke-RestMethod "$ServiceUrl/chat" -Method Post -ContentType "application/json" -Body $body | Out-Host

Write-Host "Testing /tts" -ForegroundColor Cyan
$ttsBody = @{ text = "테스트 음성입니다." } | ConvertTo-Json
Invoke-RestMethod "$ServiceUrl/tts" -Method Post -ContentType "application/json" -Body $ttsBody | Out-Host
