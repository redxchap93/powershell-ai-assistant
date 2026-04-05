<#
.SYNOPSIS
PowerShell AI Executor - Self-sufficient AI model specialized for PowerShell

.DESCRIPTION
A standalone PowerShell AI that can understand requests, generate PowerShell code,
and execute it directly. Works completely offline with built-in knowledge.

.PARAMETER Request
The natural language request or PowerShell question

.PARAMETER Execute
Execute the generated PowerShell code (use with caution)

.PARAMETER Interactive
Start interactive AI session

.EXAMPLE
.\ps_ai_executor.ps1 -Request "How do I list all files?"

.EXAMPLE
.\ps_ai_executor.ps1 -Request "Get system information" -Execute

.EXAMPLE
.\ps_ai_executor.ps1 -Interactive
#>

[CmdletBinding()]
param(
    [Parameter(Position=0)]
    [string]$Request,
    
    [switch]$Execute,
    
    [switch]$Interactive
)

# PowerShell AI Knowledge Base
$Script:PowerShellKnowledge = @{
    Cmdlets = @{
        "Get-ChildItem" = "Lists items in a directory"
        "Get-Process" = "Gets running processes"
        "Get-Service" = "Gets services"
        "Get-Content" = "Gets file content"
        "Set-Content" = "Sets file content"
        "New-Item" = "Creates new items"
        "Remove-Item" = "Removes items"
        "Copy-Item" = "Copies items"
        "Move-Item" = "Moves items"
        "Rename-Item" = "Renames items"
        "Invoke-WebRequest" = "Downloads content from web"
        "Invoke-Expression" = "Runs PowerShell expression"
        "Select-Object" = "Selects object properties"
        "Where-Object" = "Filters objects"
        "ForEach-Object" = "Processes each object"
        "Sort-Object" = "Sorts objects"
        "Group-Object" = "Groups objects"
        "Measure-Object" = "Measures object properties"
        "Export-Csv" = "Exports to CSV"
        "Import-Csv" = "Imports from CSV"
        "ConvertTo-Json" = "Converts to JSON"
        "ConvertFrom-Json" = "Converts from JSON"
        "Get-Date" = "Gets current date/time"
        "Get-Random" = "Gets random number"
        "Get-Help" = "Gets help"
        "Get-Command" = "Gets commands"
        "Get-Member" = "Gets object members"
    }
    
    CommonPatterns = @{
        "list_files" = "Get-ChildItem -Path . -File"
        "list_dirs" = "Get-ChildItem -Path . -Directory"
        "find_file" = "Get-ChildItem -Path . -Recurse -Filter '*.txt' -File"
        "process_by_cpu" = "Get-Process | Sort-Object CPU -Descending | Select-Object -First 10"
        "service_status" = "Get-Service | Where-Object {$_.Status -eq 'Running'}"
        "read_lines" = "Get-Content -Path 'file.txt' | ForEach-Object { $_.Trim() }"
        "count_lines" = "(Get-Content -Path 'file.txt').Count"
        "file_size" = "Get-ChildItem -Path 'file.txt' | Select-Object Name, Length"
        "disk_space" = "Get-PSDrive | Where-Object {$_.Free} | Select-Object Name, Used, Free"
        "system_info" = "Get-ComputerInfo"
        "network_info" = "Get-NetIPConfiguration"
        "create_dir" = "New-Item -Path 'C:\NewFolder' -ItemType Directory"
        "delete_file" = "Remove-Item -Path 'C:\file.txt' -Force"
        "copy_files" = "Copy-Item -Path 'C:\source\*' -Destination 'C:\destination' -Recurse"
        "rename_file" = "Rename-Item -Path 'C:\old.txt' -NewName 'new.txt'"
        "download_file" = "Invoke-WebRequest -Uri 'https://example.com/file.txt' -OutFile 'file.txt'"
        "json_parse" = "$json = Get-Content -Path 'data.json' | ConvertFrom-Json"
        "csv_export" = "Get-Process | Export-Csv -Path 'processes.csv' -NoTypeInformation"
    }
    
    ErrorFixes = @{
        "missing_dollar" = "Add $ before variable names"
        "missing_quotes" = "Wrap strings in quotes"
        "pipe_spacing" = "Add spaces around pipe operator |"
        "parameter_spacing" = "Add space after dash in parameters"
        "missing_braces" = "Ensure { and } are properly paired"
    }
}

