<#
.SYNOPSIS
Build PowerShell AI Knowledge Base

.DESCRIPTION
Collects PowerShell knowledge from the local system and builds a comprehensive
knowledge base for the offline AI model.
#>

[CmdletBinding()]
param(
    [string]$OutputPath = "powershell_knowledge.json"
)

function Get-PowerShellCmdlets {
    Write-Host "Collecting PowerShell cmdlets..." -ForegroundColor Yellow
    
    $cmdlets = @()
    
    # Get all available cmdlets
    $allCommands = Get-Command -CommandType Cmdlet, Function, Alias | 
                   Select-Object Name, CommandType, Source, Version |
                   Sort-Object Name
    
    foreach ($cmd in $allCommands) {
        try {
            # Get help information
            $help = Get-Help -Name $cmd.Name -ErrorAction SilentlyContinue
            
            $cmdletInfo = @{
                Name = $cmd.Name
                Type = $cmd.CommandType.ToString()
                Source = $cmd.Source
                Description = if ($help.Description) { $help.Description.Text } else { "" }
                Syntax = @()
                Examples = @()
                Parameters = @()
            }
            
            # Get syntax
            if ($help.syntax) {
                foreach ($syntaxItem in $help.syntax.syntaxItem) {
                    $cmdletInfo.Syntax += $syntaxItem.ToString()
                }
            }
            
            # Get examples
            if ($help.examples) {
                foreach ($example in $help.examples.example) {
                    $cmdletInfo.Examples += @{
                        Title = $example.title
                        Code = $example.code
                        Remarks = $example.remarks.text
                    }
                }
            }
            
            # Get parameters
            if ($help.parameters) {
                foreach ($param in $help.parameters.parameter) {
                    $cmdletInfo.Parameters += @{
                        Name = $param.name
                        Description = $param.description.text
                        Required = $param.required
                        Position = $param.position
                        DefaultValue = $param.defaultValue
                    }
                }
            }
            
            $cmdlets += $cmdletInfo
            
            if ($cmdlets.Count % 100 -eq 0) {
                Write-Host "Collected $($cmdlets.Count) cmdlets..." -ForegroundColor Gray
            }
            
        } catch {
            Write-Verbose "Error processing $($cmd.Name): $_"
        }
    }
    
    Write-Host "Collected $($cmdlets.Count) cmdlets total." -ForegroundColor Green
    return $cmdlets
}

