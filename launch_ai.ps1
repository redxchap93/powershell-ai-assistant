<#
.SYNOPSIS
Launch PowerShell AI Assistant

.DESCRIPTION
Starts the self-sufficient PowerShell AI model in interactive mode.
Works completely offline with specialized PowerShell knowledge.
#>

[CmdletBinding()]
param(
    [Parameter(Position=0)]
    [string]$Mode = "interactive",
    
    [string]$Query,
    
    [switch]$Execute,
    
    [switch]$BuildKnowledge,
    
    [switch]$Python
)

# Display banner
function Show-Banner {
    Clear-Host
    Write-Host "`n" + ("=" * 70) -ForegroundColor Cyan
    Write-Host "POWERSHELL AI ASSISTANT" -ForegroundColor Yellow
    Write-Host "Self-Sufficient Offline Model" -ForegroundColor Green
    Write-Host "Specialized for PowerShell Only" -ForegroundColor Cyan
    Write-Host "=" * 70 -ForegroundColor Cyan
    Write-Host "`n"
}

# Check prerequisites
function Test-Prerequisites {
    Write-Host "Checking prerequisites..." -ForegroundColor Gray
    
    $issues = @()
    
    # Check if PowerShell version is sufficient
    if ($PSVersionTable.PSVersion.Major -lt 5) {
        $issues += "PowerShell 5.0 or higher recommended (Current: $($PSVersionTable.PSVersion))"
    }
    
    # Check required files
    $requiredFiles = @(
        "ps_ai_executor.ps1",
        "offline_powershell_ai.py",
        "build_knowledge_base.ps1"
    )
    
    foreach ($file in $requiredFiles) {
        if (-not (Test-Path -Path $file)) {
            $issues += "Missing required file: $file"
        }
    }
    
    if ($issues.Count -gt 0) {
        Write-Host "`nPotential issues found:" -ForegroundColor Yellow
        foreach ($issue in $issues) {
            Write-Host "  - $issue" -ForegroundColor Red
        }
        Write-Host "`nSome features may not work correctly." -ForegroundColor Yellow
        return $false
    }
    
    Write-Host "All prerequisites satisfied." -ForegroundColor Green
    return $true
}

# Show main menu
function Show-MainMenu {
    param([string]$Selected = "1")
    
    Show-Banner
    
    $menuOptions = @(
        @{Key="1"; Text="Interactive PowerShell AI"; Description="Chat with the AI about PowerShell"},
        @{Key="2"; Text="Execute PowerShell AI"; Description="Run AI with execution capability"},
        @{Key="3"; Text="Build Knowledge Base"; Description="Collect PowerShell knowledge from system"},
        @{Key="4"; Text="Python AI Interface"; Description="Use Python-based AI (requires Python)"},
        @{Key="5"; Text="Quick Examples"; Description="See example queries"},
        @{Key="6"; Text="Help & Documentation"; Description="View help and usage"},
        @{Key="Q"; Text="Exit"; Description="Close the application"}
    )
    
    Write-Host "MAIN MENU`n" -ForegroundColor White
    
    foreach ($option in $menuOptions) {
        if ($option.Key -eq $Selected) {
            Write-Host "  [$($option.Key)] " -NoNewline -ForegroundColor Yellow
            Write-Host "$($option.Text)" -NoNewline -ForegroundColor White
            Write-Host " - $($option.Description)" -ForegroundColor Gray
        } else {
            Write-Host "  [$($option.Key)] " -NoNewline -ForegroundColor DarkGray
            Write-Host "$($option.Text)" -NoNewline -ForegroundColor DarkGray
            Write-Host " - $($option.Description)" -ForegroundColor DarkGray
        }
    }
    
    Write-Host "`nUse arrow keys to navigate, Enter to select, Q to quit" -ForegroundColor DarkCyan
}

