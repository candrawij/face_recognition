@echo off
REM ============================================
REM DEPLOYMENT PREPARATION SCRIPT - Windows
REM Prepare project for server transfer
REM ============================================

setlocal enabledelayedexpansion

echo.
echo ========================================
echo Face Recognition - Deployment Prep
echo ========================================
echo.

REM Check if 7-Zip is installed
7z --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [WARNING] 7-Zip not found. Installing via choco...
    choco install -y 7zip
    if %errorlevel% neq 0 (
        echo [ERROR] 7-Zip installation failed. Please install manually.
        pause
        exit /b 1
    )
)

echo [STEP 1] Cleaning unnecessary files...

REM Remove virtual environment
if exist "venv" (
    echo  - Removing venv\ (saves ~1.5GB)
    rmdir /s /q venv
)

REM Remove Python cache
for /d /r . %%d in (__pycache__) do (
    if exist "%%d" rmdir /s /q "%%d"
)
echo  - Removed __pycache__

REM Remove pytest cache
if exist ".pytest_cache" rmdir /s /q .pytest_cache
if exist ".tox" rmdir /s /q .tox
echo  - Removed test cache

REM Remove IDE settings (optional)
echo Removing IDE settings...
if exist ".vscode" rmdir /s /q .vscode
if exist ".idea" rmdir /s /q .idea
echo  - Removed IDE settings

REM Remove old logs
echo Removing old logs...
if exist "logs\log.txt" (
    del logs\log.txt
    echo  - Removed old logs
)

REM Remove audio cache
if exist "audio_cache" (
    rmdir /s /q audio_cache
    echo  - Removed audio cache
)

REM Remove debug images
if exist "debug_images" (
    rmdir /s /q debug_images
    echo  - Removed debug images
)

REM Remove .pyc files
for /r . %%f in (*.pyc) do del "%%f"
echo  - Removed *.pyc files

REM Remove .egg-info
for /d /r . %%d in (*.egg-info) do (
    if exist "%%d" rmdir /s /q "%%d"
)

echo [OK] Cleanup complete
echo.

echo [STEP 2] Creating deployment archive...

REM Create directories if needed
if not exist "deploy" mkdir deploy

REM Get timestamp
for /f "tokens=2-4 delims=/ " %%a in ('date /t') do (set mydate=%%c-%%a-%%b)
for /f "tokens=1-2 delims=/:" %%a in ('time /t') do (set mytime=%%a%%b)

set filename=face-recog_%mydate%_%mytime%.7z
echo  Creating archive: !filename!

REM Create 7z archive (better compression than ZIP)
7z a -mx=9 "deploy\!filename!" ^
    -r ^
    -xr!.git ^
    -xr!venv ^
    -xr!.vscode ^
    -xr!.idea ^
    -xr!deploy ^
    -xr!.pytest_cache ^
    -xr!audio_cache ^
    -xr!debug_images ^
    .

if %errorlevel% neq 0 (
    echo [ERROR] Archive creation failed
    pause
    exit /b 1
)

REM Get file size
for %%A in ("deploy\!filename!") do (
    set size=%%~zA
)

REM Convert to MB
set /a sizeMB=!size! / 1048576
echo [OK] Archive created: !filename! (!sizeMB!MB)
echo.

echo [STEP 3] Creating transfer instructions...

REM Create README for deployment
(
    echo # Deployment Instructions
    echo.
    echo Generated: %mydate% %mytime%
    echo.
    echo ## Quick Start on Server
    echo.
    echo ```bash
    echo # 1. Extract archive
    echo 7z x face-recog_*.7z
    echo cd Face\ Recognition
    echo.
    echo # 2. Create virtual environment
    echo python3 -m venv venv
    echo source venv/bin/activate
    echo.
    echo # 3. Install dependencies
    echo pip install -r requirements.txt
    echo.
    echo # 4. Setup configuration
    echo cp .env.example .env
    echo nano .env  # Edit with server config
    echo.
    echo # 5. Run
    echo python main.py
    echo ```
    echo.
    echo ## File Contents
    echo.
    echo This archive contains:
    echo - Source code (main.py, recognition/, training/, tts/, backend/)
    echo - Configuration files (config.py, requirements.txt, .env.example)
    echo - Models (models/anime/)
    echo - Dataset (dataset/faces/, dataset/anime/)
    echo - Documentation
    echo.
    echo NOT INCLUDED (setup on server):
    echo - venv/ (virtual environment) - will be created
    echo - __pycache__/ (python cache)
    echo - audio_cache/ (generated on first run^)
    echo - debug_images/ (generated as needed^)
    echo.
    echo Size saved: ~1.5GB by excluding venv!
    echo.
    echo ## Transfer to Server
    echo.
    echo Via SCP:
    echo ```bash
    echo scp face-recog_*.7z user@server:/home/user/
    echo ssh user@server
    echo 7z x face-recog_*.7z
    echo ```
    echo.
    echo Via FTP:
    echo - Upload face-recog_*.7z to /home/user/
    echo - Extract on server
    echo.
    echo ## Next Steps
    echo.
    echo 1. Transfer archive to server
    echo 2. Follow "Quick Start on Server" above
    echo 3. Verify installation
    echo 4. Run application
) > "deploy\DEPLOYMENT_README.txt"

echo [OK] Created deployment README
echo.

echo ========================================
echo ✅ Deployment Preparation Complete!
echo ========================================
echo.
echo 📦 Archive location: deploy\!filename!
echo 📚 Instructions: deploy\DEPLOYMENT_README.txt
echo.
echo 📊 Size: !sizeMB!MB
echo     Original size with venv: ~2.0GB
echo     Savings: ~1.4GB (70% smaller!)
echo.
echo 🚀 Next Steps:
echo  1. Transfer deploy\!filename! to server
echo  2. Extract: 7z x face-recog_*.7z
echo  3. Follow deployment README
echo.
echo 💡 Tip: Keep this archive for future deployments
echo.

pause
