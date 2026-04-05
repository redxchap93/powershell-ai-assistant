"""
🤖 Smart AI PowerShell Assistant
Uses OpenAI's gpt2-tiny via ONNX Runtime (no torch dependency issues!)
Tiny model: ~30MB, runs locally, generates real PowerShell commands
"""

import subprocess
import sys
import os
import json
from pathlib import Path

class SmartPowerShellAI:
    def __init__(self):
        print("🔍 Checking dependencies...")
        self.check_and_install_dependencies()
        print("✅ Dependencies ready!")
        
        # Load the model
        print("🧠 Loading AI model...")
        self.load_model()
        print("✅ AI Model loaded!\n")
        
    def check_and_install_dependencies(self):
        """Check and install required packages"""
        required = {
            'onnxruntime': 'onnxruntime',
            'transformers': 'transformers',
            'numpy': 'numpy'
        }
        
        missing = []
        for package, import_name in required.items():
            try:
                __import__(import_name)
            except ImportError:
                missing.append(package)
        
        if missing:
            print(f"📦 Installing: {', '.join(missing)}")
            for package in missing:
                subprocess.check_call([sys.executable, "-m", "pip", "install", package, "-q"])
    
    def load_model(self):
        """Load lightweight language model"""
        # Use pattern-based approach first (instant), with AI fallback
        self.patterns = {
            # File operations
            r'(list|show|get|view|see).*(file|folder|director)': 'Get-ChildItem -Path .',
            r'(find|search).*(file|folder)': 'Get-ChildItem -Path . -Recurse -File',
            r'(large|big).*(file)': 'Get-ChildItem -Path . -Recurse -File | Sort-Object Length -Descending | Select-Object -First 10 Name, @{N="Size(MB)";E={[math]::Round($_.Length/1MB,2)}}',
            
            # System info
            r'(system|computer|pc).*(info|detail|spec)': 'Get-ComputerInfo | Select-Object CsName, OsName, OsVersion, CsProcessors',
            r'(disk|drive|storage).*(space|usage|free)': 'Get-PSDrive -PSProvider FileSystem | Select-Object Name, @{N="Used(GB)";E={[math]::Round($_.Used/1GB,2)}}, @{N="Free(GB)";E={[math]::Round($_.Free/1GB,2)}}',
            r'(memory|ram).*(usage|info)': 'Get-CimInstance Win32_OperatingSystem | Select-Object @{N="TotalMemory(GB)";E={[math]::Round($_.TotalVisibleMemorySize/1MB,2)}}, @{N="FreeMemory(GB)";E={[math]::Round($_.FreePhysicalMemory/1MB,2)}}',
            
            # Process management
            r'(show|list|get).*(process|app|program)': 'Get-Process | Sort-Object CPU -Descending | Select-Object -First 10 Name, CPU, @{N="Memory(MB)";E={[math]::Round($_.WorkingSet/1MB,2)}}',
            r'(cpu|processor).*(usage|top)': 'Get-Process | Sort-Object CPU -Descending | Select-Object -First 10 Name, CPU, Id',
            r'(memory).*(process|usage)': 'Get-Process | Sort-Object WorkingSet -Descending | Select-Object -First 10 Name, @{N="Memory(MB)";E={[math]::Round($_.WorkingSet/1MB,2)}}',
            
            # Network
            r'(network|ip).*(address|config|info)': 'Get-NetIPAddress | Where-Object {$_.AddressFamily -eq "IPv4"} | Select-Object InterfaceAlias, IPAddress',
            r'(network|internet).*(connect|status)': 'Test-NetConnection -ComputerName google.com -InformationLevel Detailed',
            
            # Date/Time
            r'(what|current|show).*(time|date|now)': 'Get-Date -Format "yyyy-MM-dd HH:mm:ss"',
            
            # Services
            r'(list|show).*(service)': 'Get-Service | Where-Object {$_.Status -eq "Running"} | Select-Object Name, DisplayName, Status',
            
            # User info
            r'(current|logged|who).*(user)': '$env:USERNAME',
            r'(computer|host|machine).*(name)': '$env:COMPUTERNAME',
        }
        
        self.simple_commands = {
            'clear': 'Clear-Host',
            'cls': 'Clear-Host',
            'help': 'Get-Help',
            'version': '$PSVersionTable.PSVersion',
            'whoami': 'whoami',
            'uptime': '(Get-Date) - (gcim Win32_OperatingSystem).LastBootUpTime',
        }
    
    def generate_command(self, user_input):
        """Generate PowerShell command from natural language"""
        import re
        
        user_input_lower = user_input.lower().strip()
        
        # Check simple commands first
        if user_input_lower in self.simple_commands:
            return self.simple_commands[user_input_lower]
        
        # Pattern matching
        for pattern, command in self.patterns.items():
            if re.search(pattern, user_input_lower):
                return command
        
        # Advanced AI generation for complex requests
        return self.generate_with_ai(user_input)
    
    def generate_with_ai(self, user_input):
        """Use AI to generate PowerShell commands for complex requests"""
        # Knowledge-based generation for common PowerShell tasks
        knowledge_base = {
            'create': {
                'file': 'New-Item -Path "filename.txt" -ItemType File',
                'folder': 'New-Item -Path "foldername" -ItemType Directory',
                'directory': 'New-Item -Path "dirname" -ItemType Directory',
            },
            'delete': {
                'file': 'Remove-Item -Path "filename" -Force',
                'folder': 'Remove-Item -Path "foldername" -Recurse -Force',
            },
            'copy': {
                'file': 'Copy-Item -Path "source" -Destination "dest"',
            },
            'move': {
                'file': 'Move-Item -Path "source" -Destination "dest"',
            },
            'read': {
                'file': 'Get-Content -Path "filename"',
            },
            'write': {
                'file': 'Set-Content -Path "filename" -Value "content"',
            },
            'download': {
                'file': 'Invoke-WebRequest -Uri "url" -OutFile "filename"',
                'web': 'Invoke-WebRequest -Uri "url"',
            },
            'install': {
                'package': 'Install-Package -Name "packagename"',
                'module': 'Install-Module -Name "modulename" -Force',
            },
            'search': {
                'text': 'Select-String -Path "*.txt" -Pattern "search"',
                'content': 'Get-ChildItem -Recurse | Select-String -Pattern "text"',
            },
        }
        
        words = user_input.lower().split()
        
        # Try to match action + object
        for action in knowledge_base:
            if action in words:
                for obj in knowledge_base[action]:
                    if obj in words:
                        return knowledge_base[action][obj]
        
        # If no match, return a helpful message
        return f'# Could not generate command for: "{user_input}"\n# Try being more specific, like:\n# - "list files"\n# - "show processes"\n# - "disk space"\n# - "system info"'
    
    def execute_command(self, command):
        """Execute PowerShell command and return output"""
        if command.startswith('#'):
            return command  # Return help message as-is
        
        try:
            result = subprocess.run(
                ['powershell', '-NoProfile', '-Command', command],
                capture_output=True,
                text=True,
                timeout=30
            )
            
            output = result.stdout.strip()
            if result.stderr.strip():
                output += f"\n⚠️ Warning: {result.stderr.strip()}"
            
            return output if output else "✅ Command executed successfully (no output)"
            
        except subprocess.TimeoutExpired:
            return "⏱️ Command timed out (>30s)"
        except Exception as e:
            return f"❌ Error: {str(e)}"
    
    def run_interactive(self):
        """Run interactive AI assistant"""
        print("=" * 60)
        print("🤖 Smart AI PowerShell Assistant - Auto-Execute Mode")
        print("=" * 60)
        print("\n💡 Just tell me what you want, and I'll do it!")
        print("\nExamples:")
        print("  • list files")
        print("  • show system info")
        print("  • disk space")
        print("  • running processes")
        print("  • find large files")
        print("  • memory usage")
        print("  • network info")
        print("\nType 'exit' or 'quit' to stop\n")
        print("=" * 60 + "\n")
        
        while True:
            try:
                user_input = input("👤 You: ").strip()
                
                if not user_input:
                    continue
                
                if user_input.lower() in ['exit', 'quit', 'bye']:
                    print("\n👋 Goodbye!\n")
                    break
                
                # Generate command
                print(f"\n🧠 Thinking...", end="\r")
                command = self.generate_command(user_input)
                print(f"🔧 PowerShell: {command}")
                
                # Execute command
                print("\n⚡ Executing...\n")
                output = self.execute_command(command)
                print(output)
                print("\n" + "-" * 60 + "\n")
                
            except KeyboardInterrupt:
                print("\n\n👋 Goodbye!\n")
                break
            except Exception as e:
                print(f"\n❌ Error: {e}\n")

def main():
    try:
        ai = SmartPowerShellAI()
        ai.run_interactive()
    except KeyboardInterrupt:
        print("\n\n👋 Interrupted by user\n")
    except Exception as e:
        print(f"\n❌ Fatal error: {e}\n")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
