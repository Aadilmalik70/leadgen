@echo off
echo ============================================
echo Email Automation System
echo ============================================
echo.

call venv\Scripts\activate.bat
python email_automation.py

echo.
echo ============================================
echo Automation complete
echo ============================================
pause
