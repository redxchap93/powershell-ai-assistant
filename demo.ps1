# PowerShell AI Assistant Demo
# This script demonstrates the AI suggesting and executing PowerShell commands

param(
    [switch]$Interactive
)

Write-Host "================================================" -ForegroundColor Cyan
Write-Host "  PowerShell AI Assistant - Live Demo" -ForegroundColor Yellow
Write-Host "  AI Suggests Commands → You Execute Them" -ForegroundColor Green
Write-Host "================================================" -ForegroundColor Cyan
Write-Host ""

# Function to get AI suggestion and optionally execute
function Invoke-AICommand {
    param(
        [string]$Request,
        [switch]$Execute
    )
    
    Write-Host "`n[Request] " -NoNewline -ForegroundColor Yellow
    Write-Host $Request -ForegroundColor White
    
    # Get suggestion from AI
    $suggestion = python lightweight_assistant.py --suggest $Request
    $command = $suggestion -replace "Suggested: ", ""
    
    Write-Host "[AI Says] " -NoNewline -ForegroundColor Cyan
    Write-Host $command -ForegroundColor Green
    
    if ($Execute) {
        Write-Host "[Executing...]" -ForegroundColor Magenta
        Write-Host "-------------------------------------------" -ForegroundColor Gray
        
        try {
            # Execute the suggested command
            $result = Invoke-Expression $command | Select-Object -First 10
            $result | Format-Table -AutoSize
        }
        catch {
            Write-Host "Error: $_" -ForegroundColor Red
        }
        
        Write-Host "-------------------------------------------" -ForegroundColor Gray
    }
}

if ($Interactive) {
    Write-Host "Interactive Mode - Type your requests" -ForegroundColor Green
    Write-Host "Commands: 'execute' to run last suggestion, 'exit' to quit`n" -ForegroundColor Yellow
    
    $lastSuggestion = ""
    
    while ($true) {
        $input = Read-Host "`nWhat would you like to do"
        
        if ($input -eq "exit") {
            Write-Host "Goodbye!" -ForegroundColor Green
            break
        }
        
        if ($input -eq "execute" -and $lastSuggestion) {
            Write-Host "[Executing: $lastSuggestion]" -ForegroundColor Magenta
            try {
                $result = Invoke-Expression $lastSuggestion | Select-Object -First 10
                $result | Format-Table -AutoSize
            }
            catch {
                Write-Host "Error: $_" -ForegroundColor Red
            }
            continue
        }
        
        # Get suggestion
        $suggestion = python lightweight_assistant.py --suggest $input
        $lastSuggestion = $suggestion -replace "Suggested: ", ""
        
        Write-Host "[AI Suggests] " -NoNewline -ForegroundColor Cyan
        Write-Host $lastSuggestion -ForegroundColor Green
        Write-Host "(Type 'execute' to run this command)" -ForegroundColor Yellow
    }
}
else {
    # Demo mode - predefined examples
    Write-Host "Demonstration Mode - AI suggests commands for common tasks`n" -ForegroundColor Green
    
    Write-Host "=== File Operations ===" -ForegroundColor Cyan
    Invoke-AICommand "list all files" -Execute
    
    Write-Host "`n=== System Information ===" -ForegroundColor Cyan
    Invoke-AICommand "disk space" -Execute
    
    Write-Host "`n=== Process Management ===" -ForegroundColor Cyan
    Invoke-AICommand "check cpu usage"
    Write-Host "(Not executing - requires extended monitoring)" -ForegroundColor Gray
    
    Write-Host "`n=== Network Info ===" -ForegroundColor Cyan
    Invoke-AICommand "network info"
    Write-Host "(Not executing - may display too much data)" -ForegroundColor Gray
    
    Write-Host "`n=== Syntax Fixing Demo ===" -ForegroundColor Cyan
    Write-Host "`n[Bad Syntax] " -NoNewline -ForegroundColor Yellow
    $badCode = "filename=test.txt"
    Write-Host $badCode -ForegroundColor Red
    
    $fixed = python lightweight_assistant.py --fix $badCode
    Write-Host "[Fixed]     " -NoNewline -ForegroundColor Green
    Write-Host ($fixed -replace "Fixed: ", "") -ForegroundColor Cyan
    
    Write-Host "`n================================================" -ForegroundColor Cyan
    Write-Host "  Demo Complete!" -ForegroundColor Green
    Write-Host "  Run with -Interactive for interactive mode" -ForegroundColor Yellow
    Write-Host "================================================" -ForegroundColor Cyan
}
