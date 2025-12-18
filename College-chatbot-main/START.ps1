# MITS College Chatbot - Start Script
# Quick start script to launch the chatbot

Write-Host "`n🎓 Starting MITS College Chatbot...`n" -ForegroundColor Cyan

# Check if virtual environment exists
if (-not (Test-Path "backend\.venv\Scripts\python.exe")) {
    Write-Host "❌ Virtual environment not found!" -ForegroundColor Red
    Write-Host "Please run SETUP.ps1 first`n" -ForegroundColor Yellow
    exit 1
}

# Start server in new window
Write-Host "🚀 Starting backend server on http://localhost:8001..." -ForegroundColor Yellow
Start-Process powershell -ArgumentList "-NoExit", "-Command", @"
Write-Host '========================================' -ForegroundColor Cyan;
Write-Host 'MITS College Chatbot - Backend Server' -ForegroundColor Cyan;
Write-Host '========================================' -ForegroundColor Cyan;
Write-Host '';
Write-Host 'Server URL: http://localhost:8001' -ForegroundColor Green;
Write-Host 'API Endpoint: http://localhost:8001/api/chat' -ForegroundColor Green;
Write-Host 'Docs: http://localhost:8001/docs' -ForegroundColor Green;
Write-Host '';
Write-Host 'Press CTRL+C to stop the server' -ForegroundColor Yellow;
Write-Host '';
cd backend;
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8001
"@

# Wait for server to start
Write-Host "⏳ Waiting for server to initialize..." -ForegroundColor Gray
Start-Sleep -Seconds 5

# Check if server is running
try {
    $response = Invoke-WebRequest -Uri "http://localhost:8001/health" -UseBasicParsing -TimeoutSec 3
    if ($response.StatusCode -eq 200) {
        Write-Host "✅ Server is running!" -ForegroundColor Green
    }
} catch {
    Write-Host "⚠️  Server might still be initializing..." -ForegroundColor Yellow
}

# Open frontend
Write-Host "🌐 Opening chatbot in browser..." -ForegroundColor Yellow
Start-Sleep -Seconds 2
Start-Process "frontend\test-chatbot.html"

Write-Host "`n✅ Chatbot launched successfully!" -ForegroundColor Green
Write-Host "`n📝 Quick Tips:" -ForegroundColor Cyan
Write-Host "   • Ask about admissions, courses, exams, etc." -ForegroundColor Gray
Write-Host "   • The chatbot uses AI to understand your questions" -ForegroundColor Gray
Write-Host "   • Check the backend window for server logs" -ForegroundColor Gray
Write-Host "   • Close the backend window to stop the server`n" -ForegroundColor Gray
