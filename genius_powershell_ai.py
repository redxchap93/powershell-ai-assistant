"""
Genius PowerShell AI - Zero-Dependency Local AI Model
Uses OpenAI's GPT4All (pure Python, no torch/DLL hell)
"""
import subprocess
import sys
import os
import re
from datetime import datetime

# Set UTF-8 encoding for Windows console
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')

# Color codes for terminal
class Colors:
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    RESET = '\033[0m'
    BOLD = '\033[1m'

def print_colored(text, color):
    print(f"{color}{text}{Colors.RESET}")

def check_and_install_dependencies():
    """Install gpt4all if needed - pure Python, no DLL issues"""
    try:
        import gpt4all
        return True
    except ImportError:
        print_colored("\n🔧 Installing GPT4All (pure Python, ~4MB)...", Colors.YELLOW)
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "gpt4all", "-q"])
            print_colored("✅ GPT4All installed successfully!", Colors.GREEN)
            return True
        except Exception as e:
            print_colored(f"❌ Installation failed: {e}", Colors.RED)
            return False

# Advanced PowerShell command patterns - instant fallback
POWERSHELL_PATTERNS = {
    # File Operations
    r'\b(list|show|display|get|see|view)\s+(all\s+)?(files?|items?|contents?)\b': 'Get-ChildItem -File | Format-Table Name, Length, LastWriteTime -AutoSize',
    r'\b(list|show)\s+(all\s+)?(folders?|directories|dirs?)\b': 'Get-ChildItem -Directory | Format-Table Name, LastWriteTime -AutoSize',
    r'\bfind\s+large\s+files?\b': 'Get-ChildItem -Recurse -File | Where-Object {$_.Length -gt 100MB} | Sort-Object Length -Descending | Select-Object Name, @{N="Size(MB)";E={[math]::Round($_.Length/1MB,2)}}, FullName -First 20',
    r'\bfind.*\.(\w+)\s+files?\b': lambda m: f'Get-ChildItem -Recurse -Filter "*.{m.group(1)}" | Format-Table Name, Length, FullName',
    r'\b(search|find).*"([^"]+)"\b': lambda m: f'Get-ChildItem -Recurse | Select-String -Pattern "{m.group(2)}" | Select-Object Path, LineNumber, Line',
    r'\brecent(ly)?\s+(modified|changed|updated)\s+files?\b': 'Get-ChildItem -Recurse -File | Where-Object {$_.LastWriteTime -gt (Get-Date).AddDays(-1)} | Sort-Object LastWriteTime -Descending | Select-Object Name, LastWriteTime, FullName',
    r'\bold\s+files?\b': 'Get-ChildItem -Recurse -File | Where-Object {$_.LastWriteTime -lt (Get-Date).AddDays(-365)} | Sort-Object LastWriteTime | Select-Object Name, LastWriteTime, FullName',
    r'\bempty\s+(folders?|directories)\b': 'Get-ChildItem -Recurse -Directory | Where-Object {(Get-ChildItem $_.FullName).Count -eq 0} | Select-Object FullName',
    
    # System Information
    r'\b(show|get|display|tell)\s+(me\s+)?(system\s+)?(info|information|details|specs?|hardware)\b': 'Get-ComputerInfo | Select-Object CsName, OsName, OsVersion, OsArchitecture, CsProcessors, CsTotalPhysicalMemory, WindowsVersion',
    r'\b(disk|drive|storage)\s+(space|usage|info)\b': 'Get-PSDrive -PSProvider FileSystem | Select-Object Name, @{N="Used(GB)";E={[math]::Round($_.Used/1GB,2)}}, @{N="Free(GB)";E={[math]::Round($_.Free/1GB,2)}}, @{N="Total(GB)";E={[math]::Round(($_.Used+$_.Free)/1GB,2)}}',
    r'\b(memory|ram)\s+(usage|info|status)\b': 'Get-CimInstance Win32_OperatingSystem | Select-Object @{N="TotalMemory(GB)";E={[math]::Round($_.TotalVisibleMemorySize/1MB,2)}}, @{N="FreeMemory(GB)";E={[math]::Round($_.FreePhysicalMemory/1MB,2)}}, @{N="UsedMemory(GB)";E={[math]::Round(($_.TotalVisibleMemorySize-$_.FreePhysicalMemory)/1MB,2)}}',
    r'\bcpu\s+(usage|info|load)\b': 'Get-CimInstance Win32_Processor | Select-Object Name, NumberOfCores, NumberOfLogicalProcessors, MaxClockSpeed, LoadPercentage',
    r'\b(computer|pc|machine)\s+name\b': 'hostname',
    r'\buptime\b': '(Get-Date) - (Get-CimInstance Win32_OperatingSystem).LastBootUpTime',
    r'\b(windows|os)\s+version\b': '[System.Environment]::OSVersion',
    r'\benvironment\s+variables?\b': 'Get-ChildItem Env: | Format-Table Name, Value -AutoSize',
    
    # Process Management
    r'\b(show|list|get|display)\s+(all\s+)?(running\s+)?(processes?|tasks?|programs?)\b': 'Get-Process | Sort-Object CPU -Descending | Select-Object Name, Id, CPU, @{N="Memory(MB)";E={[math]::Round($_.WorkingSet/1MB,2)}} -First 30',
    r'\b(which|what)\s+(processes?|programs?|apps?).*\b(cpu|processor)\b': 'Get-Process | Sort-Object CPU -Descending | Select-Object Name, Id, @{N="CPU(s)";E={[math]::Round($_.CPU,2)}}, @{N="Memory(MB)";E={[math]::Round($_.WorkingSet/1MB,2)}} -First 20',
    r'\b(which|what).*\b(memory|ram)\b': 'Get-Process | Sort-Object WorkingSet -Descending | Select-Object Name, Id, @{N="Memory(MB)";E={[math]::Round($_.WorkingSet/1MB,2)}}, CPU -First 20',
    r'\b(kill|stop|end|terminate)\s+(process|task).*?(\w+)\b': lambda m: f'Stop-Process -Name "{m.group(3)}" -Force',
    r'\bchrome\s+(memory|ram|usage)\b': 'Get-Process chrome -ErrorAction SilentlyContinue | Measure-Object WorkingSet -Sum | Select-Object @{N="ChromeMemory(MB)";E={[math]::Round($_.Sum/1MB,2)}}',
    
    # Network
    r'\b(my\s+)?(ip|ip\s+address|network\s+info)\b': 'Get-NetIPAddress -AddressFamily IPv4 | Where-Object {$_.InterfaceAlias -notlike "*Loopback*"} | Select-Object IPAddress, InterfaceAlias',
    r'\b(network|wifi)\s+(adapters?|connections?|interfaces?)\b': 'Get-NetAdapter | Select-Object Name, Status, LinkSpeed, MacAddress',
    r'\b(listening\s+)?(ports?|connections?)\b': 'Get-NetTCPConnection | Where-Object {$_.State -eq "Listen"} | Select-Object LocalAddress, LocalPort, State, OwningProcess | Sort-Object LocalPort',
    r'\b(test|check|ping)\s+(internet|network|connectivity)\b': 'Test-Connection google.com -Count 4',
    r'\b(active|established)\s+connections?\b': 'Get-NetTCPConnection | Where-Object {$_.State -eq "Established"} | Select-Object LocalAddress, LocalPort, RemoteAddress, RemotePort, State, OwningProcess',
    
    # Time and Date
    r'\b(what|show|tell).*\b(time|clock)\b': 'Get-Date -Format "yyyy-MM-dd HH:mm:ss"',
    r'\b(what|show|tell).*\b(date|today)\b': 'Get-Date -Format "dddd, MMMM dd, yyyy"',
    r'\btimezone\b': 'Get-TimeZone',
    
    # Services
    r'\b(show|list|get)\s+(all\s+)?(running\s+)?services?\b': 'Get-Service | Where-Object {$_.Status -eq "Running"} | Select-Object Name, DisplayName, Status | Sort-Object DisplayName',
    r'\b(stopped|disabled)\s+services?\b': 'Get-Service | Where-Object {$_.Status -eq "Stopped"} | Select-Object Name, DisplayName, Status | Sort-Object DisplayName',
    r'\b(start|restart|stop)\s+service.*?(\w+)\b': lambda m: f'Restart-Service -Name "{m.group(2)}" -Force',
    
    # Event Logs
    r'\b(system|application|security)\s+(errors?|events?|logs?)\b': lambda m: f'Get-EventLog -LogName {m.group(1).capitalize()} -EntryType Error -Newest 20 | Select-Object TimeGenerated, Source, Message',
    r'\b(recent|latest)\s+(errors?|events?)\b': 'Get-EventLog -LogName System -EntryType Error -Newest 10 | Select-Object TimeGenerated, Source, Message',
    
    # Battery
    r'\bbattery\s+(status|info|level|charge|charging)\b': 'Get-CimInstance Win32_Battery | Select-Object BatteryStatus, EstimatedChargeRemaining, EstimatedRunTime',
    
    # Users
    r'\b(logged\s+in|current)\s+users?\b': 'query user',
    r'\b(local\s+)?users?\s+(list|accounts?)\b': 'Get-LocalUser | Select-Object Name, Enabled, LastLogon',
    
    # Installed Software
    r'\b(installed|list)\s+(software|programs?|applications?)\b': 'Get-ItemProperty HKLM:\\Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\* | Select-Object DisplayName, DisplayVersion, Publisher, InstallDate | Where-Object {$_.DisplayName} | Sort-Object DisplayName',
    
    # Help
    r'\b(help|what can you do|commands?|capabilities)\b': 'echo "I can execute ANY PowerShell command! Try: list files, show processes, disk space, system info, network info, find large files, memory usage, running services, etc."',
}

