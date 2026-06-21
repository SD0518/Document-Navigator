@echo off
REM Document Navigator - Quick Start Script for Windows

echo =========================================
echo Document Navigator - Setup & Launch
echo =========================================
echo.

REM Check if .env exists
if not exist ".env" (
    echo [!] Creating .env file...
    echo Groq_API_KEY=your_groq_api_key_here > .env
    echo.
    echo [!] IMPORTANT: Edit .env file and add your Groq API key!
    echo.
) else (
    echo [+] .env file found
)

REM Check if requirements are installed
echo [*] Checking dependencies...
pip list | findstr streamlit >nul
if errorlevel 1 (
    echo [!] Installing requirements...
    pip install -r requirements.txt
) else (
    echo [+] Dependencies already installed
)

echo.
echo =========================================
echo Starting Streamlit App...
echo =========================================
echo.
echo The app will open in your browser at:
echo   http://localhost:8501
echo.
echo Press CTRL+C to stop the server
echo.

streamlit run streamlit_app.py
