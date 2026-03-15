@echo off
echo Starting FinanceIQ...
start "Backend" cmd /k "cd backend && python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000"
timeout /t 3 >nul
start "Frontend" cmd /k "cd frontend && npm run dev"
echo Backend: http://localhost:8000
echo Frontend: http://localhost:5173
echo Demo login: demo / demo123
