[Console]::OutputEncoding = [System.Text.Encoding]::UTF8

$BaseUrl = "http://127.0.0.1:8000"

Write-Host "Health:"
Invoke-RestMethod "$BaseUrl/api/health" | ConvertTo-Json -Depth 10

Write-Host "Seeding..."
$seed = Get-Content "data/seed_findings.json" | ConvertFrom-Json
foreach ($f in $seed) {
  Invoke-RestMethod "$BaseUrl/api/findings" -Method Post -ContentType "application/json" -Body ($f | ConvertTo-Json)
}
Write-Host "seed_ok:" $seed.Count

Write-Host "Posting a new finding..."
$newFinding = @{
  vin="3FA6P0H7XGR999999"
  description="Golpe y raya en fascia delantera derecha, posible daño de pintura."
  severity="C"
  station="Detallado"
}
Invoke-RestMethod "$BaseUrl/api/findings" -Method Post -ContentType "application/json" -Body ($newFinding | ConvertTo-Json) | ConvertTo-Json -Depth 10

Write-Host "Similarity search..."
Invoke-RestMethod "$BaseUrl/api/findings/similar?text=rayas%20en%20fascia%20delantera&top_k=3" | ConvertTo-Json -Depth 10