function Get-RequestType {
    param([string]$Request)
    
    $requestLower = $Request.ToLower()
    
    if ($requestLower -match "how|how to|how do i|how can i") {
        return "how_to"
    }
    elseif ($requestLower -match "what|what is|what does|explain") {
        return "explanation"
    }
    elseif ($requestLower -match "fix|error|problem|issue|not working") {
        return "fix_error"
    }
    elseif ($requestLower -match "create|make|build|generate|write") {
        return "create_code"
    }
    elseif ($requestLower -match "list|show|get|find|search") {
        return "retrieve_info"
    }
    else {
        return "general"
    }
}

function Get-PowerShellCode {
    param([string]$Request)
    
    $requestLower = $Request.ToLower()
    $requestType = Get-RequestType -Request $Request
    
    # Map common requests to code patterns
    $requestMappings = @{
        "list files" = "list_files"
        "list directories" = "list_dirs"
        "find file" = "find_file"
        "check processes" = "process_by_cpu"
        "check services" = "service_status"
        "read file" = "read_lines"
        "count lines" = "count_lines"
        "check disk space" = "disk_space"
        "system information" = "system_info"
        "network information" = "network_info"
        "create directory" = "create_dir"
        "delete file" = "delete_file"
        "copy files" = "copy_files"
        "download file" = "download_file"
        "parse json" = "json_parse"
        "export to csv" = "csv_export"
    }
    
    # Check for direct pattern matches
    foreach ($key in $requestMappings.Keys) {
        if ($requestLower -match $key) {
            $patternKey = $requestMappings[$key]
            if ($Script:PowerShellKnowledge.CommonPatterns.ContainsKey($patternKey)) {
                return $Script:PowerShellKnowledge.CommonPatterns[$patternKey]
            }
        }
    }
    
    # Check for cmdlet requests
    foreach ($cmdlet in $Script:PowerShellKnowledge.Cmdlets.Keys) {
        if ($requestLower -match $cmdlet.ToLower().Replace("-", " ")) {
            # Generate example usage based on cmdlet
            switch -Wildcard ($cmdlet) {
                "Get-ChildItem" { return "Get-ChildItem -Path C:\ -File -Recurse" }
                "Get-Process" { return "Get-Process -Name chrome | Select-Object Name, CPU, WorkingSet" }
                "Get-Service" { return "Get-Service -Name WinRM | Select-Object Name, Status, StartType" }
                "Get-Content" { return "Get-Content -Path 'file.txt' -First 10" }
                default { return "$cmdlet -Parameter Example" }
            }
        }
    }
    
    # Generate based on keywords
    $keywords = @{
        "loop" = "for (`$i=0; `$i -lt 10; `$i++) { Write-Host `"Iteration: `$i`" }"
        "condition" = "if (`$value -gt 10) { Write-Host `"Value is greater than 10`" } else { Write-Host `"Value is 10 or less`" }"
        "function" = "function MyFunction { param(`$InputValue) `$result = `$InputValue * 2 return `$result }"
        "array" = "`$array = @(1, 2, 3, 4, 5)`nforeach (`$item in `$array) { Write-Host `$item }"
        "file" = "Get-Content -Path `"file.txt`" | ForEach-Object { `$_.ToUpper() }"
    }
    
    foreach ($keyword in $keywords.Keys) {
        if ($requestLower -match $keyword) {
            return $keywords[$keyword]
        }
    }
    
    # Default template
    return @"
# PowerShell Script
# Generated by PowerShell AI

Write-Host "Starting script..."

# Your code here
`$processes = Get-Process | Select-Object -First 5
`$processes | Format-Table -AutoSize

Write-Host "Script completed."
"@
}

