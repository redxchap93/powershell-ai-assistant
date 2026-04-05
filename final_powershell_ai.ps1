# PowerShell AI Assistant - Final Self-Sufficient Version
# Works completely offline, specialized for PowerShell only

[CmdletBinding()]
param(
    [Parameter(Position=0)]
    [string]$Request,
    
    [switch]$Execute,
    
    [switch]$Interactive
)

# PowerShell Knowledge Base (completely offline)
$PowerShellKB = @{
    # Core cmdlets with descriptions
    Cmdlets = @{
        "Get-ChildItem" = "Lists files and directories"
        "Get-Process" = "Gets running processes"
        "Get-Service" = "Gets Windows services"
        "Get-Content" = "Reads file content"
        "Set-Content" = "Writes to files"
        "New-Item" = "Creates new items"
        "Remove-Item" = "Deletes items"
        "Copy-Item" = "Copies items"
        "Move-Item" = "Moves items"
        "Invoke-WebRequest" = "Downloads from web"
        "Select-Object" = "Selects properties"
        "Where-Object" = "Filters objects"
        "ForEach-Object" = "Processes each object"
        "Sort-Object" = "Sorts objects"
        "Export-Csv" = "Exports to CSV"
        "Import-Csv" = "Imports from CSV"
    }
    
    # Common patterns for code generation
    Patterns = @{
        "list files" = "Get-ChildItem -Path . -File"
        "list directories" = "Get-ChildItem -Path . -Directory"
        "find files" = "Get-ChildItem -Path . -Recurse -Filter '*.txt' -File"
        "top processes" = "Get-Process | Sort-Object CPU -Descending | Select-Object -First 10"
        "running services" = "Get-Service | Where-Object {`$_.Status -eq 'Running'}"
        "system information" = "Get-ComputerInfo"
        "disk space" = "Get-PSDrive | Where-Object {`$_.Free} | Select-Object Name, Used, Free"
        "create folder" = "New-Item -Path 'C:\NewFolder' -ItemType Directory"
        "read file" = "Get-Content -Path 'file.txt' -First 10"
    }
    
    # Error solutions
    ErrorFixes = @{
        "not recognized" = "Check cmdlet spelling or install required module"
        "access denied" = "Run PowerShell as Administrator"
        "cannot find path" = "Check if path exists and is accessible"
        "missing parameter" = "Check parameter name and syntax"
    }
}

function Get-AIResponse {
    param([string]$UserRequest)
    
    $request = $UserRequest.ToLower()
    
    # Check for pattern matches
    foreach ($pattern in $PowerShellKB.Patterns.Keys) {
        if ($request -match $pattern) {
            $code = $PowerShellKB.Patterns[$pattern]
            return @{
                Type = "code"
                Code = $code
                Explanation = "This command will $pattern"
            }
        }
    }
    
    # Check for cmdlet explanations
    foreach ($cmdlet in $PowerShellKB.Cmdlets.Keys) {
        $cmdletLower = $cmdlet.ToLower().Replace("-", " ")
        if ($request -match $cmdletLower) {
            return @{
                Type = "explanation"
                Title = $cmdlet
                Description = $PowerShellKB.Cmdlets[$cmdlet]
                Example = "$cmdlet -Path C:\Windows"
            }
        }
    }
    
    # Check for error fixes
    foreach ($error in $PowerShellKB.ErrorFixes.Keys) {
        if ($request -match $error) {
            return @{
                Type = "error_fix"
                Error = $error
                Solution = $PowerShellKB.ErrorFixes[$error]
            }
        }
    }
    
    # Default response
    return @{
        Type = "help"
        Message = "I can help with PowerShell commands. Try asking about:`n- Listing files or directories`n- Checking processes or services`n- File operations`n- System information"
    }
}

