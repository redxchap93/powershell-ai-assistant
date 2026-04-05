# PowerShell AI Assistant Setup Script

Write-Host "=== PowerShell AI Assistant Setup ===" -ForegroundColor Cyan
Write-Host "Setting up specialized AI model for PowerShell commands..." -ForegroundColor Yellow

# Check Python
Write-Host "`n[1/5] Checking Python installation..." -ForegroundColor Green
$pythonVersion = python --version 2>$null
if ($LASTEXITCODE -ne 0) {
    Write-Host "Python not found! Please install Python 3.8+ from python.org" -ForegroundColor Red
    exit 1
}
Write-Host "Python version: $pythonVersion" -ForegroundColor Green

# Check pip
Write-Host "`n[2/5] Checking pip..." -ForegroundColor Green
$pipVersion = pip --version 2>$null
if ($LASTEXITCODE -ne 0) {
    Write-Host "pip not found! Installing pip..." -ForegroundColor Yellow
    python -m ensurepip --upgrade
}
Write-Host "pip is available" -ForegroundColor Green

# Install Python dependencies
Write-Host "`n[3/5] Installing Python dependencies..." -ForegroundColor Green
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
pip install transformers onnxruntime-gpu sentencepiece protobuf
pip install numpy pandas scikit-learn python-dotenv
pip install fastapi uvicorn pydantic requests psutil
pip install colorama rich

Write-Host "Python dependencies installed successfully!" -ForegroundColor Green

# Create data directory
Write-Host "`n[4/5] Setting up directories..." -ForegroundColor Green
New-Item -ItemType Directory -Force -Path "data\training"
New-Item -ItemType Directory -Force -Path "models"
Write-Host "Directories created" -ForegroundColor Green

# Collect training data
Write-Host "`n[5/5] Collecting PowerShell training data..." -ForegroundColor Green
python data_collector.py

Write-Host "`n=== Setup Complete! ===" -ForegroundColor Cyan
Write-Host "`nNext steps:" -ForegroundColor Yellow
Write-Host "1. Train the model: python train.py" -ForegroundColor White
Write-Host "2. Run interactive assistant: python assistant.py" -ForegroundColor White
Write-Host "3. Start API server: python api.py" -ForegroundColor White
Write-Host "`nQuick test: python assistant.py --suggest 'list all files'" -ForegroundColor White

Write-Host "`nNote: Training will use your GPU (RTX 4060 Ti) for acceleration!" -ForegroundColor Magenta