function Get-Explanation {
    param([string]$Request)
    
    $requestLower = $Request.ToLower()
    
    # Check for cmdlet explanations
    foreach ($cmdlet in $Script:PowerShellKnowledge.Cmdlets.Keys) {
        $cmdletLower = $cmdlet.ToLower()
        if ($requestLower -match $cmdletLower -or $requestLower -match $cmdletLower.Replace("-", " ")) {
            $description = $Script:PowerShellKnowledge.Cmdlets[$cmdlet]
            return @"
**$cmdlet** - $description

**Common Parameters:**
- -Path: Specifies the path
- -Name: Specifies the name  
- -Value: Specifies the value
- -Filter: Filters the results
- -Recurse: Processes items recursively

**Example:**
```powershell
$cmdlet -Path C:\Windows
```
"@
        }
    }
    
    # General PowerShell explanation
    return @"
PowerShell is a task automation and configuration management framework from Microsoft.

**Key Features:**
- Object-oriented pipeline
- Extensive built-in cmdlets
- Scripting language with .NET integration
- Remote management capabilities
- Consistent syntax and naming

**Basic Syntax:**
```powershell
Verb-Noun -Parameter Value
```
"@
}

function Get-HowTo {
    param([string]$Request)
    
    $code = Get-PowerShellCode -Request $Request
    $explanation = Get-Explanation -Request $Request
    
    return @"
Here's how to accomplish this in PowerShell:

**Code:**
```powershell
$code
```

**Explanation:**
$explanation

**Steps:**
1. Open PowerShell
2. Copy and paste the code above
3. Modify parameters as needed
4. Press Enter to execute
"@
}

function Get-ErrorFix {
    param([string]$Request)
    
    # Common error patterns and fixes
    $errorPatterns = @{
        "cannot find.*parameter" = "Check parameter spelling and ensure it exists for the cmdlet"
        "the term .* is not recognized" = "Cmdlet might not be installed or spelled incorrectly"
        "access is denied" = "Run PowerShell as Administrator"
        "cannot index into a null array" = "Variable is null, check if it was initialized"
        "missing .* in .* statement" = "Check syntax, ensure proper structure"
    }
    
    foreach ($pattern in $errorPatterns.Keys) {
        if ($Request -match $pattern) {
            $fix = $errorPatterns[$pattern]
            return @"
**Error Pattern:** $pattern
**Fix:** $fix

**Before (Error):**
```powershell
# Your code with error
```

**After (Fixed):**
```powershell
# Corrected code
# Example: Get-ChildItem -Path C:\ -File
```
"@
        }
    }
    
    return @"
**General Error Fixing Steps:**
1. Read the error message carefully
2. Check cmdlet spelling: Use Get-Command to verify
3. Check parameter names and values
4. Ensure proper syntax (quotes, braces, parentheses)
5. Check variable scope and initialization
6. Use -ErrorAction SilentlyContinue for non-critical errors

**Example Debugging:**
```powershell
# Add debugging
`$ErrorActionPreference = 'Stop'
try {
    # Your code here
} catch {
    Write-Host "Error: `$_"
}
```
"@
}

function Invoke-PowerShellAI {
    param([string]$Request, [switch]$Execute)
    
    Write-Host "`n" + ("=" * 70) -ForegroundColor Cyan
    Write-Host "PowerShell AI Assistant" -ForegroundColor Yellow
    Write-Host "=" * 70 -ForegroundColor Cyan
    Write-Host "Request: $Request`n" -ForegroundColor White
    
    $requestType = Get-RequestType -Request $Request
    
    switch ($requestType) {
        "how_to" {
            $response = Get-HowTo -Request $Request
            Write-Host $response -ForegroundColor Green
        }
        "explanation" {
            $response = Get-Explanation -Request $Request
            Write-Host $response -ForegroundColor Cyan
        }
        "fix_error" {
            $response = Get-ErrorFix -Request $Request
            Write-Host $response -ForegroundColor Yellow
        }
        "create_code" {
            $code = Get-PowerShellCode -Request $Request
            Write-Host "**Generated PowerShell Code:**`n" -ForegroundColor Green
            Write-Host "```powershell" -ForegroundColor DarkGray
            Write-Host $code -ForegroundColor White
            Write-Host "````n" -ForegroundColor DarkGray
            
            if ($Execute) {
                Write-Host "Executing code...`n" -ForegroundColor Yellow
                try {
                    Invoke-Expression -Command $code
                    Write-Host "`nExecution completed successfully." -ForegroundColor Green
                } catch {
                    Write-Host "`nError during execution: $_" -ForegroundColor Red
                }
            } else {
                Write-Host "To execute this code, add -Execute parameter" -ForegroundColor Gray
            }
        }
        "retrieve_info" {
            $code = Get-PowerShellCode -Request $Request
            Write-Host "**Code to retrieve information:**`n" -ForegroundColor Green
            Write-Host "```powershell" -ForegroundColor DarkGray
            Write-Host $code -ForegroundColor White
            Write-Host "````n" -ForegroundColor DarkGray
            
            if ($Execute) {
                Write-Host "Executing code...`n" -ForegroundColor Yellow
                try {
                    Invoke-Expression -Command $code
                } catch {
                    Write-Host "`nError: $_" -ForegroundColor Red
                }
            }
        }
        default {
            $code = Get-PowerShellCode -Request $Request
            Write-Host "**Suggested PowerShell Code:**`n" -ForegroundColor Green
            Write-Host "```powershell" -ForegroundColor DarkGray
            Write-Host $code -ForegroundColor White
            Write-Host "````n" -ForegroundColor DarkGray
            
            if ($Execute) {
                Write-Host "Executing code...`n" -ForegroundColor Yellow
                try {
                    Invoke-Expression -Command $code
                } catch {
                    Write-Host "`nError: $_" -ForegroundColor Red
                }
            }
        }
    }
    
    Write-Host "`n" + ("=" * 70) -ForegroundColor Cyan
}

