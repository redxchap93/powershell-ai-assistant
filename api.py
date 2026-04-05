#!/usr/bin/env python3
"""
FastAPI server for PowerShell AI Assistant.
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn
from typing import Optional, List
import json

from assistant import PowerShellAIAssistant

app = FastAPI(title="PowerShell AI Assistant API", version="1.0.0")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize assistant
assistant = PowerShellAIAssistant()

# Request/Response models
class SuggestionRequest(BaseModel):
    description: str
    context: Optional[dict] = None

class CompletionRequest(BaseModel):
    prompt: str
    max_tokens: Optional[int] = 50

class FixRequest(BaseModel):
    code: str

class SuggestionResponse(BaseModel):
    description: str
    suggestion: str
    confidence: Optional[float] = None

class CompletionResponse(BaseModel):
    prompt: str
    completion: str
    full_command: str

class FixResponse(BaseModel):
    original: str
    fixed: str

class HealthResponse(BaseModel):
    status: str
    model_loaded: bool
    device: str
    vocab_size: int

@app.get("/")
async def root():
    return {
        "message": "PowerShell AI Assistant API",
        "endpoints": {
            "/health": "Check API health and model status",
            "/suggest": "POST - Suggest PowerShell command",
            "/complete": "POST - Complete partial command",
            "/fix": "POST - Fix PowerShell syntax",
            "/context": "GET - Get system context"
        }
    }

@app.get("/health")
async def health() -> HealthResponse:
    """Check API health and model status."""
    return HealthResponse(
        status="healthy",
        model_loaded=assistant.model is not None,
        device=str(assistant.device),
        vocab_size=len(assistant.vocab) if assistant.vocab else 0
    )

@app.post("/suggest", response_model=SuggestionResponse)
async def suggest_command(request: SuggestionRequest):
    """Suggest a PowerShell command for a given task description."""
    try:
        suggestion = assistant.suggest_command(request.description)
        
        # Simple confidence calculation based on model availability
        confidence = 0.8 if assistant.model else 0.5
        
        return SuggestionResponse(
            description=request.description,
            suggestion=suggestion,
            confidence=confidence
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/complete", response_model=CompletionResponse)
async def complete_command(request: CompletionRequest):
    """Complete a partial PowerShell command."""
    try:
        completion = assistant.generate_completion(
            request.prompt,
            max_tokens=request.max_tokens
        )
        
        full_command = request.prompt + " " + completion
        
        return CompletionResponse(
            prompt=request.prompt,
            completion=completion,
            full_command=full_command.strip()
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/fix", response_model=FixResponse)
async def fix_syntax(request: FixRequest):
    """Fix PowerShell syntax errors."""
    try:
        fixed = assistant.fix_syntax(request.code)
        
        return FixResponse(
            original=request.code,
            fixed=fixed
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/context")
async def get_context():
    """Get current system context."""
    try:
        context = assistant.get_system_context()
        return context
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/examples")
async def get_examples():
    """Get example PowerShell commands."""
    examples = {
        "basic_commands": [
            "Get-ChildItem -Path . -File",
            "Get-Process | Sort-Object CPU -Descending",
            "Get-Service | Where-Object {$_.Status -eq 'Running'}",
            "Get-Content -Path 'C:\\file.txt'",
            "Set-Content -Path 'C:\\file.txt' -Value 'Hello World'"
        ],
        "system_info": [
            "Get-ComputerInfo",
            "Get-NetIPConfiguration",
            "Get-PSDrive | Select-Object Name, Used, Free",
            "Get-Counter '\\\\Processor(_Total)\\\\% Processor Time'"
        ],
        "file_operations": [
            "New-Item -Path 'C:\\NewFolder' -ItemType Directory",
            "Copy-Item -Path 'C:\\source.txt' -Destination 'C:\\dest.txt'",
            "Remove-Item -Path 'C:\\file.txt' -Force",
            "Rename-Item -Path 'C:\\old.txt' -NewName 'new.txt'"
        ]
    }
    return examples

if __name__ == "__main__":
    print("Starting PowerShell AI Assistant API...")
    print("Server will run at: http://localhost:8000")
    print("API documentation: http://localhost:8000/docs")
    uvicorn.run(app, host="0.0.0.0", port=8000)