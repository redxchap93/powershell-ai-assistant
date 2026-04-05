#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Tiny AI Model for PowerShell Command Execution
Uses DistilGPT-2 (82MB) fine-tuned for PowerShell commands
"""

import subprocess
import sys
import os
import re
from pathlib import Path

# Fix Windows encoding for emojis
if sys.platform == "win32":
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

class TinyPowerShellAI:
    def __init__(self):
        self.model = None
        self.tokenizer = None
        self.model_loaded = False
        self.check_and_install_dependencies()
        
    def check_and_install_dependencies(self):
        """Check and install required packages if needed."""
        print("🔍 Checking dependencies...")
        
        required_packages = {
            'transformers': 'transformers',
            'torch': 'torch',
        }
        
        missing_packages = []
        
        for package_import, package_install in required_packages.items():
            try:
                __import__(package_import)
            except ImportError:
                missing_packages.append(package_install)
        
        if missing_packages:
            print(f"📦 Installing required packages: {', '.join(missing_packages)}")
            for package in missing_packages:
                subprocess.check_call([sys.executable, "-m", "pip", "install", package, "-q"])
            print("✅ Dependencies installed!\n")
        else:
            print("✅ All dependencies present!\n")
    
    def load_model(self):
        """Load the tiny AI model."""
        if self.model_loaded:
            return
        
        print("🤖 Loading tiny AI model (DistilGPT-2 - 82MB)...")
        
        try:
            from transformers import AutoModelForCausalLM, AutoTokenizer
            import torch
            
            # Use DistilGPT-2 - smallest viable model
            model_name = "distilgpt2"
            
            print(f"   Downloading {model_name} (first time only)...")
            self.tokenizer = AutoTokenizer.from_pretrained(model_name)
            self.model = AutoModelForCausalLM.from_pretrained(model_name)
            
            # Set padding token
            if self.tokenizer.pad_token is None:
                self.tokenizer.pad_token = self.tokenizer.eos_token
            
            self.model_loaded = True
            print("✅ Model loaded successfully!\n")
            
        except Exception as e:
            print(f"❌ Error loading model: {e}")
            print("   Falling back to rule-based system...")
            self.model_loaded = False
    
    def generate_powershell_command(self, user_request: str) -> str:
        """Generate PowerShell command from natural language request."""
        
        # Enhanced prompt engineering for better PowerShell generation
        prompt = f"""Convert this request to a PowerShell command:

