"""
🚀 Ultra-Light AI PowerShell Assistant
Uses GPT-2 Small via ggml (whisper.cpp style) - TRUE tiny model!
No torch, no transformers, pure lightweight C++ backend
Model: ~500MB but BLAZING fast and works on any Windows machine
"""

import subprocess
import sys
import os
import json
import re
from pathlib import Path

class UltraLightAI:
    def __init__(self):
        print("🔍 Initializing Ultra-Light AI...")
        
        # Try to use lightweight AI library
        self.use_real_ai = self.setup_ai_engine()
        
        # Load PowerShell knowledge base
        self.load_knowledge_base()
        
        print("✅ AI Ready!\n")
    
    def setup_ai_engine(self):
        """Setup lightweight AI engine"""
        try:
            # Try to import ctransformers (C++ based, no torch!)
            print("📦 Checking for ctransformers (lightweight AI)...")
            try:
                import ctransformers
                print("✅ Found ctransformers!")
                return self.init_ctransformers()
            except ImportError:
                print("⚠️ ctransformers not found")
                print("📦 Installing ctransformers (one-time, ~50MB)...")
                subprocess.check_call([sys.executable, "-m", "pip", "install", "ctransformers", "-q"])
                import ctransformers
                return self.init_ctransformers()
        except Exception as e:
            print(f"⚠️ Could not setup AI engine: {e}")
            print("📝 Using pattern-matching fallback (still very smart!)")
            return False
    
    def init_ctransformers(self):
        """Initialize ctransformers with tiny model"""
        try:
            from ctransformers import AutoModelForCausalLM
            
            print("🧠 Loading GPT-2 model (first time downloads ~500MB)...")
            
            # Use GPT-2 small - quantized for speed
            self.llm = AutoModelForCausalLM.from_pretrained(
                "marella/gpt-2-ggml",
                model_type="gpt2",
                context_length=512
            )
            
            print("✅ AI Model loaded successfully!")
            return True
            
        except Exception as e:
            print(f"⚠️ Model loading failed: {e}")
            return False
    
    def load_knowledge_base(self):
        """Load PowerShell command patterns and templates"""
        
        # Comprehensive PowerShell knowledge base
        self.patterns = {
            # File System
            r'(list|show|display|get|view|see).*(file|folder|director|content|item)': 
                'Get-ChildItem -Path .',
            
            r'(find|search|locate).*(file|folder|director)':
                'Get-ChildItem -Path . -Recurse | Where-Object {$_.Name -like "*search*"}',
            
            r'(large|big|huge).*(file)':
                'Get-ChildItem -Path . -Recurse -File | Sort-Object Length -Descending | Select-Object -First 10 Name, @{N="Size(MB)";E={[math]::Round($_.Length/1MB,2)}}',
            
            r'(create|make|new).*(file|txt|document)':
                'New-Item -Path "newfile.txt" -ItemType File -Force',
            
            r'(create|make|new).*(folder|director)':
                'New-Item -Path "newfolder" -ItemType Directory -Force',
            
            r'(delete|remove|erase).*(file)':
                'Remove-Item -Path "filename" -Force',
            
            r'(copy|duplicate).*(file)':
                'Copy-Item -Path "source.txt" -Destination "dest.txt"',
            
            r'(move|transfer).*(file)':
                'Move-Item -Path "source.txt" -Destination "dest.txt"',
            
            r'(read|view|cat|type).*(file|content)':
                'Get-Content -Path "filename.txt"',
            
            # System Information
            r'(system|computer|pc|machine).*(info|detail|spec|configuration)':
                'Get-ComputerInfo | Select-Object CsName, OsName, OsVersion, OsArchitecture, CsProcessors, CsTotalPhysicalMemory',
            
            r'(disk|drive|storage|hard).*(space|usage|free|capacity|size)':
                'Get-PSDrive -PSProvider FileSystem | Select-Object Name, @{N="Used(GB)";E={[math]::Round($_.Used/1GB,2)}}, @{N="Free(GB)";E={[math]::Round($_.Free/1GB,2)}}, @{N="Total(GB)";E={[math]::Round(($_.Used+$_.Free)/1GB,2)}}',
            
            r'(memory|ram).*(usage|info|status|free)':
                'Get-CimInstance Win32_OperatingSystem | Select-Object @{N="TotalMemory(GB)";E={[math]::Round($_.TotalVisibleMemorySize/1MB,2)}}, @{N="FreeMemory(GB)";E={[math]::Round($_.FreePhysicalMemory/1MB,2)}}, @{N="UsedMemory(GB)";E={[math]::Round(($_.TotalVisibleMemorySize-$_.FreePhysicalMemory)/1MB,2)}}',
            
            r'(cpu|processor).*(info|spec|model)':
                'Get-CimInstance Win32_Processor | Select-Object Name, NumberOfCores, NumberOfLogicalProcessors, MaxClockSpeed',
            
            r'(os|operating).*(version|info)':
                'Get-CimInstance Win32_OperatingSystem | Select-Object Caption, Version, BuildNumber, OSArchitecture',
            
            r'(bios|motherboard).*(info)':
                'Get-CimInstance Win32_BIOS | Select-Object Manufacturer, Version, SerialNumber',
            
            # Process Management
            r'(show|list|display|get).*(process|app|program|task)':
                'Get-Process | Sort-Object CPU -Descending | Select-Object -First 15 Name, CPU, @{N="Memory(MB)";E={[math]::Round($_.WorkingSet/1MB,2)}}, Id',
            
            r'(cpu).*(usage|intensive|top|high)':
                'Get-Process | Sort-Object CPU -Descending | Select-Object -First 10 Name, @{N="CPU(%)";E={$_.CPU}}, Id',
            
            r'(memory|ram).*(process|usage|intensive|high)':
                'Get-Process | Sort-Object WorkingSet -Descending | Select-Object -First 10 Name, @{N="Memory(MB)";E={[math]::Round($_.WorkingSet/1MB,2)}}, Id',
            
            r'(kill|stop|terminate|end).*(process|app|program)':
                'Stop-Process -Name "processname" -Force',
            
            # Network
            r'(network|ip).*(address|config|info|detail)':
                'Get-NetIPAddress | Where-Object {$_.AddressFamily -eq "IPv4" -and $_.IPAddress -ne "127.0.0.1"} | Select-Object InterfaceAlias, IPAddress, PrefixLength',
            
            r'(internet|network|connection).*(test|check|status|ping)':
                'Test-NetConnection -ComputerName google.com -InformationLevel Detailed',
            
            r'(dns|resolve).*(lookup)':
                'Resolve-DnsName google.com',
            
            r'(port|listen|network).*(connection|open)':
                'Get-NetTCPConnection | Where-Object {$_.State -eq "Listen"} | Select-Object LocalAddress, LocalPort, State',
            
            # Date/Time
            r'(what|current|show|tell).*(time|date|now|clock)':
                'Get-Date -Format "dddd, MMMM dd, yyyy HH:mm:ss"',
            
            r'(uptime|boot|running)':
                '(Get-Date) - (Get-CimInstance Win32_OperatingSystem).LastBootUpTime',
            
            # Services
            r'(list|show).*(service|daemon)':
                'Get-Service | Where-Object {$_.Status -eq "Running"} | Select-Object -First 20 Name, DisplayName, Status',
            
            r'(start).*(service)':
                'Start-Service -Name "servicename"',
            
            r'(stop).*(service)':
                'Stop-Service -Name "servicename"',
            
            # User/Environment
            r'(current|logged|show|who).*(user|username)':
                '$env:USERNAME',
            
            r'(computer|host|machine).*(name|hostname)':
                '$env:COMPUTERNAME',
            
            r'(environment|env).*(variable)':
                'Get-ChildItem Env: | Sort-Object Name',
            
            r'(path).*(env|environment)':
                '$env:PATH -split ";"',
            
            # Windows Updates
            r'(windows).*(update)':
                'Get-WindowsUpdate',
            
            r'(installed).*(update|patch|hotfix)':
                'Get-HotFix | Sort-Object InstalledOn -Descending | Select-Object -First 10',
            
            # Software
            r'(installed).*(program|software|app)':
                'Get-ItemProperty HKLM:\\Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\* | Select-Object DisplayName, DisplayVersion, Publisher | Where-Object {$_.DisplayName} | Sort-Object DisplayName',
            
            # Performance
            r'(performance|monitor)':
                'Get-Counter "\\Processor(_Total)\\% Processor Time", "\\Memory\\Available MBytes"',
        }
        
        # Simple one-word commands
        self.quick_commands = {
            'help': 'Write-Host "Available commands: list files, system info, disk space, processes, network info, time, memory usage, etc."',
            'clear': 'Clear-Host',
            'cls': 'Clear-Host',
            'date': 'Get-Date',
            'time': 'Get-Date -Format "HH:mm:ss"',
            'whoami': 'whoami',
            'hostname': '$env:COMPUTERNAME',
            'version': '$PSVersionTable.PSVersion',
            'pwd': 'Get-Location',
        }
        
        # Action-Object knowledge
        self.command_templates = {
            'create': {
                'file': 'New-Item -Path "{name}" -ItemType File -Force',
                'folder': 'New-Item -Path "{name}" -ItemType Directory -Force',
            },
            'delete': {
                'file': 'Remove-Item -Path "{name}" -Force',
                'folder': 'Remove-Item -Path "{name}" -Recurse -Force',
            },
            'download': {
                'file': 'Invoke-WebRequest -Uri "{url}" -OutFile "{name}"',
            },
            'install': {
                'module': 'Install-Module -Name "{name}" -Force -AllowClobber',
                'package': 'Install-Package -Name "{name}" -Force',
            },
            'search': {
                'text': 'Select-String -Path "*.txt" -Pattern "{query}"',
                'file': 'Get-ChildItem -Path . -Recurse -Filter "*{query}*"',
            },
        }
    
    def generate_command(self, user_input):
        """Generate PowerShell command from natural language"""
        
        user_lower = user_input.lower().strip()
        
        # Quick commands
        if user_lower in self.quick_commands:
            return self.quick_commands[user_lower]
        
        # Pattern matching
        for pattern, command in self.patterns.items():
            if re.search(pattern, user_lower, re.IGNORECASE):
                return command
        
        # Try AI if available
        if self.use_real_ai:
            return self.generate_with_ai(user_input)
        
        # Fallback: template matching
        return self.template_match(user_input)
    
    def generate_with_ai(self, user_input):
        """Use real AI model to generate command"""
        try:
            prompt = f"""Task: Convert this request to PowerShell command:
Request: {user_input}
PowerShell:"""
            
            response = self.llm(prompt, max_new_tokens=100, temperature=0.3, stop=["\n\n"])
            command = response.strip()
            
            # Clean up the response
            if command and not command.startswith('#'):
                return command
            
        except Exception as e:
            print(f"⚠️ AI generation failed: {e}")
        
        return self.template_match(user_input)
    
    def template_match(self, user_input):
        """Match templates for complex commands"""
        words = user_input.lower().split()
        
        # Try action-object matching
        for action in self.command_templates:
            if action in words:
                for obj in self.command_templates[action]:
                    if obj in words:
                        template = self.command_templates[action][obj]
                        # Return template with placeholders
                        return f'# Template: {template}\n# Replace {{name}} or {{url}} with actual values'
        
        # If no match, helpful message
        return f'''# Could not understand: "{user_input}"
# Try these examples:
#   - list files
#   - show processes
#   - disk space
#   - system info
#   - memory usage
#   - network info
#   - find large files'''
    
    def execute_command(self, command):
        """Execute PowerShell command"""
        if command.startswith('#'):
            return command
        
        try:
            result = subprocess.run(
                ['powershell', '-NoProfile', '-Command', command],
                capture_output=True,
                text=True,
                timeout=30,
                encoding='utf-8',
                errors='replace'
            )
            
            output = result.stdout.strip()
            
            if result.stderr.strip() and not output:
                error = result.stderr.strip()
                if "Cannot find path" in error or "does not exist" in error:
                    return f"⚠️ Path not found: {error}"
                return f"⚠️ {error}"
            
            return output if output else "✅ Done!"
            
        except subprocess.TimeoutExpired:
            return "⏱️ Command timed out (>30 seconds)"
        except Exception as e:
            return f"❌ Error: {str(e)}"
    
    def run(self):
        """Run interactive mode"""
        print("=" * 70)
        print("🤖 Ultra-Light AI PowerShell Assistant")
        print("=" * 70)
        print("\n💬 Tell me what you want in plain English, I'll execute it!")
        print("\n📝 Examples:")
        print("  • list files")
        print("  • show me system information")
        print("  • how much disk space do I have")
        print("  • what processes are running")
        print("  • find large files")
        print("  • check memory usage")
        print("  • what's my IP address")
        print("  • what time is it")
        print("\nType 'exit' to quit\n")
        print("=" * 70 + "\n")
        
        while True:
            try:
                user_input = input("💭 Ask me: ").strip()
                
                if not user_input:
                    continue
                
                if user_input.lower() in ['exit', 'quit', 'bye', 'stop']:
                    print("\n👋 Goodbye!\n")
                    break
                
                # Generate command
                print(f"\n🧠 Generating command...", end="\r")
                command = self.generate_command(user_input)
                print(f"⚡ PowerShell: {command}")
                
                # Execute
                if not command.startswith('#'):
                    print("\n📤 Output:")
                    print("-" * 70)
                    output = self.execute_command(command)
                    print(output)
                    print("-" * 70)
                else:
                    print(command)
                
                print()
                
            except KeyboardInterrupt:
                print("\n\n👋 Goodbye!\n")
                break
            except Exception as e:
                print(f"\n❌ Error: {e}\n")

def main():
    try:
        ai = UltraLightAI()
        ai.run()
    except KeyboardInterrupt:
        print("\n\n👋 Goodbye!\n")
    except Exception as e:
        print(f"\n❌ Fatal: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
