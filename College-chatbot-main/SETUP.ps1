# MITS College Chatbot - Automated Setup Script
# Run this script on a new Windows machine to set up the chatbot

Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "MITS College Chatbot - Setup Script" -ForegroundColor Cyan
Write-Host "========================================`n" -ForegroundColor Cyan

$ErrorActionPreference = "Stop"

# Check Python installation
Write-Host "[1/6] Checking Python installation..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version 2>&1
    if ($pythonVersion -match "Python (\d+)\.(\d+)") {
        $major = [int]$matches[1]
        $minor = [int]$matches[2]
        if ($major -ge 3 -and $minor -ge 8) {
            Write-Host "   ✅ Python $pythonVersion found" -ForegroundColor Green
        } else {
            Write-Host "   ❌ Python 3.8+ required. Please install from https://python.org" -ForegroundColor Red
            exit 1
        }
    }
} catch {
    Write-Host "   ❌ Python not found. Please install Python 3.8+ from https://python.org" -ForegroundColor Red
    exit 1
}

# Create virtual environment
Write-Host "`n[2/6] Creating virtual environment..." -ForegroundColor Yellow
Set-Location backend
if (Test-Path .venv) {
    Write-Host "   ⚠️  Virtual environment already exists. Skipping..." -ForegroundColor Yellow
} else {
    python -m venv .venv
    Write-Host "   ✅ Virtual environment created" -ForegroundColor Green
}

# Activate virtual environment and install packages
Write-Host "`n[3/6] Installing Python packages..." -ForegroundColor Yellow
Write-Host "   This may take a few minutes..." -ForegroundColor Gray
& .\.venv\Scripts\python.exe -m pip install --upgrade pip --quiet
& .\.venv\Scripts\python.exe -m pip install -r requirements.txt --quiet
Write-Host "   ✅ All packages installed" -ForegroundColor Green

# Check environment file
Write-Host "`n[4/6] Checking configuration..." -ForegroundColor Yellow
if (Test-Path .env) {
    Write-Host "   ✅ .env file found" -ForegroundColor Green
} else {
    Write-Host "   ⚠️  .env file not found. Copying from example..." -ForegroundColor Yellow
    Copy-Item .env.example .env
    Write-Host "   ⚠️  IMPORTANT: Edit backend/.env and add your GEMINI_API_KEY" -ForegroundColor Yellow
    Write-Host "   Get free key from: https://makersuite.google.com/app/apikey" -ForegroundColor Cyan
}

# Check data file
Write-Host "`n[5/6] Checking data files..." -ForegroundColor Yellow
Set-Location ..
if (Test-Path "data\docs.jsonl") {
    $lineCount = (Get-Content "data\docs.jsonl" | Measure-Object -Line).Lines
    Write-Host "   ✅ Found $lineCount documents in data/docs.jsonl" -ForegroundColor Green
} else {
    Write-Host "   ❌ data/docs.jsonl not found!" -ForegroundColor Red
    Write-Host "   Please ensure the data folder is included" -ForegroundColor Yellow
}

# Test server startup
Write-Host "`n[6/6] Testing server..." -ForegroundColor Yellow
Write-Host "   Starting server (will stop after 5 seconds)..." -ForegroundColor Gray
Set-Location backend
$serverProcess = Start-Process -FilePath ".\.venv\Scripts\python.exe" -ArgumentList "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", "8001" -PassThru -WindowStyle Hidden
Start-Sleep -Seconds 5
try {
    $response = Invoke-WebRequest -Uri "http://localhost:8001/health" -UseBasicParsing -TimeoutSec 2
    if ($response.StatusCode -eq 200) {
        Write-Host "   ✅ Server test successful!" -ForegroundColor Green
    }
} catch {
    Write-Host "   ⚠️  Server test failed, but this might be normal" -ForegroundColor Yellow
} finally {
    Stop-Process -Id $serverProcess.Id -Force -ErrorAction SilentlyContinue
}

Set-Location ..

# Final instructions
Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "Setup Complete! 🎉" -ForegroundColor Green
Write-Host "========================================`n" -ForegroundColor Cyan

Write-Host "To start the chatbot:" -ForegroundColor White
Write-Host "  1. Open PowerShell in the project folder" -ForegroundColor Gray
Write-Host "  2. Run: .\START.ps1" -ForegroundColor Cyan
Write-Host "`nOr manually:" -ForegroundColor White
Write-Host "  1. cd backend" -ForegroundColor Gray
Write-Host "  2. .\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8001" -ForegroundColor Gray
Write-Host "  3. Open frontend/test-chatbot.html in browser" -ForegroundColor Gray

Write-Host "`n⚠️  Don't forget to add your GEMINI_API_KEY in backend/.env!" -ForegroundColor Yellow
Write-Host "   Get it free from: https://makersuite.google.com/app/apikey`n" -ForegroundColor Cyan