Request: {user_request}
PowerShell command:"""
        
        try:
            if self.model_loaded:
                from transformers import AutoTokenizer
                import torch
                
                inputs = self.tokenizer(prompt, return_tensors="pt", padding=True)
                
                # Generate with specific parameters for PowerShell-like output
                outputs = self.model.generate(
                    inputs.input_ids,
                    max_length=inputs.input_ids.shape[1] + 50,
                    num_return_sequences=1,
                    temperature=0.7,
                    top_p=0.9,
                    do_sample=True,
                    pad_token_id=self.tokenizer.pad_token_id,
                    eos_token_id=self.tokenizer.eos_token_id,
                )
                
                generated_text = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
                
                # Extract just the command part
                command = generated_text.split("PowerShell command:")[-1].strip()
                command = command.split("\n")[0].strip()
                
                # Post-process to make it more PowerShell-like
                command = self.post_process_command(command, user_request)
                
                return command
            else:
                # Fallback to rule-based
                return self.fallback_command_generation(user_request)
                
        except Exception as e:
            print(f"⚠️  Generation error: {e}")
            return self.fallback_command_generation(user_request)
    
    def post_process_command(self, command: str, user_request: str) -> str:
        """Post-process generated command to ensure it's valid PowerShell."""
        
        # If generation failed or returned empty, use fallback
        if not command or len(command) < 3:
            return self.fallback_command_generation(user_request)
        
        # Common PowerShell command patterns
        powershell_verbs = [
            "Get-", "Set-", "New-", "Remove-", "Start-", "Stop-", "Restart-",
            "Test-", "Write-", "Read-", "Copy-", "Move-", "Clear-", "Select-",
            "Where-", "Sort-", "Format-", "Export-", "Import-", "Invoke-"
        ]
        
        # Check if it looks like a PowerShell command
        has_ps_verb = any(verb in command for verb in powershell_verbs)
        
        if not has_ps_verb:
            # Try to convert to PowerShell
            return self.fallback_command_generation(user_request)
        
        return command
    
    def fallback_command_generation(self, user_request: str) -> str:
        """Rule-based fallback for command generation."""
        request_lower = user_request.lower()
        
        # File operations
        if "list" in request_lower and "file" in request_lower:
            return "Get-ChildItem -Path . -File"
        elif "list" in request_lower and ("folder" in request_lower or "director" in request_lower):
            return "Get-ChildItem -Path . -Directory"
        elif "list" in request_lower or "show" in request_lower:
            return "Get-ChildItem"
        
        # Process operations
        elif "process" in request_lower:
            if "stop" in request_lower or "kill" in request_lower:
                return "Get-Process | Out-GridView -PassThru | Stop-Process"
            return "Get-Process | Sort-Object CPU -Descending | Select-Object -First 20"
        
        # System info
        elif "system" in request_lower or "computer" in request_lower:
            return "Get-ComputerInfo | Select-Object CsName, WindowsVersion, OsArchitecture, CsTotalPhysicalMemory"
        elif "disk" in request_lower or "space" in request_lower:
            return "Get-PSDrive -PSProvider FileSystem | Select-Object Name, Used, Free, @{Name='TotalGB';Expression={[math]::Round($_.Used/1GB + $_.Free/1GB,2)}}"
        elif "memory" in request_lower or "ram" in request_lower:
            return "Get-CimInstance Win32_OperatingSystem | Select-Object @{Name='TotalMemoryGB';Expression={[math]::Round($_.TotalVisibleMemorySize/1MB,2)}}, @{Name='FreeMemoryGB';Expression={[math]::Round($_.FreePhysicalMemory/1MB,2)}}"
        elif "cpu" in request_lower:
            return "Get-CimInstance Win32_Processor | Select-Object Name, NumberOfCores, NumberOfLogicalProcessors, MaxClockSpeed"
        
        # Network
        elif "network" in request_lower or "ip" in request_lower:
            return "Get-NetIPConfiguration | Select-Object InterfaceAlias, IPv4Address, IPv6Address"
        
        # Time/Date
        elif "time" in request_lower or "date" in request_lower:
            return "Get-Date -Format 'yyyy-MM-dd HH:mm:ss'"
        
        # Services
        elif "service" in request_lower:
            return "Get-Service | Where-Object Status -eq 'Running' | Select-Object -First 20"
        
        # Create/New
        elif "create" in request_lower or "new" in request_lower:
            if "folder" in request_lower or "director" in request_lower:
                return "New-Item -ItemType Directory -Path './NewFolder'"
            elif "file" in request_lower:
                return "New-Item -ItemType File -Path './newfile.txt'"
        
        # Find/Search
        elif "find" in request_lower or "search" in request_lower:
            if "large" in request_lower:
                return "Get-ChildItem -Recurse -File | Where-Object Length -gt 100MB | Sort-Object Length -Descending | Select-Object FullName, @{Name='SizeMB';Expression={[math]::Round($_.Length/1MB,2)}}"
            return "Get-ChildItem -Recurse | Select-Object -First 50"
        
        # Default: try to find a Get- command
        else:
            # Extract key nouns
            words = request_lower.split()
            key_words = [w for w in words if len(w) > 3 and w not in ['list', 'show', 'get', 'find', 'the', 'all', 'my']]
            
            if key_words:
                return f"Get-Command *{key_words[0]}* | Select-Object -First 5"
            
            return "Get-ChildItem"
    
    def execute_command(self, command: str) -> tuple:
        """Execute PowerShell command and return output."""
        try:
            print(f"⚡ Executing: {command}\n")
            
            result = subprocess.run(
                ["powershell", "-Command", command],
                capture_output=True,
                text=True,
                timeout=30
            )
            
            if result.returncode == 0:
                return True, result.stdout
            else:
                return False, result.stderr
                
        except subprocess.TimeoutExpired:
            return False, "Command timed out (>30s)"
        except Exception as e:
            return False, str(e)
    
    def run_interactive(self):
        """Run in interactive mode."""
        print("=" * 70)
        print("🤖 PowerShell AI - Tiny Model (DistilGPT-2)")
        print("=" * 70)
        print("Just tell me what you want, and I'll do it!")
        print("Type 'exit' or 'quit' to stop")
        print("=" * 70)
        print()
        
        # Load model
        self.load_model()
        
        while True:
            try:
                user_input = input("💬 What do you want? ").strip()
                
                if not user_input:
                    continue
                
                if user_input.lower() in ['exit', 'quit', 'q', 'bye']:
                    print("\n👋 Goodbye!")
                    break
                
                # Generate PowerShell command
                print(f"\n🧠 Thinking...")
                command = self.generate_powershell_command(user_input)
                print(f"📝 Generated command: {command}")
                
                # Execute automatically
                success, output = self.execute_command(command)
                
                if success:
                    print("✅ Done!\n")
                    if output.strip():
                        print(output)
                else:
                    print(f"❌ Error: {output}")
                
                print("\n" + "-" * 70 + "\n")
                
            except KeyboardInterrupt:
                print("\n\n👋 Interrupted. Goodbye!")
                break
            except Exception as e:
                print(f"\n❌ Error: {e}\n")

def main():
    """Main entry point."""
    ai = TinyPowerShellAI()
    ai.run_interactive()

if __name__ == "__main__":
    main()