function Get-CommonPatterns {
    Write-Host "Building common patterns..." -ForegroundColor Yellow
    
    $patterns = @{
        # File System Operations
        "list_files_current_dir" = "Get-ChildItem -Path . -File"
        "list_dirs_current_dir" = "Get-ChildItem -Path . -Directory"
        "list_all_files_recursive" = "Get-ChildItem -Path . -Recurse -File"
        "find_files_by_extension" = "Get-ChildItem -Path . -Recurse -Filter '*.txt' -File"
        "find_files_by_name" = "Get-ChildItem -Path . -Recurse -Filter '*search*' -File"
        "get_file_size" = "Get-ChildItem -Path 'file.txt' | Select-Object Name, Length, LastWriteTime"
        "get_large_files" = "Get-ChildItem -Path . -Recurse -File | Where-Object {$_.Length -gt 10MB} | Sort-Object Length -Descending"
        
        # Process Operations
        "list_all_processes" = "Get-Process"
        "list_processes_by_name" = "Get-Process -Name chrome"
        "top_cpu_processes" = "Get-Process | Sort-Object CPU -Descending | Select-Object -First 10"
        "top_memory_processes" = "Get-Process | Sort-Object WorkingSet -Descending | Select-Object -First 10"
        "kill_process_by_name" = "Get-Process -Name notepad | Stop-Process -Force"
        
        # Service Operations
        "list_all_services" = "Get-Service"
        "running_services" = "Get-Service | Where-Object {$_.Status -eq 'Running'}"
        "stopped_services" = "Get-Service | Where-Object {$_.Status -eq 'Stopped'}"
        "start_service" = "Start-Service -Name 'ServiceName'"
        "stop_service" = "Stop-Service -Name 'ServiceName'"
        "restart_service" = "Restart-Service -Name 'ServiceName'"
        
        # System Information
        "system_info" = "Get-ComputerInfo"
        "os_info" = "Get-CimInstance -ClassName Win32_OperatingSystem | Select-Object Caption, Version, BuildNumber"
        "cpu_info" = "Get-CimInstance -ClassName Win32_Processor | Select-Object Name, NumberOfCores, MaxClockSpeed"
        "memory_info" = "Get-CimInstance -ClassName Win32_PhysicalMemory | Select-Object Capacity, Speed, Manufacturer"
        "disk_info" = "Get-PSDrive | Where-Object {$_.Free} | Select-Object Name, Used, Free, @{Name='UsedPercent';Expression={[math]::Round(($_.Used/($_.Used+$_.Free))*100,2)}}"
        "network_info" = "Get-NetIPConfiguration | Select-Object InterfaceAlias, IPv4Address, IPv4DefaultGateway"
        
        # File Content Operations
        "read_file" = "Get-Content -Path 'file.txt'"
        "read_first_lines" = "Get-Content -Path 'file.txt' -First 10"
        "read_last_lines" = "Get-Content -Path 'file.txt' -Tail 10"
        "count_lines" = "(Get-Content -Path 'file.txt').Count"
        "find_text_in_file" = "Select-String -Path 'file.txt' -Pattern 'searchtext'"
        "replace_text_in_file" = "(Get-Content -Path 'file.txt') -replace 'old', 'new' | Set-Content -Path 'file.txt'"
        
        # Data Manipulation
        "filter_objects" = "Get-Process | Where-Object {$_.CPU -gt 50}"
        "select_properties" = "Get-Process | Select-Object Name, CPU, WorkingSet"
        "sort_objects" = "Get-Process | Sort-Object CPU -Descending"
        "group_objects" = "Get-Process | Group-Object Company"
        "measure_objects" = "Get-ChildItem -Path . -File | Measure-Object -Property Length -Sum -Average -Maximum -Minimum"
        "foreach_processing" = "Get-ChildItem -Path . -File | ForEach-Object { Write-Host $_.Name }"
        
        # Export/Import
        "export_to_csv" = "Get-Process | Export-Csv -Path 'processes.csv' -NoTypeInformation"
        "import_from_csv" = "$data = Import-Csv -Path 'data.csv'"
        "export_to_json" = "Get-Process | Select-Object -First 5 | ConvertTo-Json | Set-Content -Path 'processes.json'"
        "import_from_json" = "$json = Get-Content -Path 'data.json' | ConvertFrom-Json"
        
        # Variables and Types
        "create_variable" = "$variable = 'value'"
        "create_array" = "$array = @(1, 2, 3, 4, 5)"
        "create_hashtable" = "$hash = @{Key1='Value1'; Key2='Value2'}"
        "create_custom_object" = "$object = [PSCustomObject]@{Name='John'; Age=30; City='NYC'}"
        
        # Control Flow
        "if_statement" = "if ($condition) { # true block } else { # false block }"
        "switch_statement" = "switch ($value) { 'A' { # case A } 'B' { # case B } default { # default } }"
        "for_loop" = "for ($i=0; $i -lt 10; $i++) { Write-Host `"Iteration: $i`" }"
        "foreach_loop" = "foreach ($item in $collection) { Write-Host $item }"
        "while_loop" = "while ($condition) { # loop body }"
        "do_while" = "do { # loop body } while ($condition)"
        
        # Functions
        "simple_function" = "function Get-Greeting { param($Name) `"Hello, $Name!`" }"
        "advanced_function" = @"
function Get-SystemInfo {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory=$true)]
        [string]$ComputerName,
        
        [switch]$Detailed
    )
    
    process {
        # Function logic here
        $info = Get-CimInstance -ClassName Win32_ComputerSystem -ComputerName $ComputerName
        
        if ($Detailed) {
            return $info | Select-Object *
        } else {
            return $info | Select-Object Name, Manufacturer, Model
        }
    }
}
"@
        
        # Error Handling
        "try_catch" = @"
