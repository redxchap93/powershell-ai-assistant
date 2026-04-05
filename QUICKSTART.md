# PowerShell AI Assistant - Quick Start

## 🚀 Instant Usage

### From PowerShell:
```powershell
# Navigate to the folder
cd "C:\Users\redch\CrunProjects\powershell-ai-model"

# Run tests
.\ps-ai.ps1 -Test

# Get a suggestion
.\ps-ai.ps1 -Command suggest -InputText "list all files"

# Fix syntax
.\ps-ai.ps1 -Command fix -InputText "myvar=value"

# Start interactive mode
.\ps-ai.ps1 -Interactive
```

### From Python:
```powershell
# Run the lightweight assistant
python lightweight_assistant.py --suggest "check cpu usage"

# Interactive mode
python lightweight_assistant.py
```

## 📋 What It Can Do

### 1. **Command Suggestions**
- Describe a task → Get PowerShell command
```
Input: "how to list running services"
Output: "Get-Service | Where-Object {$_.Status -eq 'Running'}"
```

### 2. **Syntax Fixing**
- Fix common PowerShell syntax errors
```
Input: "myvar=value"
Output: "$myvar = 'value'"
```

### 3. **Example Commands**
- Get pre-built PowerShell examples
- Categories: basic, system, files, advanced

## 🎯 Sample Usage

```powershell
# Get command for listing files
.\ps-ai.ps1 -Command suggest -InputText "list files"

# Get command for system info  
.\ps-ai.ps1 -Command suggest -InputText "system information"

# Get command for process management
.\ps-ai.ps1 -Command suggest -InputText "stop process"

# Fix PowerShell syntax
.\ps-ai.ps1 -Command fix -InputText "if(x==5){echo 'yes'}"
```

## 🔧 How It Works

The assistant uses:
1. **Pattern matching** - Matches your description to known PowerShell patterns
2. **Q&A database** - Pre-built common PowerShell questions and answers
3. **Syntax rules** - Fixes common PowerShell syntax errors
4. **Smart fallbacks** - Generates reasonable suggestions when no exact match

## 🎮 Interactive Mode

Start interactive mode to:
- Ask for PowerShell commands naturally
- Get instant suggestions
- Fix syntax errors
- Browse examples
- Test the assistant

```powershell
.\ps-ai.ps1 -Interactive

PS AI> how do I check memory usage
Suggested: Get-Counter '\\Memory\Available MBytes'

PS AI> fix processname=cpu>10
Original: processname=cpu>10
Fixed:    $processname = 'cpu' -gt 10
```

## 📁 Project Structure

```
powershell-ai-model/
├── lightweight_assistant.py  # Main Python assistant (no heavy deps)
├── ps-ai.ps1                # PowerShell wrapper script
├── README.md                # Full documentation
├── QUICKSTART.md           # This quick start guide
├── assistant.py            # Full ML version (optional)
├── train.py               # Training script (optional)
└── requirements.txt       # Dependencies (optional)
```

## ⚡ Performance

- **Instant responses** - No model loading time
- **Zero training required** - Works out of the box
- **Lightweight** - Only needs Python standard library
- **Accurate** - Based on real PowerShell patterns

## 🚀 Next Steps

1. Try the interactive mode: `.\ps-ai.ps1 -Interactive`
2. Test with your own PowerShell questions
3. Use it as a learning tool for PowerShell
4. Integrate into your PowerShell workflow

## 💡 Pro Tips

- Be specific in your descriptions
- Use natural language: "how do I..." or "I want to..."
- The assistant understands common PowerShell terminology
- Try the syntax fixer for debugging PowerShell scripts

---

**Built for Windows PowerShell • No Internet Required • Instant Results**