@echo off
echo 🚀 Starting ATS-Score Frontend...

REM Check if we're in the right directory
if not exist "package.json" (
    echo ❌ package.json not found. Please run this script from the frontend directory.
    exit /b 1
)

REM Install dependencies
echo Installing dependencies...
call npm install

if %errorlevel% neq 0 (
    echo ❌ Failed to install dependencies
    exit /b 1
)

echo ✅ Dependencies installed successfully

REM Start development server
echo Starting development server...
call npm run dev
