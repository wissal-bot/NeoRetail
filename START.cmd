@echo off
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy RemoteSigned -Command "Unblock-File -LiteralPath '.\scripts\run_all.ps1'; & '.\scripts\run_all.ps1' -ExistingEnv 'C:\Users\Steeve\Desktop\NeoRetail\NeoRetail\infra\.env'"
pause
