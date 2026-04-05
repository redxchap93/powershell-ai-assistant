<#
Simple PowerShell AI Test
#>

param([string]$Request)

# Simple knowledge base
$patterns = @{
    "list files" = "Get-ChildItem -Path . -File"
    "list directories" = "Get-ChildItem -Path . -Directory"
    "get processes" = "Get-Process | Select-Object -First 5"
    "get services" = "Get-Service | Where-Object {$_.Status -eq 'Running'}"
    "system info" = "Get-ComputerInfo"
}

Write-Host "`nPowerShell AI Assistant" -ForegroundColor Yellow
Write-Host "Request: $Request" -ForegroundColor White

$requestLower = $Request.ToLower()

foreach ($key in $patterns.Keys) {
    if ($requestLower -match $key) {
        $code = $patterns[$key]
        Write-Host "`nGenerated Code:" -ForegroundColor Green
        Write-Host "```powershell" -ForegroundColor DarkGray
        Write-Host $code -ForegroundColor White
        Write-Host "```" -ForegroundColor DarkGray
        return
    }
}

# Default response
Write-Host "`nTry asking for:" -ForegroundColor Cyan
Write-Host "- List files" -ForegroundColor Gray
Write-Host "- List directories" -ForegroundColor Gray
Write-Host "- Get processes" -ForegroundColor Gray
Write-Host "- Get services" -ForegroundColor Gray
Write-Host "- System info" -ForegroundColor Gray