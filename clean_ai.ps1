# PowerShell AI Assistant - Clean Version
param([string]$Request)

# Simple knowledge base
$patterns = @{
    "list files" = "Get-ChildItem -Path . -File"
    "list directories" = "Get-ChildItem -Path . -Directory"
    "get processes" = "Get-Process"
    "get services" = "Get-Service"
    "system info" = "Get-ComputerInfo"
}

Write-Host ""
Write-Host "PowerShell AI Assistant" -ForegroundColor Yellow
Write-Host "Request: $Request" -ForegroundColor White

$requestLower = $Request.ToLower()
$found = $false

foreach ($key in $patterns.Keys) {
    if ($requestLower -contains $key) {
        $code = $patterns[$key]
        Write-Host ""
        Write-Host "Generated Code:" -ForegroundColor Green
        Write-Host "===============" -ForegroundColor DarkGray
        Write-Host $code -ForegroundColor White
        Write-Host "===============" -ForegroundColor DarkGray
        $found = $true
        break
    }
}

if (-not $found) {
    Write-Host ""
    Write-Host "Try asking for:" -ForegroundColor Cyan
    Write-Host "- list files" -ForegroundColor Gray
    Write-Host "- list directories" -ForegroundColor Gray
    Write-Host "- get processes" -ForegroundColor Gray
    Write-Host "- get services" -ForegroundColor Gray
    Write-Host "- system info" -ForegroundColor Gray
}
