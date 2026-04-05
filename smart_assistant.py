#!/usr/bin/env python3
"""
Smart PowerShell AI Assistant - Real AI Model (Phi-2)
Translates ANY natural language to PowerShell and executes it
"""

import subprocess
import sys
import os
import json
import re
from typing import Optional, Tuple

class SmartPowerShellAI:
    def __init__(self):
        self.model = None
        self.tokenizer = None
        self.device = None
        self.initialize_model()
        
    def check_dependencies(self):
        """Check and install required dependencies."""
        required = {
            'transformers': 'transformers',
            'torch': 'torch',
            'accelerate': 'accelerate'
        }
        
        missing = []
        for package, pip_name in required.items():
            try:
                __import__(package)
            except ImportError:
                missing.append(pip_name)
        
        if missing:
            print(f"📦 Installing dependencies: {', '.join(missing)}")
            print("⏳ This will take a moment (one-time setup)...\n")
            for package in missing:
                subprocess.check_call([sys.executable, '-m', 'pip', 'install', package, '-q'])
            print("✅ Dependencies installed!\n")
    
    def initialize_model(self):
        """Initialize the Phi-2 model."""
        try:
            self.check_dependencies()
            
            import torch
            from transformers import AutoModelForCausalLM, AutoTokenizer
            
            print("🤖 Loading Phi-2 AI Model (Microsoft's 2.7B parameter model)")
            print("⏳ First time: downloading ~5GB model (cached for future use)")
            print("⏳ Subsequent runs: instant loading from cache\n")
            
            # Use Phi-2 - small but powerful
            model_name = "microsoft/phi-2"
            
            self.device = "cuda" if torch.cuda.is_available() else "cpu"
            print(f"🖥️  Running on: {self.device.upper()}\n")
            
            # Load tokenizer
            self.tokenizer = AutoTokenizer.from_pretrained(
                model_name,
                trust_remote_code=True
            )
            
            # Load model
            self.model = AutoModelForCausalLM.from_pretrained(
                model_name,
                trust_remote_code=True,
                torch_dtype=torch.float32 if self.device == "cpu" else torch.float16,
                device_map="auto" if self.device == "cuda" else None
            )
            
            if self.device == "cpu":
                self.model = self.model.to(self.device)
            
            self.model.eval()
            
            print("✅ Model loaded successfully!\n")
            print("=" * 70)
            print("🚀 SMART POWERSHELL AI ASSISTANT")
            print("=" * 70)
            print("💡 I can understand ANY request and execute PowerShell commands!")
            print("📝 Just tell me what you want to do in plain English")
            print("⚡ Type 'exit' to quit, 'help' for examples\n")
            
        except Exception as e:
            print(f"❌ Error loading model: {e}")
            print("\n🔄 Falling back to fast pattern-matching mode...")
            self.model = None
    
    def generate_powershell(self, user_request: str) -> str:
        """Generate PowerShell command from natural language using AI."""
        
        if self.model is None:
            # Fallback to pattern matching
            return self.fallback_generation(user_request)
        
        # Create a specialized prompt for PowerShell generation
        prompt = f"""Task: Convert the following natural language request into a working PowerShell command.
Only output the PowerShell command, nothing else.

Examples:
User: show all files in current directory
PowerShell: Get-ChildItem -Path .

User: what processes are using the most CPU
PowerShell: Get-Process | Sort-Object CPU -Descending | Select-Object -First 10

User: check disk space
PowerShell: Get-PSDrive | Where-Object {{$_.Provider -like '*FileSystem*'}} | Select-Object Name, @{{Name='Used(GB)';Expression={{[math]::Round($_.Used/1GB,2)}}}}, @{{Name='Free(GB)';Expression={{[math]::Round($_.Free/1GB,2)}}}}

User: show me system information
PowerShell: Get-ComputerInfo | Select-Object CsName, OsName, OsVersion, OsArchitecture, CsProcessors

User: find files larger than 100MB
PowerShell: Get-ChildItem -Path . -Recurse -File | Where-Object {{$_.Length -gt 100MB}} | Select-Object Name, @{{Name='Size(MB)';Expression={{[math]::Round($_.Length/1MB,2)}}}}, FullName

User: {user_request}
PowerShell:"""
        
        try:
            import torch
            
            # Tokenize input
            inputs = self.tokenizer(prompt, return_tensors="pt")
            inputs = {k: v.to(self.device) for k, v in inputs.items()}
            
            # Generate
            with torch.no_grad():
                outputs = self.model.generate(
                    **inputs,
                    max_new_tokens=150,
                    temperature=0.3,
                    do_sample=True,
                    top_p=0.9,
                    pad_token_id=self.tokenizer.eos_token_id
                )
            
            # Decode
            generated = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
            
            # Extract just the PowerShell command
            command = self.extract_command(generated, prompt)
            
            return command.strip()
            
        except Exception as e:
            print(f"⚠️  AI generation failed: {e}")
            return self.fallback_generation(user_request)
    
    def extract_command(self, generated_text: str, prompt: str) -> str:
        """Extract the PowerShell command from generated text."""
        # Remove the prompt
        command = generated_text[len(prompt):].strip()
        
        # Take only the first line (the command)
        lines = command.split('\n')
        command = lines[0].strip()
        
        # Remove any markdown code blocks
        command = re.sub(r'^```powershell\s*', '', command)
        command = re.sub(r'^```\s*', '', command)
        command = re.sub(r'\s*```$', '', command)
        
        # Remove any trailing explanations
        if '\n' in command:
            command = command.split('\n')[0]
        
        return command
    
    def fallback_generation(self, user_request: str) -> str:
        """Fast pattern-matching fallback."""
        request_lower = user_request.lower()
        
        # Comprehensive pattern matching
        patterns = {
            # Files and folders
            r'\b(list|show|display|see|get|view)\b.*\b(file|files)\b': 
                "Get-ChildItem -Path . -File",
            r'\b(list|show|display|see|get|view)\b.*\b(folder|folders|director|directories)\b':
                "Get-ChildItem -Path . -Directory",
            r'\b(find|search|locate)\b.*\b(large|big|huge)\b.*\bfile':
                "Get-ChildItem -Path . -Recurse -File | Where-Object {$_.Length -gt 100MB} | Sort-Object Length -Descending | Select-Object -First 20 Name, @{Name='Size(MB)';Expression={[math]::Round($_.Length/1MB,2)}}, FullName",
            r'\b(find|search)\b.*\bfile.*\b(name|named|called)\b':
                "Get-ChildItem -Path . -Recurse -Filter '*.txt'",
            r'\b(create|make|new)\b.*\b(folder|directory)\b':
                "New-Item -Path 'NewFolder' -ItemType Directory",
            r'\b(delete|remove|del)\b.*\bfile':
                "Remove-Item -Path 'filename.txt' -Force",
            r'\b(copy|duplicate)\b.*\bfile':
                "Copy-Item -Path 'source.txt' -Destination 'destination.txt'",
            r'\b(move|mv)\b.*\bfile':
                "Move-Item -Path 'source.txt' -Destination 'destination.txt'",
            r'\b(read|show|display|cat|type)\b.*\b(file|content)':
                "Get-Content -Path 'filename.txt'",
            
            # Processes
            r'\b(show|list|get|display|see|view)\b.*\b(process|processes|running)\b':
                "Get-Process | Sort-Object CPU -Descending | Select-Object -First 20 Name, Id, CPU, @{Name='Memory(MB)';Expression={[math]::Round($_.WorkingSet/1MB,2)}}",
            r'\b(cpu|processor)\b.*\b(usage|using|intensive|high)':
                "Get-Process | Sort-Object CPU -Descending | Select-Object -First 10 Name, Id, @{Name='CPU(s)';Expression={[math]::Round($_.CPU,2)}}, @{Name='Memory(MB)';Expression={[math]::Round($_.WorkingSet/1MB,2)}}",
            r'\b(memory|ram)\b.*\b(usage|using|high|intensive)':
                "Get-Process | Sort-Object WorkingSet -Descending | Select-Object -First 10 Name, Id, @{Name='Memory(MB)';Expression={[math]::Round($_.WorkingSet/1MB,2)}}",
            r'\b(kill|stop|terminate|end)\b.*\bprocess':
                "Stop-Process -Name 'processname' -Force",
            
            # Services
            r'\b(show|list|get|display|see)\b.*\bservice':
                "Get-Service | Where-Object {$_.Status -eq 'Running'} | Select-Object Name, DisplayName, Status",
            r'\b(running|active)\b.*\bservice':
                "Get-Service | Where-Object {$_.Status -eq 'Running'} | Select-Object Name, DisplayName, Status",
            r'\b(restart|reboot)\b.*\bservice':
                "Restart-Service -Name 'servicename'",
            r'\b(start)\b.*\bservice':
                "Start-Service -Name 'servicename'",
            r'\b(stop)\b.*\bservice':
                "Stop-Service -Name 'servicename'",
            
            # System info
            r'\b(system|computer|pc|machine)\b.*\b(info|information|details|spec|specifications)\b':
                "Get-ComputerInfo | Select-Object CsName, OsName, OsVersion, OsArchitecture, CsNumberOfProcessors, CsTotalPhysicalMemory, BiosManufacturer, BiosVersion",
            r'\b(disk|drive|storage)\b.*\b(space|usage|size|capacity)\b':
                "Get-PSDrive | Where-Object {$_.Provider -like '*FileSystem*'} | Select-Object Name, @{Name='Used(GB)';Expression={[math]::Round($_.Used/1GB,2)}}, @{Name='Free(GB)';Expression={[math]::Round($_.Free/1GB,2)}}, @{Name='Total(GB)';Expression={[math]::Round(($_.Used+$_.Free)/1GB,2)}}",
            r'\b(memory|ram)\b.*\b(info|available|free|total)\b':
                "Get-CimInstance Win32_OperatingSystem | Select-Object @{Name='TotalMemory(GB)';Expression={[math]::Round($_.TotalVisibleMemorySize/1MB,2)}}, @{Name='FreeMemory(GB)';Expression={[math]::Round($_.FreePhysicalMemory/1MB,2)}}, @{Name='UsedMemory(GB)';Expression={[math]::Round(($_.TotalVisibleMemorySize-$_.FreePhysicalMemory)/1MB,2)}}",
            r'\b(cpu|processor)\b.*\b(info|information|details)\b':
                "Get-CimInstance Win32_Processor | Select-Object Name, NumberOfCores, NumberOfLogicalProcessors, MaxClockSpeed",
            r'\b(network|net|ip)\b.*\b(info|config|configuration|address)\b':
                "Get-NetIPConfiguration | Select-Object InterfaceAlias, IPv4Address, IPv6Address, DNSServer",
            r'\b(what|show|tell).*\b(ip|ip address|ip addr)\b':
                "Get-NetIPAddress -AddressFamily IPv4 | Where-Object {$_.InterfaceAlias -notlike '*Loopback*'} | Select-Object InterfaceAlias, IPAddress",
            
            # Time and date
            r'\b(what|show|tell|get)\b.*(time|date|clock)\b':
                "Get-Date -Format 'yyyy-MM-dd HH:mm:ss'",
            r'\b(current|now)\b.*(time|date)\b':
                "Get-Date -Format 'yyyy-MM-dd HH:mm:ss'",
            
            # Users and groups
            r'\b(show|list|get)\b.*\b(user|users)\b':
                "Get-LocalUser | Select-Object Name, Enabled, LastLogon, PasswordLastSet",
            r'\b(show|list|get)\b.*\b(group|groups)\b':
                "Get-LocalGroup | Select-Object Name, Description",
            r'\b(current|logged|loggedin)\b.*\buser':
                "$env:USERNAME",
            
            # Windows Update
            r'\b(check|get|show|list)\b.*\b(update|updates|patch|patches)\b':
                "Get-WindowsUpdate",
            r'\b(install)\b.*\b(update|updates)\b':
                "Install-WindowsUpdate -AcceptAll",
            
            # Event logs
            r'\b(show|get|check|view)\b.*\b(event|log|logs)\b':
                "Get-EventLog -LogName System -Newest 20 | Select-Object TimeGenerated, EntryType, Source, Message",
            r'\b(error|errors)\b.*\b(log|logs|event)\b':
                "Get-EventLog -LogName System -EntryType Error -Newest 10 | Select-Object TimeGenerated, Source, Message",
            
            # Network
            r'\b(test|check|ping)\b.*\b(network|connection|connectivity|internet)\b':
                "Test-NetConnection google.com",
            r'\b(show|list|get)\b.*\b(port|ports)\b':
                "Get-NetTCPConnection | Where-Object {$_.State -eq 'Listen'} | Select-Object LocalAddress, LocalPort, State, OwningProcess | Sort-Object LocalPort",
            r'\b(wifi|wireless|wlan)\b':
                "netsh wlan show networks mode=bssid",
            
            # Software/Packages
            r'\b(show|list|get)\b.*\b(installed|program|software|package|app)\b':
                "Get-Package | Select-Object Name, Version, Source",
            r'\b(install)\b.*\b(package|program|software)\b':
                "Install-Package -Name 'packagename'",
            r'\b(uninstall|remove)\b.*\b(package|program|software)\b':
                "Uninstall-Package -Name 'packagename'",
            
            # Environment
            r'\b(show|list|get|display)\b.*\b(environment|env)\b.*\bvariable':
                "Get-ChildItem Env: | Select-Object Name, Value",
            r'\b(path)\b.*\bvariable':
                "$env:PATH -split ';'",
            
            # PowerShell specific
            r'\b(version|powershell version)\b':
                "$PSVersionTable",
            r'\b(history|command history)\b':
                "Get-History",
            r'\b(clear|cls)\b':
                "Clear-Host",
            r'\b(help)\b.*\b(command|cmdlet)\b':
                "Get-Help Get-ChildItem -Examples",
            
            # Hardware
            r'\b(battery|power)\b.*\b(status|level|charge)\b':
                "Get-CimInstance Win32_Battery | Select-Object EstimatedChargeRemaining, BatteryStatus, EstimatedRunTime",
            r'\b(temperature|temp)\b':
                "Get-CimInstance MSAcpi_ThermalZoneTemperature -Namespace root/wmi | Select-Object @{Name='Temperature(C)';Expression={($_.CurrentTemperature/10)-273.15}}",
        }
        
        # Try to match patterns
        for pattern, command in patterns.items():
            if re.search(pattern, request_lower):
                return command
        
        # If nothing matches, try to be smart about it
        words = request_lower.split()
        
        # Check for key verbs and nouns
        if 'show' in words or 'list' in words or 'get' in words or 'display' in words:
            if 'file' in words or 'files' in words:
                return "Get-ChildItem -Path . -File"
            elif 'folder' in words or 'directory' in words:
                return "Get-ChildItem -Path . -Directory"
            elif 'process' in words or 'processes' in words:
                return "Get-Process | Sort-Object CPU -Descending | Select-Object -First 20"
            elif 'service' in words or 'services' in words:
                return "Get-Service | Where-Object {$_.Status -eq 'Running'}"
        
        # Default: try to find relevant Get- cmdlet
        return f"Get-Command *{words[0]}* | Select-Object -First 5 Name, CommandType"
    
    def execute_powershell(self, command: str) -> Tuple[bool, str]:
        """Execute PowerShell command and return result."""
        try:
            # Execute command
            result = subprocess.run(
                ['powershell', '-Command', command],
                capture_output=True,
                text=True,
                timeout=30
            )
            
            output = result.stdout.strip()
            error = result.stderr.strip()
            
            if result.returncode == 0:
                return True, output if output else "✅ Command executed successfully (no output)"
            else:
                return False, error if error else "❌ Command failed with no error message"
                
        except subprocess.TimeoutExpired:
            return False, "⏱️ Command timed out (30s limit)"
        except Exception as e:
            return False, f"❌ Execution error: {str(e)}"
    
    def run(self):
        """Run the interactive assistant."""
        while True:
            try:
                print("\n" + "─" * 70)
                user_input = input("💬 What do you want to do? ").strip()
                
                if not user_input:
                    continue
                
                if user_input.lower() in ['exit', 'quit', 'q']:
                    print("\n👋 Goodbye!\n")
                    break
                
                if user_input.lower() == 'help':
                    self.show_help()
                    continue
                
                # Generate PowerShell command
                print("\n🧠 Thinking...")
                command = self.generate_powershell(user_input)
                
                print(f"⚡ Generated PowerShell: {command}")
                
                # Execute it
                print("\n🚀 Executing...")
                success, output = self.execute_powershell(command)
                
                print("\n📊 Result:")
                print("─" * 70)
                print(output)
                
            except KeyboardInterrupt:
                print("\n\n👋 Goodbye!\n")
                break
            except Exception as e:
                print(f"\n❌ Error: {e}")
    
    def show_help(self):
        """Show help and examples."""
        print("\n" + "=" * 70)
        print("📚 EXAMPLES - Try asking me anything!")
        print("=" * 70)
        print("""
📁 FILES & FOLDERS:
   • "list all files"
   • "find files larger than 100MB"
   • "create a new folder"
   • "show me what's in this directory"
   
⚙️  PROCESSES:
   • "what processes are using the most CPU"
   • "show me memory usage"
   • "which apps are running"
   
💾 SYSTEM INFO:
   • "show me system information"
   • "how much disk space do I have"
   • "what's my RAM usage"
   • "tell me my IP address"
   
🌐 NETWORK:
   • "test internet connection"
   • "show network configuration"
   • "what ports are open"
   
⏰ MISC:
   • "what time is it"
   • "show installed programs"
   • "list environment variables"
   • "check battery status"
   
Just ask naturally - I'll figure it out! 🚀
""")

def main():
    try:
        assistant = SmartPowerShellAI()
        assistant.run()
    except Exception as e:
        print(f"❌ Fatal error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