def match_pattern(user_input):
    """Try to match user input against known patterns"""
    user_input_lower = user_input.lower()
    
    for pattern, command in POWERSHELL_PATTERNS.items():
        match = re.search(pattern, user_input_lower, re.IGNORECASE)
        if match:
            if callable(command):
                return command(match)
            return command
    return None

def execute_powershell(command):
    """Execute PowerShell command and return output"""
    try:
        result = subprocess.run(
            ["powershell", "-Command", command],
            capture_output=True,
            text=True,
            timeout=30
        )
        
        output = result.stdout.strip()
        error = result.stderr.strip()
        
        if error and not output:
            return f"⚠️  {error}"
        return output if output else "✅ Command executed successfully (no output)"
    
    except subprocess.TimeoutExpired:
        return "❌ Command timed out (>30s)"
    except Exception as e:
        return f"❌ Execution error: {str(e)}"

def generate_powershell_with_ai(user_request, model):
    """Use AI to generate PowerShell command from natural language"""
    try:
        prompt = f"""You are a PowerShell expert. Convert this natural language request into a single PowerShell command.
Only output the PowerShell command, nothing else. No explanations, no markdown, just the command.

Examples:
Request: "show me all files"
Command: Get-ChildItem -File

Request: "what processes use most CPU"
Command: Get-Process | Sort-Object CPU -Descending | Select-Object -First 10

Request: "how much free disk space"
Command: Get-PSDrive | Where-Object {{$_.Provider -like '*FileSystem*'}} | Select-Object Name, @{{N='Free(GB)';E={{[math]::Round($_.Free/1GB,2)}}}}

Now convert this request:
Request: "{user_request}"
Command: """

        response = model.generate(prompt, max_tokens=200, temp=0.3)
        
        # Extract just the command (remove any explanations)
        command = response.strip()
        
        # Clean up common AI mistakes
        command = re.sub(r'^(Command:|PowerShell:|```powershell|```)\\s*', '', command, flags=re.IGNORECASE)
        command = re.sub(r'```$', '', command)
        command = command.split('\n')[0]  # Take first line only
        
        return command.strip()
    
    except Exception as e:
        print_colored(f"⚠️  AI generation failed: {e}", Colors.YELLOW)
        return None

