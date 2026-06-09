@echo off
cd /d "%~dp0"
echo ========================================
echo   AI Time Matrix - Starting Server
echo ========================================
echo.
echo Open your browser to: http://localhost:8080
echo (On mobile, use http://<your-ip>:8080 on the same WiFi)
echo.
echo Press Ctrl+C to stop.
echo.
python app.py
pause
