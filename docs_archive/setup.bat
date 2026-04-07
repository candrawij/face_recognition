@echo off
REM ============================================
REM SETUP SCRIPT - Face Recognition Project
REM For Windows Users
REM ============================================

echo.
echo ========================================
echo Face Recognition Project - Setup Script
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python is not installed or not in PATH
    echo Please install Python from https://www.python.org/downloads/
    echo Make sure to check "Add Python to PATH" during installation
    pause
    exit /b 1
)

echo [OK] Python is installed
python --version
echo.

REM Create virtual environment
echo [SETUP] Creating virtual environment...
if exist "venv" (
    echo [WARNING] Virtual environment already exists. Skipping...
) else (
    python -m venv venv
    echo [OK] Virtual environment created
)
echo.

REM Activate virtual environment
echo [SETUP] Activating virtual environment...
call venv\Scripts\activate.bat
if %errorlevel% neq 0 (
    echo [ERROR] Failed to activate virtual environment
    pause
    exit /b 1
)
echo [OK] Virtual environment activated
echo.

REM Upgrade pip
echo [SETUP] Upgrading pip...
python -m pip install --upgrade pip --quiet
echo [OK] pip upgraded
echo.

REM Install dependencies
echo [SETUP] Installing core dependencies from requirements.txt...
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo [ERROR] Failed to install dependencies
    pause
    exit /b 1
)
echo [OK] Dependencies installed
echo.

REM Ask about optional dependencies
setlocal enabledelayedexpansion
echo Do you want to install optional dependencies? (y/n)
set /p install_optional="Choice: "
if /i "%install_optional%"=="y" (
    echo [SETUP] Installing optional dependencies...
    pip install -r requirements-optional.txt
    echo [OK] Optional dependencies installed
    echo.
)

REM Ask about GPU support
echo Do you have NVIDIA GPU and want CUDA support? (y/n)
set /p install_gpu="Choice: "
if /i "%install_gpu%"=="y" (
    echo [SETUP] Installing PyTorch with CUDA support...
    echo This will take some time...
    pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
    echo [OK] PyTorch with CUDA installed
    echo.
)

REM Verify installation
echo [VERIFY] Checking installation...
python -c "import cv2; print('[OK] OpenCV version:', cv2.__version__)"
python -c "import face_recognition; print('[OK] face-recognition installed')"
python -c "import torch; print('[OK] PyTorch version:', torch.__version__)"
python -c "import flask; print('[OK] Flask version:', flask.__version__)"
python -c "import numpy; print('[OK] NumPy version:', numpy.__version__)"
echo.

REM Create user structure if needed
if not exist "dataset\faces" (
    echo [SETUP] Creating dataset\faces folder...
    mkdir dataset\faces
)
if not exist "dataset\anime" (
    echo [SETUP] Creating dataset\anime folder...
    mkdir dataset\anime
)
if not exist "logs" (
    echo [SETUP] Creating logs folder...
    mkdir logs
)
if not exist "audio_cache" (
    echo [SETUP] Creating audio_cache folder...
    mkdir audio_cache
)

echo.
echo ========================================
echo Setup Complete!
echo ========================================
echo.
echo [NEXT STEPS]
echo 1. Add photos to dataset\faces\ folder
echo    (filename = person name, e.g., john.jpg)
echo.
echo 2. Run the application:
echo    python main.py
echo.
echo 3. To activate environment in future:
echo    venv\Scripts\activate
echo.
echo 4. To deactivate environment:
echo    deactivate
echo.
echo [OPTIONAL]
echo - Train anime model: python training\train.py
echo - Run REST API: python backend\server.py
echo - See SETUP.md for more details
echo.

pause