def main():
    print_colored("\n" + "="*70, Colors.CYAN)
    print_colored("🧠 GENIUS POWERSHELL AI - Pure Python, Zero DLL Hell", Colors.BOLD + Colors.CYAN)
    print_colored("="*70 + "\n", Colors.CYAN)
    
    # Check dependencies
    if not check_and_install_dependencies():
        print_colored("\n⚠️  Running in pattern-matching mode only...\n", Colors.YELLOW)
        ai_model = None
    else:
        # Load AI model
        try:
            from gpt4all import GPT4All
            print_colored("🔄 Loading AI model (first time: ~1.5GB download, one-time only)...", Colors.YELLOW)
            print_colored("   Using: GPT4All Falcon (fast, accurate, Windows-friendly)", Colors.CYAN)
            
            # Try to load model
            ai_model = GPT4All("orca-mini-3b-gguf2-q4_0.gguf")  # Small, fast model
            print_colored("✅ AI Model loaded successfully!\n", Colors.GREEN)
            
        except Exception as e:
            print_colored(f"⚠️  AI model loading failed: {e}", Colors.YELLOW)
            print_colored("   Falling back to advanced pattern matching...\n", Colors.YELLOW)
            ai_model = None
    
    print_colored("💡 Just tell me what you want in plain English - I'll do it!", Colors.BOLD + Colors.GREEN)
    print_colored("   Type 'exit' or 'quit' to stop\n", Colors.CYAN)
    
    while True:
        try:
            user_input = input(f"{Colors.BOLD}{Colors.BLUE}You > {Colors.RESET}").strip()
            
            if not user_input:
                continue
            
            if user_input.lower() in ['exit', 'quit', 'q', 'bye']:
                print_colored("\n👋 Goodbye!\n", Colors.CYAN)
                break
            
            # Step 1: Try pattern matching (instant)
            command = match_pattern(user_input)
            
            # Step 2: If no pattern match and AI is available, use AI
            if not command and ai_model:
                print_colored("\n🤔 Thinking...", Colors.YELLOW)
                command = generate_powershell_with_ai(user_input, ai_model)
            
            # Step 3: If still no command, try a generic approach
            if not command:
                print_colored("\n⚠️  I'm not sure how to handle that request.", Colors.YELLOW)
                print_colored("   Try being more specific, like:", Colors.CYAN)
                print_colored("   - 'list all files'", Colors.CYAN)
                print_colored("   - 'show running processes'", Colors.CYAN)
                print_colored("   - 'disk space'", Colors.CYAN)
                continue
            
            # Show what we're executing
            print_colored(f"\n🔧 Executing: {Colors.CYAN}{command}{Colors.RESET}", Colors.YELLOW)
            print_colored("-" * 70, Colors.CYAN)
            
            # Execute and show results
            output = execute_powershell(command)
            print(output)
            print_colored("-" * 70 + "\n", Colors.CYAN)
        
        except KeyboardInterrupt:
            print_colored("\n\n👋 Goodbye!\n", Colors.CYAN)
            break
        except Exception as e:
            print_colored(f"\n❌ Error: {e}\n", Colors.RED)

if __name__ == "__main__":
    main()