# Run interactive selection
function Start-InteractiveMenu {
    $selected = "1"
    
    do {
        Show-MainMenu -Selected $selected
        
        $key = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
        
        switch ($key.VirtualKeyCode) {
            38 { # Up arrow
                $keys = @("1","2","3","4","5","6","Q")
                $idx = $keys.IndexOf($selected)
                if ($idx -gt 0) { $selected = $keys[$idx - 1] }
            }
            40 { # Down arrow
                $keys = @("1","2","3","4","5","6","Q")
                $idx = $keys.IndexOf($selected)
                if ($idx -lt $keys.Count - 1) { $selected = $keys[$idx + 1] }
            }
            13 { # Enter
                Process-MenuSelection -Selection $selected
                if ($selected -ne "Q") {
                    Write-Host "`nPress any key to return to menu..." -ForegroundColor Gray
                    $null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
                }
            }
            81 { # Q
                $selected = "Q"
                Process-MenuSelection -Selection $selected
            }
        }
        
    } while ($selected -ne "Q")
}

# Process menu selection
function Process-MenuSelection {
    param([string]$Selection)
    
    switch ($Selection) {
        "1" {
            Write-Host "`nStarting Interactive PowerShell AI..." -ForegroundColor Green
            .\ps_ai_executor.ps1 -Interactive
        }
        "2" {
            Write-Host "`nStarting PowerShell AI with execution..." -ForegroundColor Green
            $query = Read-Host "Enter your PowerShell request"
            if ($query) {
                .\ps_ai_executor.ps1 -Request $query -Execute
            }
        }
        "3" {
            Write-Host "`nBuilding Knowledge Base..." -ForegroundColor Green
            .\build_knowledge_base.ps1
        }
        "4" {
            Write-Host "`nStarting Python AI Interface..." -ForegroundColor Green
            if (Get-Command python -ErrorAction SilentlyContinue) {
                python offline_powershell_ai.py --interactive
            } elseif (Get-Command python3 -ErrorAction SilentlyContinue) {
                python3 offline_powershell_ai.py --interactive
            } else {
                Write-Host "Python not found. Please install Python 3.x" -ForegroundColor Red
            }
        }
        "5" {
            Show-Examples
        }
        "6" {
            Show-Help
        }
        "Q" {
            Write-Host "`nThank you for using PowerShell AI Assistant!" -ForegroundColor Green
            Write-Host "Goodbye!`n" -ForegroundColor Cyan
        }
    }
}

# Show examples
function Show-Examples {
    Show-Banner
    Write-Host "EXAMPLE QUERIES`n" -ForegroundColor White
    
    $examples = @(
        @{
            Category = "How-to Questions"
            Queries = @(
                "How do I list all files in a directory?",
                "How to check running processes?",
                "How do I create a new folder?",
                "How to read a text file?"
            )
        },
        @{
            Category = "Code Generation"
            Queries = @(
                "Create a script to find large files",
                "Generate code to monitor CPU usage",
                "Write a function to backup files",
                "Create a service status checker"
            )
        },
        @{
            Category = "Error Fixing"
            Queries = @(
                "Fix: Get-ChildItem access denied",
                "Error: The term is not recognized",
                "Fix cannot index into null array",
                "Error: Missing closing brace"
            )
        },
        @{
            Category = "Explanations"
            Queries = @(
                "What does Get-Process do?",
                "Explain PowerShell pipeline",
                "What are PowerShell modules?",
                "Explain error handling in PowerShell"
            )
        },
        @{
            Category = "System Tasks"
            Queries = @(
                "Get system information",
                "Check disk space",
                "List all services",
                "Monitor network connections"
            )
        }
    )
    
    foreach ($category in $examples) {
        Write-Host "$($category.Category):" -ForegroundColor Yellow
        foreach ($query in $category.Queries) {
            Write-Host "  • $query" -ForegroundColor Gray
        }
        Write-Host ""
    }
    
    Write-Host "Try these in interactive mode or use:" -ForegroundColor Cyan
    Write-Host "  .\ps_ai_executor.ps1 -Request 'your query here'" -ForegroundColor White
}