function Start-InteractiveAI {
    Clear-Host
    Write-Host "`n" + ("=" * 70) -ForegroundColor Cyan
    Write-Host "PowerShell AI Assistant - Interactive Mode" -ForegroundColor Yellow
    Write-Host "Type 'exit' to quit, 'help' for commands" -ForegroundColor Gray
    Write-Host "=" * 70 -ForegroundColor Cyan
    
    while ($true) {
        $userInput = Read-Host "`nPS AI"
        
        if ([string]::IsNullOrWhiteSpace($userInput)) {
            continue
        }
        
        if ($userInput.ToLower() -in @("exit", "quit", "q")) {
            Write-Host "Goodbye!" -ForegroundColor Green
            break
        }
        
        if ($userInput.ToLower() -in @("help", "?")) {
            Show-Help
            continue
        }
        
        if ($userInput.ToLower() -eq "clear") {
            Clear-Host
            continue
        }
        
        # Ask if user wants to execute
        $executeChoice = Read-Host "Execute code? (y/N)"
        $execute = $executeChoice.ToLower() -eq "y"
        
        Invoke-PowerShellAI -Request $userInput -Execute:$execute
    }
}

function Show-Help {
    Write-Host @"

PowerShell AI Assistant Help
============================

**Usage:**
.\ps_ai_executor.ps1 -Request "your request" [-Execute]
.\ps_ai_executor.ps1 -Interactive

**Examples:**
- .\ps_ai_executor.ps1 -Request "How do I list files?"
- .\ps_ai_executor.ps1 -Request "Get system info" -Execute
- .\ps_ai_executor.ps1 -Interactive

**Request Types:**
- How-to questions: "How do I..."
- Explanations: "What does Get-Process do?"
- Error fixes: "Fix: Get-ChildItem error"
- Code generation: "Create script to find large files"
- Information retrieval: "List all services"

**Interactive Mode Commands:**
- help: Show this help
- clear: Clear screen
- exit: Exit interactive mode

**Features:**
- Works completely offline
- Specialized for PowerShell only
- Can execute generated code (with -Execute)
- Built-in knowledge of PowerShell cmdlets and patterns

"@ -ForegroundColor Cyan
}

# Main execution
if ($Interactive) {
    Start-InteractiveAI
} elseif ($Request) {
    Invoke-PowerShellAI -Request $Request -Execute:$Execute
} else {
    Show-Help
}