# PowerShell AI Assistant - Self-Sufficient Offline Model

A completely offline, self-sufficient AI model specialized exclusively for PowerShell. No internet connection required, no external dependencies beyond PowerShell itself.

## 🚀 Features

- **100% Offline**: Works without internet connection
- **PowerShell Specialized**: Focused only on PowerShell commands and scripting
- **Code Generation**: Generate PowerShell scripts from natural language
- **Error Fixing**: Diagnose and fix PowerShell errors
- **Execution Capability**: Can execute generated code (with safety prompts)
- **Learning System**: Builds knowledge base from your local system
- **Dual Interface**: PowerShell-native and Python-based interfaces

## 📦 Components

1. **`ps_ai_executor.ps1`** - PowerShell-native AI (recommended)
2. **`offline_powershell_ai.py`** - Python AI with SQLite knowledge base
3. **`build_knowledge_base.ps1`** - Build knowledge from your system
4. **`launch_ai.ps1`** - Unified launcher with menu interface

## 🎯 Quick Start

### Method 1: Launcher (Recommended)
```powershell
# Launch the interactive menu
.\launch_ai.ps1
```

### Method 2: Direct PowerShell AI
```powershell
# Interactive mode
.\ps_ai_executor.ps1 -Interactive

# Single query
.\ps_ai_executor.ps1 -Request "How do I list all files?" -Execute
```

### Method 3: Python AI (if Python installed)
```powershell
# Interactive mode
python offline_powershell_ai.py --interactive

# Single query
python offline_powershell_ai.py --query "What does Get-Process do?"
```

## 🔧 Building Knowledge Base

The AI learns from your local PowerShell environment:

```powershell
# Build comprehensive knowledge base
.\build_knowledge_base.ps1

# This will:
# 1. Collect all available cmdlets and functions
# 2. Extract help documentation
# 3. Build common pattern library
# 4. Create error solution database
# 5. Save to powershell_knowledge.json
```

## 💡 Example Queries

### Code Generation
- "Create a script to find large files"
- "Generate code to monitor CPU usage"
- "Write a function to backup files"
- "Create a service status checker"

### How-to Questions
- "How do I list all files in a directory?"
- "How to check running processes?"
- "How do I create a new folder?"
- "How to read a text file?"

### Error Fixing
- "Fix: Get-ChildItem access denied"
- "Error: The term is not recognized"
- "Fix cannot index into null array"
- "Error: Missing closing brace"

### Explanations
- "What does Get-Process do?"
- "Explain PowerShell pipeline"
- "What are PowerShell modules?"
- "Explain error handling in PowerShell"

### System Tasks
- "Get system information"
- "Check disk space"
- "List all services"
- "Monitor network connections"

## 🏗️ Architecture

### Knowledge Base
- **Cmdlets Database**: All PowerShell cmdlets with descriptions and examples
- **Pattern Library**: Common PowerShell patterns and idioms
- **Error Solutions**: Solutions for common PowerShell errors
- **System Context**: Your system's PowerShell environment

### AI Engine
- **Request Understanding**: Natural language to PowerShell intent mapping
- **Code Generation**: Context-aware PowerShell code generation
- **Error Diagnosis**: Pattern-based error identification and fixing
- **Safe Execution**: Controlled code execution with safety checks

## 🔒 Safety Features

- **Code Review**: Always review generated code before execution
- **Execution Confirmation**: Prompts before executing any code
- **Offline Operation**: No data leaves your machine
- **No Permanent Changes**: Unless explicitly executed with confirmation

## 📊 Knowledge Collection

The AI builds knowledge from:
- Local PowerShell cmdlets and functions
- Help documentation
- Common PowerShell patterns
- System configuration
- User queries and interactions

## 🛠️ Requirements

### Minimum
- Windows PowerShell 5.0+ or PowerShell 7+
- Windows 7+ or compatible system

### Optional (for Python interface)
- Python 3.6+
- No additional Python packages required

## 📁 Project Structure

```
powershell-ai-model/
├── ps_ai_executor.ps1          # Main PowerShell AI
├── offline_powershell_ai.py    # Python AI with SQLite
├── build_knowledge_base.ps1    # Knowledge builder
├── launch_ai.ps1              # Unified launcher
├── powershell_knowledge.json   # Generated knowledge base
├── powershell_knowledge.db     # SQLite knowledge base
└── README.md                  # This file
```

## 🚨 Important Notes

1. **Review Code**: Always review AI-generated code before execution
2. **Administrator Rights**: Some commands require elevated privileges
3. **Execution Policy**: May need to adjust PowerShell execution policy
4. **System Differences**: Generated code may need adjustment for your specific system

## 🤝 Contributing

This is a self-contained offline AI. To improve it:

1. Use the `build_knowledge_base.ps1` to enhance the knowledge base
2. Add common patterns to the pattern library
3. Document new error solutions
4. Test with various PowerShell scenarios

## 📄 License

Self-contained for personal and educational use.

## 🎯 Mission

To create a completely offline, self-sufficient AI assistant that makes PowerShell more accessible and powerful for everyone, regardless of internet connectivity.

---

**Ready to start?** Run `.\launch_ai.ps1` and explore PowerShell with your AI assistant!