# Show help
function Show-Help {
    Show-Banner
    Write-Host "HELP & DOCUMENTATION`n" -ForegroundColor White
    
    Write-Host "About PowerShell AI Assistant:" -ForegroundColor Yellow
    Write-Host "  A self-sufficient AI model specialized exclusively for PowerShell." -ForegroundColor Gray
    Write-Host "  Works completely offline with built-in knowledge base." -ForegroundColor Gray
    Write-Host "  Can generate, explain, and execute PowerShell code." -ForegroundColor Gray
    Write-Host ""
    
    Write-Host "Available Components:" -ForegroundColor Yellow
    Write-Host "  1. ps_ai_executor.ps1 - PowerShell-based AI (recommended)" -ForegroundColor Gray
    Write-Host "  2. offline_powershell_ai.py - Python-based AI with SQLite knowledge base" -ForegroundColor Gray
    Write-Host "  3. build_knowledge_base.ps1 - Build knowledge from your system" -ForegroundColor Gray
    Write-Host ""
    
    Write-Host "Usage Examples:" -ForegroundColor Yellow
    Write-Host "  # Interactive mode" -ForegroundColor White
    Write-Host "  .\launch_ai.ps1" -ForegroundColor Gray
    Write-Host ""
    Write-Host "  # Direct query" -ForegroundColor White
    Write-Host "  .\ps_ai_executor.ps1 -Request 'list all files' -Execute" -ForegroundColor Gray
    Write-Host ""
    Write-Host "  # Build knowledge base" -ForegroundColor White
    Write-Host "  .\build_knowledge_base.ps1" -ForegroundColor Gray
    Write-Host ""
    
    Write-Host "Features:" -ForegroundColor Yellow
    Write-Host "  • Code generation for common tasks" -ForegroundColor Gray
    Write-Host "  • Error diagnosis and fixing" -ForegroundColor Gray
    Write-Host "  • PowerShell concept explanations" -ForegroundColor Gray
    Write-Host "  • System information retrieval" -ForegroundColor Gray
    Write-Host "  • Safe code execution (with -Execute flag)" -ForegroundColor Gray
    Write-Host ""
    
    Write-Host "Safety Notes:" -ForegroundColor Yellow
    Write-Host "  • Review generated code before executing" -ForegroundColor Gray
    Write-Host "  • Use -Execute flag with caution" -ForegroundColor Gray
    Write-Host "  • The AI runs completely offline" -ForegroundColor Gray
    Write-Host "  • No data is sent to external servers" -ForegroundColor Gray
}

# Direct command processing
function Process-DirectCommand {
    if ($BuildKnowledge) {
        Write-Host "Building knowledge base..." -ForegroundColor Green
        .\build_knowledge_base.ps1
        return
    }
    
    if ($Python) {
        if (Get-Command python -ErrorAction SilentlyContinue) {
            python offline_powershell_ai.py @PSBoundParameters
        } elseif (Get-Command python3 -ErrorAction SilentlyContinue) {
            python3 offline_powershell_ai.py @PSBoundParameters
        } else {
            Write-Host "Python not found. Using PowerShell version instead." -ForegroundColor Yellow
            .\ps_ai_executor.ps1 @PSBoundParameters
        }
        return
    }
    
    if ($Query) {
        .\ps_ai_executor.ps1 @PSBoundParameters
        return
    }
    
    # Default to interactive menu
    Start-InteractiveMenu
}

# Main execution
Show-Banner

if (Test-Prerequisites) {
    Process-DirectCommand
} else {
    Write-Host "`nContinuing with limited functionality..." -ForegroundColor Yellow
    Write-Host "Press any key to continue..." -ForegroundColor Gray
    $null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
    Process-DirectCommand
}