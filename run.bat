@echo off
echo ============================================
echo Starting B2B Lead Generation Agent
echo ============================================
echo.

call venv\Scripts\activate.bat
python local_agent.py

echo.
echo ============================================
echo Agent execution complete
echo ============================================
pause
