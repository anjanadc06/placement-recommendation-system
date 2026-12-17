@echo off
cd /d "%~dp0"
start "Backend" cmd /k "cd backend && uvicorn main:app --reload"
set PORT=3001
start "Frontend" cmd /k "cd frontend && npm start"
