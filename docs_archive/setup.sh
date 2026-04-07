#!/bin/bash

# ============================================
# SETUP SCRIPT - Face Recognition Project
# For Linux/macOS Users
# ============================================

echo ""
echo "========================================"
echo "Face Recognition Project - Setup Script"
echo "========================================"
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "[ERROR] Python 3 is not installed"
    echo "Install with:"
    echo "  Ubuntu/Debian: sudo apt-get install python3 python3-pip python3-venv"
    echo "  macOS: brew install python3"
    exit 1
fi

echo "[OK] Python 3 is installed"
python3 --version
echo ""

# Create virtual environment
echo "[SETUP] Creating virtual environment..."
if [ -d "venv" ]; then
    echo "[WARNING] Virtual environment already exists. Skipping..."
else
    python3 -m venv venv
    echo "[OK] Virtual environment created"
fi
echo ""

# Activate virtual environment
echo "[SETUP] Activating virtual environment..."
source venv/bin/activate
if [ $? -ne 0 ]; then
    echo "[ERROR] Failed to activate virtual environment"
    exit 1
fi
echo "[OK] Virtual environment activated"
echo ""

# Install system dependencies (Linux only)
if [[ "$OSTYPE" == "linux-gnu"* ]]; then
    echo "[SETUP] Installing system dependencies..."
    echo "You may be prompted for sudo password"
    sudo apt-get update
    sudo apt-get install -y ffmpeg libsndfile1 libportaudio2
    echo "[OK] System dependencies installed"
    echo ""
fi

# Upgrade pip
echo "[SETUP] Upgrading pip..."
python -m pip install --upgrade pip --quiet
echo "[OK] pip upgraded"
echo ""

# Install dependencies
echo "[SETUP] Installing core dependencies from requirements.txt..."
pip install -r requirements.txt
if [ $? -ne 0 ]; then
    echo "[ERROR] Failed to install dependencies"
    exit 1
fi
echo "[OK] Dependencies installed"
echo ""

# Ask about optional dependencies
read -p "Do you want to install optional dependencies? (y/n): " install_optional
if [[ "$install_optional" == "y" || "$install_optional" == "Y" ]]; then
    echo "[SETUP] Installing optional dependencies..."
    pip install -r requirements-optional.txt
    echo "[OK] Optional dependencies installed"
    echo ""
fi

# Ask about GPU support
read -p "Do you have NVIDIA GPU and want CUDA support? (y/n): " install_gpu
if [[ "$install_gpu" == "y" || "$install_gpu" == "Y" ]]; then
    echo "[SETUP] Installing PyTorch with CUDA support..."
    echo "This will take some time..."
    pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
    echo "[OK] PyTorch with CUDA installed"
    echo ""
fi

# Verify installation
echo "[VERIFY] Checking installation..."
python -c "import cv2; print('[OK] OpenCV version:', cv2.__version__)"
python -c "import face_recognition; print('[OK] face-recognition installed')"
python -c "import torch; print('[OK] PyTorch version:', torch.__version__)"
python -c "import flask; print('[OK] Flask version:', flask.__version__)"
python -c "import numpy; print('[OK] NumPy version:', numpy.__version__)"
echo ""

# Create folder structure if needed
mkdir -p dataset/faces
mkdir -p dataset/anime
mkdir -p logs
mkdir -p audio_cache
mkdir -p debug_images
mkdir -p temp

echo ""
echo "========================================"
echo "Setup Complete!"
echo "========================================"
echo ""
echo "[NEXT STEPS]"
echo "1. Add photos to dataset/faces/ folder"
echo "   (filename = person name, e.g., john.jpg)"
echo ""
echo "2. Run the application:"
echo "   python main.py"
echo ""
echo "3. To activate environment in future:"
echo "   source venv/bin/activate"
echo ""
echo "4. To deactivate environment:"
echo "   deactivate"
echo ""
echo "[OPTIONAL]"
echo "- Train anime model: python training/train.py"
echo "- Run REST API: python backend/server.py"
echo "- See SETUP.md for more details"
echo ""
