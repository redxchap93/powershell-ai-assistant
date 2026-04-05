# PowerShell AI Assistant Wrapper
# Usage: .\ps-ai.ps1 [command] [options]

param(
    [string]$Command,
    [string]$InputText,
    [switch]$Interactive,
    [switch]$Test,
    [switch]$Help
)

function Show-Banner {
    Write-Host "================================================" -ForegroundColor Cyan
    Write-Host "      PowerShell AI Assistant" -ForegroundColor Yellow
    Write-Host "      Specialized for PowerShell Commands" -ForegroundColor Green
    Write-Host "================================================" -ForegroundColor Cyan
    Write-Host ""
}

function Show-Help {
    Write-Host "Usage:" -ForegroundColor Yellow
    Write-Host "  .\ps-ai.ps1 -Interactive" -ForegroundColor White
    Write-Host "  .\ps-ai.ps1 -Suggest 'list files'" -ForegroundColor White
    Write-Host "  .\ps-ai.ps1 -Fix 'myvar=value'" -ForegroundColor White
    Write-Host "  .\ps-ai.ps1 -Test" -ForegroundColor White
    Write-Host ""
    Write-Host "Options:" -ForegroundColor Yellow
    Write-Host "  -Interactive    Start interactive mode" -ForegroundColor White
    Write-Host "  -Suggest <text> Suggest command for a task" -ForegroundColor White
    Write-Host "  -Fix <code>     Fix PowerShell syntax" -ForegroundColor White
    Write-Host "  -Test           Run tests" -ForegroundColor White
    Write-Host "  -Help           Show this help" -ForegroundColor White
}

function Invoke-PSAI {
    param(
        [string]$Mode,
        [string]$Text
    )
    
    $pythonScript = Join-Path $PSScriptRoot "lightweight_assistant.py"
    
    switch ($Mode) {
        "suggest" {
            $result = python $pythonScript --suggest "$Text"
            return $result
        }
        "fix" {
            $result = python $pythonScript --fix "$Text"
            return $result
        }
        "test" {
            $result = python $pythonScript --test
            return $result
        }
        "interactive" {
            python $pythonScript
        }
    }
}

function Start-Interactive {
    Show-Banner
    Write-Host "Starting interactive mode..." -ForegroundColor Green
    Write-Host "Type 'exit' to quit, 'help' for commands" -ForegroundColor Yellow
    Write-Host ""
    
    while ($true) {
        $input = Read-Host "PS AI"
        
        if ($input -eq "exit" -or $input -eq "quit") {
            Write-Host "Goodbye!" -ForegroundColor Green
            break
        }
        elseif ($input -eq "help") {
            Write-Host "Commands:" -ForegroundColor Yellow
            Write-Host "  suggest <task>  - Suggest PowerShell command" -ForegroundColor White
            Write-Host "  fix <code>      - Fix PowerShell syntax" -ForegroundColor White
            Write-Host "  examples        - Show example commands" -ForegroundColor White
            Write-Host "  test            - Run tests" -ForegroundColor White
            Write-Host "  exit            - Exit interactive mode" -ForegroundColor White
            Write-Host ""
        }
        elseif ($input -match "^suggest (.+)") {
            $task = $matches[1]
            Write-Host "Thinking..." -ForegroundColor Gray
            $suggestion = Invoke-PSAI -Mode "suggest" -Text $task
            Write-Host "Suggested: " -NoNewline -ForegroundColor Green
            Write-Host $suggestion -ForegroundColor Cyan
            Write-Host ""
        }
        elseif ($input -match "^fix (.+)") {
            $code = $matches[1]
            Write-Host "Fixing syntax..." -ForegroundColor Gray
            $fixed = Invoke-PSAI -Mode "fix" -Text $code
            Write-Host "Original: " -NoNewline -ForegroundColor Yellow
            Write-Host $code -ForegroundColor Gray
            Write-Host "Fixed:    " -NoNewline -ForegroundColor Green
            Write-Host $fixed -ForegroundColor Cyan
            Write-Host ""
        }
        elseif ($input -eq "examples") {
            Write-Host "Example PowerShell commands:" -ForegroundColor Yellow
            Write-Host ""
            Write-Host "  Basic:" -ForegroundColor Green
            Write-Host "    Get-ChildItem" -ForegroundColor White
            Write-Host "    Get-Process | Sort-Object CPU -Descending" -ForegroundColor White
            Write-Host "    Get-Content file.txt" -ForegroundColor White
            Write-Host ""
            Write-Host "  System:" -ForegroundColor Green
            Write-Host "    Get-ComputerInfo" -ForegroundColor White
            Write-Host "    Get-NetIPConfiguration" -ForegroundColor White
            Write-Host "    Get-Counter '\\Processor(_Total)\% Processor Time'" -ForegroundColor White
            Write-Host ""
            Write-Host "  Files:" -ForegroundColor Green
            Write-Host "    New-Item -ItemType Directory -Path 'C:\NewFolder'" -ForegroundColor White
            Write-Host "    Copy-Item source.txt destination.txt" -ForegroundColor White
            Write-Host "    Remove-Item file.txt -Force" -ForegroundColor White
            Write-Host ""
        }
        elseif ($input -eq "test") {
            Invoke-PSAI -Mode "test"
            Write-Host ""
        }
        else {
            Write-Host "Thinking..." -ForegroundColor Gray
            $suggestion = Invoke-PSAI -Mode "suggest" -Text $input
            Write-Host "Suggested: " -NoNewline -ForegroundColor Green
            Write-Host $suggestion -ForegroundColor Cyan
            Write-Host ""
        }
    }
}

# Main execution
if ($Help) {
    Show-Banner
    Show-Help
    exit 0
}

if ($Test) {
    Show-Banner
    Write-Host "Running tests..." -ForegroundColor Yellow
    Invoke-PSAI -Mode "test"
    exit 0
}

if ($Interactive) {
    Start-Interactive
    exit 0
}

if ($Command -eq "suggest" -and $InputText) {
    $result = Invoke-PSAI -Mode "suggest" -Text $InputText
    Write-Host $result
    exit 0
}

if ($Command -eq "fix" -and $InputText) {
    $result = Invoke-PSAI -Mode "fix" -Text $InputText
    Write-Host $result
    exit 0
}

# Default: show help
Show-Banner
Show-Help