function Show-Response {
    param($Response, [switch]$ExecuteCode)
    
    switch ($Response.Type) {
        "code" {
            Write-Host "`n" + ("="*60) -ForegroundColor Cyan
            Write-Host "POWERSHELL AI - CODE GENERATION" -ForegroundColor Yellow
            Write-Host "="*60 -ForegroundColor Cyan
            
            Write-Host "`nGenerated PowerShell Code:" -ForegroundColor Green
            Write-Host "-------------------------" -ForegroundColor DarkGray
            Write-Host $Response.Code -ForegroundColor White
            Write-Host "-------------------------" -ForegroundColor DarkGray
            
            Write-Host "`nExplanation:" -ForegroundColor Cyan
            Write-Host $Response.Explanation -ForegroundColor Gray
            
            if ($ExecuteCode) {
                Write-Host "`n" + ("-"*60) -ForegroundColor Yellow
                Write-Host "EXECUTING CODE..." -ForegroundColor Yellow
                Write-Host "-"*60 -ForegroundColor Yellow
                
                try {
                    Invoke-Expression -Command $Response.Code
                    Write-Host "`nExecution completed successfully." -ForegroundColor Green
                } catch {
                    Write-Host "`nError during execution: $_" -ForegroundColor Red
                }
            } else {
                Write-Host "`nTo execute this code, use the -Execute parameter" -ForegroundColor DarkYellow
            }
        }
        
        "explanation" {
            Write-Host "`n" + ("="*60) -ForegroundColor Cyan
            Write-Host "POWERSHELL AI - EXPLANATION" -ForegroundColor Yellow
            Write-Host "="*60 -ForegroundColor Cyan
            
            Write-Host "`nCommand: $($Response.Title)" -ForegroundColor Green
            Write-Host "Description: $($Response.Description)" -ForegroundColor White
            
            Write-Host "`nExample Usage:" -ForegroundColor Cyan
            Write-Host $Response.Example -ForegroundColor Gray
            
            Write-Host "`nLearn more:" -ForegroundColor DarkCyan
            Write-Host "Get-Help $($Response.Title) -Detailed" -ForegroundColor Gray
        }
        
        "error_fix" {
            Write-Host "`n" + ("="*60) -ForegroundColor Cyan
            Write-Host "POWERSHELL AI - ERROR FIX" -ForegroundColor Yellow
            Write-Host "="*60 -ForegroundColor Cyan
            
            Write-Host "`nError Pattern: $($Response.Error)" -ForegroundColor Red
            Write-Host "Solution: $($Response.Solution)" -ForegroundColor Green
            
            Write-Host "`nTroubleshooting steps:" -ForegroundColor Cyan
            Write-Host "1. Check command spelling" -ForegroundColor Gray
            Write-Host "2. Verify parameters are correct" -ForegroundColor Gray
            Write-Host "3. Check if module needs to be imported" -ForegroundColor Gray
            Write-Host "4. Run as Administrator if needed" -ForegroundColor Gray
        }
        
        default {
            Write-Host "`n" + ("="*60) -ForegroundColor Cyan
            Write-Host "POWERSHELL AI ASSISTANT" -ForegroundColor Yellow
            Write-Host "="*60 -ForegroundColor Cyan
            
            Write-Host "`n$($Response.Message)" -ForegroundColor White
            
            Write-Host "`nAvailable Commands:" -ForegroundColor Green
            Write-Host "-------------------" -ForegroundColor DarkGray
            foreach ($cmdlet in $PowerShellKB.Cmdlets.Keys | Sort-Object) {
                Write-Host "- $cmdlet" -ForegroundColor Gray
            }
        }
    }
    
    Write-Host "`n" + ("="*60) -ForegroundColor Cyan
}

function Start-InteractiveMode {
    Clear-Host
    Write-Host "`n" + ("="*60) -ForegroundColor Cyan
    Write-Host "POWERSHELL AI - INTERACTIVE MODE" -ForegroundColor Yellow
    Write-Host "Type 'exit' to quit, 'help' for commands" -ForegroundColor Gray
    Write-Host "="*60 -ForegroundColor Cyan
    
    while ($true) {
        $userInput = Read-Host "`nPS AI"
        
        if ([string]::IsNullOrWhiteSpace($userInput)) {
            continue
        }
        
        if ($userInput.ToLower() -in @("exit", "quit", "q")) {
            Write-Host "`nGoodbye! Happy PowerShell scripting!" -ForegroundColor Green
            break
        }
        
        if ($userInput.ToLower() -in @("help", "?")) {
            Write-Host "`nAvailable commands:" -ForegroundColor Cyan
            Write-Host "- Ask about PowerShell commands" -ForegroundColor Gray
            Write-Host "- Request code generation" -ForegroundColor Gray
            Write-Host "- Ask for error fixes" -ForegroundColor Gray
            Write-Host "- Type 'exit' to quit" -ForegroundColor Gray
            continue
        }
        
        if ($userInput.ToLower() -eq "clear") {
            Clear-Host
            continue
        }
        
        # Ask if user wants to execute code
        $executeChoice = $false
        if ($userInput -match "list|get|find|check|show") {
            $choice = Read-Host "Execute this code? (y/N)"
            $executeChoice = $choice.ToLower() -eq "y"
        }
        
        $response = Get-AIResponse -UserRequest $userInput
        Show-Response -Response $response -ExecuteCode:$executeChoice
    }
}

# Main execution
if ($Interactive) {
    Start-InteractiveMode
} elseif ($Request) {
    $response = Get-AIResponse -UserRequest $Request
    Show-Response -Response $response -ExecuteCode:$Execute
} else {
    # Show help
    Write-Host "`n" + ("="*60) -ForegroundColor Cyan
    Write-Host "POWERSHELL AI ASSISTANT" -ForegroundColor Yellow
    Write-Host "Self-Sufficient Offline Model" -ForegroundColor Green
    Write-Host "="*60 -ForegroundColor Cyan
    
    Write-Host @"

Usage:
  .\final_powershell_ai.ps1 -Request "your query" [-Execute]
  .\final_powershell_ai.ps1 -Interactive

Examples:
  .\final_powershell_ai.ps1 -Request "list files"
  .\final_powershell_ai.ps1 -Request "get processes" -Execute
  .\final_powershell_ai.ps1 -Interactive

Features:
  • Works completely offline
  • Specialized for PowerShell only
  • Code generation and execution
  • Error diagnosis and fixes
  • Command explanations

"@ -ForegroundColor White
}