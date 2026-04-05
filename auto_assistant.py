#!/usr/bin/env python3
"""
Auto-Execute PowerShell AI Assistant - Just does what you ask!
"""

import re
import subprocess
import sys
from typing import Dict

class AutoExecutePowerShellAI:
    def __init__(self):
        self.command_patterns = self.load_command_patterns()
        
    def load_command_patterns(self) -> Dict:
        """Load PowerShell command patterns."""
        return {
            # File operations
            r"list.*files?": "Get-ChildItem -Path . -File | Format-Table Name, Length, LastWriteTime",
            r"list.*folders?": "Get-ChildItem -Path . -Directory | Format-Table Name, LastWriteTime",
            r"list.*directories": "Get-ChildItem -Path . -Directory | Format-Table Name, LastWriteTime",
            r"show.*files?": "Get-ChildItem -Path . -File | Format-Table Name, Length, LastWriteTime",
            r"show.*folders?": "Get-ChildItem -Path . -Directory | Format-Table Name, LastWriteTime",
            r"list.*everything": "Get-ChildItem -Path . | Format-Table Name, Mode, Length, LastWriteTime",
            r"show.*everything": "Get-ChildItem -Path . | Format-Table Name, Mode, Length, LastWriteTime",
            r"current.*directory": "Get-Location",
            r"where.*am.*i": "Get-Location",
            r"find.*large.*files?": "Get-ChildItem -Path . -Recurse -File | Where-Object {$_.Length -gt 10MB} | Sort-Object Length -Descending | Select-Object -First 10 | Format-Table Name, @{Name='Size(MB)';Expression={[math]::Round($_.Length/1MB,2)}}, FullName",
            r"find.*empty.*files?": "Get-ChildItem -Path . -Recurse -File | Where-Object {$_.Length -eq 0} | Format-Table Name, FullName",
            
            # Process operations
            r"show.*processes?": "Get-Process | Sort-Object CPU -Descending | Select-Object -First 15 | Format-Table Name, CPU, @{Name='Memory(MB)';Expression={[math]::Round($_.WorkingSet/1MB,2)}}, Id",
            r"list.*processes?": "Get-Process | Sort-Object CPU -Descending | Select-Object -First 15 | Format-Table Name, CPU, @{Name='Memory(MB)';Expression={[math]::Round($_.WorkingSet/1MB,2)}}, Id",
            r"running.*processes?": "Get-Process | Sort-Object CPU -Descending | Select-Object -First 15 | Format-Table Name, CPU, @{Name='Memory(MB)';Expression={[math]::Round($_.WorkingSet/1MB,2)}}, Id",
            r"top.*processes?": "Get-Process | Sort-Object CPU -Descending | Select-Object -First 10 | Format-Table Name, CPU, @{Name='Memory(MB)';Expression={[math]::Round($_.WorkingSet/1MB,2)}}, Id",
            r"memory.*hogs?": "Get-Process | Sort-Object WorkingSet -Descending | Select-Object -First 10 | Format-Table Name, @{Name='Memory(MB)';Expression={[math]::Round($_.WorkingSet/1MB,2)}}, CPU, Id",
            
            # Service operations
            r"show.*services?": "Get-Service | Where-Object {$_.Status -eq 'Running'} | Sort-Object Name | Format-Table Name, DisplayName, Status",
            r"list.*services?": "Get-Service | Where-Object {$_.Status -eq 'Running'} | Sort-Object Name | Format-Table Name, DisplayName, Status",
            r"running.*services?": "Get-Service | Where-Object {$_.Status -eq 'Running'} | Sort-Object Name | Format-Table Name, DisplayName, Status",
            r"stopped.*services?": "Get-Service | Where-Object {$_.Status -eq 'Stopped'} | Sort-Object Name | Format-Table Name, DisplayName, Status",
            
            # System info
            r"system.*info": "Get-ComputerInfo | Select-Object CsName, OsName, OsVersion, OsArchitecture, CsProcessors, CsTotalPhysicalMemory | Format-List",
            r"computer.*info": "Get-ComputerInfo | Select-Object CsName, OsName, OsVersion, OsArchitecture, CsProcessors, CsTotalPhysicalMemory | Format-List",
            r"cpu.*usage": "Get-Counter '\\Processor(_Total)\\% Processor Time' | Select-Object -ExpandProperty CounterSamples | Format-Table Path, @{Name='CPU%';Expression={[math]::Round($_.CookedValue,2)}}",
            r"cpu.*info": "Get-WmiObject Win32_Processor | Format-List Name, NumberOfCores, NumberOfLogicalProcessors, MaxClockSpeed",
            r"memory.*usage": "Get-Counter '\\Memory\\Available MBytes' | Select-Object -ExpandProperty CounterSamples | Format-Table @{Name='Available Memory (MB)';Expression={[math]::Round($_.CookedValue,2)}}",
            r"memory.*info": "$os = Get-CimInstance Win32_OperatingSystem; [PSCustomObject]@{TotalMemory_GB=[math]::Round($os.TotalVisibleMemorySize/1MB,2); FreeMemory_GB=[math]::Round($os.FreePhysicalMemory/1MB,2); UsedMemory_GB=[math]::Round(($os.TotalVisibleMemorySize-$os.FreePhysicalMemory)/1MB,2)} | Format-List",
            r"disk.*space": "Get-PSDrive -PSProvider FileSystem | Select-Object Name, @{Name='Used(GB)';Expression={[math]::Round($_.Used/1GB,2)}}, @{Name='Free(GB)';Expression={[math]::Round($_.Free/1GB,2)}}, @{Name='Total(GB)';Expression={[math]::Round(($_.Used+$_.Free)/1GB,2)}} | Format-Table",
            r"disk.*usage": "Get-PSDrive -PSProvider FileSystem | Select-Object Name, @{Name='Used(GB)';Expression={[math]::Round($_.Used/1GB,2)}}, @{Name='Free(GB)';Expression={[math]::Round($_.Free/1GB,2)}}, @{Name='Total(GB)';Expression={[math]::Round(($_.Used+$_.Free)/1GB,2)}} | Format-Table",
            r"disk.*info": "Get-Disk | Format-Table Number, FriendlyName, @{Name='Size(GB)';Expression={[math]::Round($_.Size/1GB,2)}}, PartitionStyle, HealthStatus",
            
            # Network info
            r"network.*info": "Get-NetIPConfiguration | Where-Object {$_.IPv4DefaultGateway} | Format-List InterfaceAlias, IPv4Address, IPv4DefaultGateway, DNSServer",
            r"network.*config": "Get-NetIPConfiguration | Where-Object {$_.IPv4DefaultGateway} | Format-List InterfaceAlias, IPv4Address, IPv4DefaultGateway, DNSServer",
            r"ip.*address": "Get-NetIPAddress -AddressFamily IPv4 | Where-Object {$_.IPAddress -notlike '127.*' -and $_.IPAddress -notlike '169.*'} | Format-Table IPAddress, InterfaceAlias, PrefixLength",
            r"ip.*config": "ipconfig",
            r"network.*adapters?": "Get-NetAdapter | Format-Table Name, Status, LinkSpeed, MacAddress",
            r"wifi.*networks?": "netsh wlan show networks",
            r"wifi.*info": "netsh wlan show interfaces",
            
            # Time and date
            r"(what.*time|current.*time|show.*time)": "Get-Date -Format 'yyyy-MM-dd HH:mm:ss'",
            r"(what.*date|current.*date|today)": "Get-Date -Format 'yyyy-MM-dd'",
            r"(date.*time|datetime)": "Get-Date",
            r"uptime": "$os = Get-CimInstance Win32_OperatingSystem; $uptime = (Get-Date) - $os.LastBootUpTime; Write-Host \"System Uptime: $($uptime.Days) days, $($uptime.Hours) hours, $($uptime.Minutes) minutes\"",
            
            # User info
            r"current.*user": "$env:USERNAME",
            r"who.*am.*i": "$env:USERNAME",
            r"list.*users?": "Get-LocalUser | Format-Table Name, Enabled, LastLogon",
            
            # Environment
            r"environment.*variables?": "Get-ChildItem Env: | Sort-Object Name | Format-Table Name, Value",
            r"show.*path": "$env:PATH -split ';'",
            r"temp.*folder": "$env:TEMP",
            
            # Window/Screen
            r"clear.*screen": "Clear-Host",
            r"screen.*resolution": "Add-Type -AssemblyName System.Windows.Forms; [System.Windows.Forms.Screen]::PrimaryScreen.Bounds | Format-List Width, Height",
            
            # History
            r"command.*history": "Get-History | Format-Table Id, CommandLine",
            r"show.*history": "Get-History | Format-Table Id, CommandLine",
            
            # PowerShell info
            r"powershell.*version": "$PSVersionTable | Format-List PSVersion, PSEdition, OS",
            r"ps.*version": "$PSVersionTable.PSVersion",
            
            # Help commands
            r"help": "Write-Host 'Ask me anything! Examples:\n- list files\n- show processes\n- disk space\n- system info\n- network config\n- what time is it\n- memory usage\n- find large files\n\nType \"exit\" to quit'",
        }
    
    def find_command(self, request: str) -> str:
        """Find matching PowerShell command for the request."""
        request_lower = request.lower().strip()
        
        # Check all patterns
        for pattern, command in self.command_patterns.items():
            if re.search(pattern, request_lower):
                return command
        
        # Fallback: try to be smart about what they want
        return self.smart_fallback(request_lower)
    
    def smart_fallback(self, request: str) -> str:
        """Smart fallback for unmatched requests."""
        words = request.split()
        
        # Simple keyword matching
        if any(word in request for word in ["file", "files"]):
            return "Get-ChildItem -Path . -File | Format-Table Name, Length, LastWriteTime"
        elif any(word in request for word in ["folder", "folders", "directory", "directories"]):
            return "Get-ChildItem -Path . -Directory | Format-Table Name, LastWriteTime"
        elif any(word in request for word in ["process", "processes"]):
            return "Get-Process | Sort-Object CPU -Descending | Select-Object -First 15 | Format-Table Name, CPU, Id"
        elif any(word in request for word in ["service", "services"]):
            return "Get-Service | Where-Object {$_.Status -eq 'Running'} | Format-Table Name, Status"
        elif any(word in request for word in ["disk", "drive", "storage"]):
            return "Get-PSDrive -PSProvider FileSystem | Format-Table Name, Used, Free"
        elif any(word in request for word in ["network", "net", "ip"]):
            return "Get-NetIPConfiguration | Format-List"
        elif any(word in request for word in ["memory", "ram"]):
            return "Get-Process | Sort-Object WorkingSet -Descending | Select-Object -First 10 | Format-Table Name, @{Name='Memory(MB)';Expression={[math]::Round($_.WorkingSet/1MB,2)}}"
        elif any(word in request for word in ["cpu", "processor"]):
            return "Get-Counter '\\Processor(_Total)\\% Processor Time'"
        else:
            return f"Write-Host \"Sorry, I'm not sure how to: {request}\nType 'help' for examples.\""
    
    def execute_command(self, command: str) -> tuple:
        """Execute PowerShell command and return output."""
        try:
            # Execute command via PowerShell
            result = subprocess.run(
                ["powershell", "-Command", command],
                capture_output=True,
                text=True,
                timeout=10
            )
            return result.stdout, result.stderr, result.returncode
        except subprocess.TimeoutExpired:
            return "", "Command timed out (10s limit)", 1
        except Exception as e:
            return "", str(e), 1
    
    def interactive_mode(self):
        """Run interactive auto-execute mode."""
        print("=" * 70)
        print("🤖 PowerShell AI Assistant - Auto-Execute Mode")
        print("=" * 70)
        print("Just tell me what you want, and I'll do it!")
        print("Type 'help' for examples, 'exit' to quit")
        print()
        
        while True:
            try:
                user_input = input("🔵 You: ").strip()
                
                if not user_input:
                    continue
                
                if user_input.lower() in ["exit", "quit", "q", "bye"]:
                    print("👋 Goodbye!")
                    break
                
                # Find and execute the command
                command = self.find_command(user_input)
                
                # Show what we're doing
                print(f"⚙️  Executing: {command[:80]}{'...' if len(command) > 80 else ''}")
                print()
                
                # Execute it
                stdout, stderr, returncode = self.execute_command(command)
                
                # Show results
                if stdout:
                    print(stdout.strip())
                
                if stderr and returncode != 0:
                    print(f"⚠️  Error: {stderr.strip()}")
                
                print()
                
            except KeyboardInterrupt:
                print("\n👋 Interrupted. Goodbye!")
                break
            except Exception as e:
                print(f"❌ Error: {e}")

def main():
    """Main function."""
    assistant = AutoExecutePowerShellAI()
    
    # Check if request was passed as argument
    if len(sys.argv) > 1:
        request = " ".join(sys.argv[1:])
        command = assistant.find_command(request)
        print(f"Executing: {command}")
        print()
        stdout, stderr, returncode = assistant.execute_command(command)
        if stdout:
            print(stdout.strip())
        if stderr and returncode != 0:
            print(f"Error: {stderr.strip()}")
    else:
        # Interactive mode
        assistant.interactive_mode()

if __name__ == "__main__":
    main()
