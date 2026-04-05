# PowerShell AI Assistant

A tiny, specialized AI model trained exclusively on PowerShell commands, syntax, and best practices.

## Features

- **Command Prediction**: Suggests PowerShell commands based on context
- **Syntax Correction**: Fixes PowerShell syntax errors
- **Best Practices**: Suggests optimized PowerShell patterns
- **Interactive Learning**: Learns from your PowerShell usage patterns
- **Local Processing**: Everything runs locally on your machine

## Architecture

- **Tiny Transformer Model**: ~10MB trained model
- **PowerShell Corpus**: Trained on official docs, StackOverflow, and real scripts
- **Fast Inference**: Uses ONNX Runtime for GPU acceleration
- **Context-Aware**: Understands Windows system context

## Quick Start

```powershell
# Install dependencies
pip install -r requirements.txt

# Train the model (optional - pre-trained model included)
python train.py

# Run the assistant
python assistant.py
```

## Use Cases

1. **Command Completion**: Type partial commands, get suggestions
2. **Error Debugging**: Paste error messages, get fixes
3. **Script Generation**: Describe what you want, get PowerShell code
4. **Learning Tool**: Ask "how do I..." questions