try {
    # Code that might throw an error
    Get-Item -Path 'nonexistent.txt' -ErrorAction Stop
} catch {
    Write-Host "Error occurred: $_" -ForegroundColor Red
    # Handle error
} finally {
    # Cleanup code
}
"@
        
        "error_action" = "Get-ChildItem -Path 'nonexistent' -ErrorAction SilentlyContinue"
        
        # Modules and Packages
        "list_modules" = "Get-Module -ListAvailable"
        "import_module" = "Import-Module -Name ModuleName"
        "install_module" = "Install-Module -Name ModuleName -Force -AllowClobber"
        "update_module" = "Update-Module -Name ModuleName"
        
        # Remote Management
        "enter_pssession" = "Enter-PSSession -ComputerName RemoteComputer"
        "invoke_command" = "Invoke-Command -ComputerName RemoteComputer -ScriptBlock { Get-Process }"
        "new_pssession" = "$session = New-PSSession -ComputerName RemoteComputer"
        
        # Registry Operations
        "get_registry_value" = "Get-ItemProperty -Path 'HKLM:\Software\Microsoft\Windows\CurrentVersion' -Name 'ProgramFilesDir'"
        "set_registry_value" = "Set-ItemProperty -Path 'HKCU:\Software\MyApp' -Name 'Setting' -Value 'NewValue'"
        "new_registry_key" = "New-Item -Path 'HKCU:\Software\MyApp' -Force"
        
        # Event Log
        "get_event_log" = "Get-EventLog -LogName Application -Newest 10"
        "filter_event_log" = "Get-EventLog -LogName System -EntryType Error -Newest 20"
        
        # Scheduled Tasks
        "get_scheduled_tasks" = "Get-ScheduledTask"
        "create_scheduled_task" = @"
$action = New-ScheduledTaskAction -Execute 'PowerShell.exe' -Argument '-File C:\Script.ps1'
$trigger = New-ScheduledTaskTrigger -Daily -At 9am
Register-ScheduledTask -TaskName 'MyTask' -Action $action -Trigger $trigger -Description 'Daily task'
"@
    }
    
    Write-Host "Built $($patterns.Count) common patterns." -ForegroundColor Green
    return $patterns
}

function Get-ErrorSolutions {
    Write-Host "Collecting error solutions..." -ForegroundColor Yellow
    
    $errorSolutions = @{
        # Common PowerShell errors and solutions
        "The term '.*' is not recognized as the name of a cmdlet" = @{
            Description = "Cmdlet not found"
            Solution = "Check cmdlet spelling, ensure module is imported, or install required module"
            Example = "Get-Command -Name *Item* to find similar cmdlets"
        }
        "Cannot find a parameter with name '.*'" = @{
            Description = "Invalid parameter name"
            Solution = "Check parameter spelling, use Get-Help to see valid parameters"
            Example = "Get-Help Get-ChildItem -Parameter Path"
        }
        "Access is denied" = @{
            Description = "Permission error"
            Solution = "Run PowerShell as Administrator, check file/folder permissions"
            Example = "Start PowerShell as Administrator"
        }
        "Cannot index into a null array" = @{
            Description = "Null reference error"
            Solution = "Check if variable is initialized before accessing elements"
            Example = "if (`$array -ne `$null) { `$array[0] }"
        }
        "Missing '.*' in .* statement" = @{
            Description = "Syntax error"
            Solution = "Check for missing braces, parentheses, or quotes"
            Example = "Ensure all { } are properly paired"
        }
        "Unexpected token '.*' in expression or statement" = @{
            Description = "Syntax error"
            Solution = "Check for typos, missing operators, or incorrect syntax"
            Example = "Review the line indicated in the error message"
        }
        "Cannot convert value '.*' to type '.*'" = @{
            Description = "Type conversion error"
            Solution = "Check data types and use appropriate conversion methods"
            Example = "[int]'123' or `$value.ToString()"
        }
        "Object reference not set to an instance of an object" = @{
            Description = "Null reference in .NET"
            Solution = "Check if object is initialized before accessing properties/methods"
            Example = "if (`$object -ne `$null) { `$object.Property }"
        }
        "The pipeline has been stopped" = @{
            Description = "Pipeline stopped unexpectedly"
            Solution = "Check for errors in pipeline commands, use -ErrorAction parameter"
            Example = "Get-ChildItem -ErrorAction SilentlyContinue"
        }
        "Insufficient memory to continue the execution of the program" = @{
            Description = "Memory error"
            Solution = "Close other applications, increase PowerShell memory limit, optimize script"
            Example = "Use streaming with ForEach-Object instead of storing everything in memory"
        }
        "The remote server returned an error: (.*)" = @{
            Description = "Web/remote error"
            Solution = "Check network connection, URL, or remote server status"
            Example = "Test-NetConnection -ComputerName server -Port 80"
        }
        "File '.*' cannot be loaded because running scripts is disabled on this system" = @{
            Description = "Execution policy restriction"
            Solution = "Change execution policy or sign the script"
            Example = "Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser"
        }
        "The process cannot access the file '.*' because it is being used by another process" = @{
            Description = "File locked by another process"
            Solution = "Close the application using the file, or use different file"
            Example = "Handle.exe from Sysinternals to find which process is using the file"
        }
        "Cannot bind argument to parameter '.*' because it is null" = @{
            Description = "Null parameter value"
            Solution = "Provide a value for the parameter or check if source variable is null"
            Example = "Use default values: param(`$Param = 'Default')"
        }
        "The property '.*' cannot be found on this object" = @{
            Description = "Property not found"
            Solution = "Check property name spelling, or use Get-Member to see available properties"
            Example = "Get-Process | Get-Member | Where-Object {$_.MemberType -eq 'Property'}"
        }
        "The RPC server is unavailable" = @{
            Description = "Remote procedure call error"
            Solution = "Check if remote computer is online, firewall settings, and RPC services"
            Example = "Test-WSMan -ComputerName RemoteComputer"
        }
    }
    
    Write-Host "Collected $($errorSolutions.Count) error solutions." -ForegroundColor Green
    return $errorSolutions
}

function Get-SystemContext {
    Write-Host "Collecting system context..." -ForegroundColor Yellow
    
    $context = @{
        Timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
        PowerShellVersion = $PSVersionTable.PSVersion.ToString()
        OS = [System.Environment]::OSVersion.VersionString
        MachineName = [System.Environment]::MachineName
        UserName = [System.Environment]::UserName
        CurrentDirectory = Get-Location
        AvailableModules = @(Get-Module -ListAvailable | Select-Object -First 20 Name, Version)
        ExecutionPolicy = Get-ExecutionPolicy
        Culture = [System.Globalization.CultureInfo]::CurrentCulture.Name
    }
    
    # Try to get more system info (might fail without admin rights)
    try {
        $context.CPUCount = (Get-CimInstance -ClassName Win32_ComputerSystem).NumberOfLogicalProcessors
        $context.TotalMemory = [math]::Round((Get-CimInstance -ClassName Win32_ComputerSystem).TotalPhysicalMemory / 1GB, 2)
    } catch {
        $context.CPUCount = "Unknown"
        $context.TotalMemory = "Unknown"
    }
    
    Write-Host "System context collected." -ForegroundColor Green
    return $context
}

# Main execution
Write-Host "`n" + ("=" * 70) -ForegroundColor Cyan
Write-Host "Building PowerShell AI Knowledge Base" -ForegroundColor Yellow
Write-Host "=" * 70 -ForegroundColor Cyan

# Create output directory if it doesn't exist
$outputDir = Split-Path -Path $OutputPath -Parent
if ($outputDir -and -not (Test-Path -Path $outputDir)) {
    New-Item -ItemType Directory -Path $outputDir -Force | Out-Null
}

# Collect all knowledge
$knowledgeBase = @{
    Metadata = @{
        Generated = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
        Source = "Local PowerShell Environment"
        Version = "1.0"
    }
    SystemContext = Get-SystemContext
    Cmdlets = Get-PowerShellCmdlets
    CommonPatterns = Get-CommonPatterns
    ErrorSolutions = Get-ErrorSolutions
}

# Save to JSON
$knowledgeBase | ConvertTo-Json -Depth 10 | Set-Content -Path $OutputPath -Encoding UTF8

Write-Host "`nKnowledge base saved to: $OutputPath" -ForegroundColor Green
Write-Host "Total cmdlets: $($knowledgeBase.Cmdlets.Count)" -ForegroundColor Cyan
Write-Host "Total patterns: $($knowledgeBase.CommonPatterns.Count)" -ForegroundColor Cyan
Write-Host "Error solutions: $($knowledgeBase.ErrorSolutions.Count)" -ForegroundColor Cyan

# Create a summary file
$summaryPath = [System.IO.Path]::ChangeExtension($OutputPath, ".summary.txt")
@"
PowerShell AI Knowledge Base Summary
====================================
Generated: $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')

Statistics:
- Cmdlets: $($knowledgeBase.Cmdlets.Count)
- Common Patterns: $($knowledgeBase.CommonPatterns.Count)
- Error Solutions: $($knowledgeBase.ErrorSolutions.Count)

System Context:
- PowerShell Version: $($knowledgeBase.SystemContext.PowerShellVersion)
- OS: $($knowledgeBase.SystemContext.OS)
- Machine: $($knowledgeBase.SystemContext.MachineName)
- User: $($knowledgeBase.SystemContext.UserName)
- Execution Policy: $($knowledgeBase.SystemContext.ExecutionPolicy)

Top 10 Cmdlets by Category:
$(
    $categories = $knowledgeBase.Cmdlets | Group-Object Source | Sort-Object Count -Descending | Select-Object -First 10
    foreach ($cat in $categories) {
        "- $($cat.Name): $($cat.Count) cmdlets"
    }
)

Common Pattern Categories:
$(
    $patternCategories = @{
        "File System" = ($knowledgeBase.CommonPatterns.Keys | Where-Object { $_ -match "file|dir|path" }).Count
        "Process/Service" = ($knowledgeBase.CommonPatterns.Keys | Where-Object { $_ -match "process|service" }).Count
        "System Info" = ($knowledgeBase.CommonPatterns.Keys | Where-Object { $_ -match "system|info|cpu|memory|disk" }).Count
        "Control Flow" = ($knowledgeBase.CommonPatterns.Keys | Where-Object { $_ -match "if|for|while|switch|function" }).Count
        "Data Manipulation" = ($knowledgeBase.CommonPatterns.Keys | Where-Object { $_ -match "filter|select|sort|group|export|import" }).Count
    }
    foreach ($cat in $patternCategories.Keys) {
        "- $cat : $($patternCategories[$cat]) patterns"
    }
)

Usage Instructions:
1. This knowledge base powers the offline PowerShell AI
2. All data is collected from your local system
3. The AI uses this to generate accurate PowerShell code
4. No internet connection required

Files:
- $OutputPath : Full knowledge base (JSON)
- $summaryPath : This summary file
"@ | Set-Content -Path $summaryPath -Encoding UTF8

Write-Host "Summary saved to: $summaryPath" -ForegroundColor Green
Write-Host "`nKnowledge base build completed successfully!" -ForegroundColor Green
Write-Host "=" * 70 -ForegroundColor Cyan