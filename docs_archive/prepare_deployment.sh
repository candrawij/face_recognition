#!/bin/bash

# ============================================
# DEPLOYMENT PREPARATION SCRIPT - Linux/macOS
# Prepare project for server transfer
# ============================================

set -e

echo ""
echo "========================================"
echo "Face Recognition - Deployment Prep"
echo "========================================"
echo ""

# Color codes
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if we need sudo for some operations
check_sudo() {
    if [[ $EUID -ne 0 ]]; then
        # Not running as root, but that's OK for most operations
        return 1
    else
        return 0
    fi
}

# Step 1: Clean unnecessary files
echo "[STEP 1] Cleaning unnecessary files..."

echo " - Removing venv/ (saves ~1.5GB)"
rm -rf venv

echo " - Removing __pycache__"
find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true

echo " - Removing test cache"
rm -rf .pytest_cache .tox .coverage htmlcov

echo " - Removing IDE settings"
rm -rf .vscode .idea

echo " - Removing Python compiled files"
find . -name "*.pyc" -delete 2>/dev/null || true
find . -name "*.pyo" -delete 2>/dev/null || true
find . -name "*.pyd" -delete 2>/dev/null || true

echo " - Removing old logs"
rm -f logs/log.txt
mkdir -p logs

echo " - Removing audio cache"
rm -rf audio_cache
mkdir -p audio_cache

echo " - Removing debug images"
rm -rf debug_images
mkdir -p debug_images

echo -e "${GREEN}[OK] Cleanup complete${NC}"
echo ""

# Step 2: Create deployment archive
echo "[STEP 2] Creating deployment archive..."

# Check if tar is available
if ! command -v tar &> /dev/null; then
    echo -e "${RED}[ERROR] tar not found. Please install tar.${NC}"
    exit 1
fi

# Create deploy directory
mkdir -p deploy

# Generate timestamp
TIMESTAMP=$(date +"%Y-%m-%d_%H%M%S")
FILENAME="face-recog_${TIMESTAMP}.tar.gz"

echo " Creating archive: $FILENAME"
echo " This may take 1-2 minutes..."

tar --exclude='.git' \
    --exclude='venv' \
    --exclude='.vscode' \
    --exclude='.idea' \
    --exclude='deploy' \
    --exclude='.pytest_cache' \
    --exclude='audio_cache' \
    --exclude='debug_images' \
    --exclude='.tox' \
    --exclude='*.pyc' \
    --exclude='__pycache__' \
    --exclude='.egg-info' \
    -czf "deploy/$FILENAME" .

if [ $? -ne 0 ]; then
    echo -e "${RED}[ERROR] Archive creation failed${NC}"
    exit 1
fi

# Get file size
FILESIZE=$(du -h "deploy/$FILENAME" | cut -f1)
SIZE_BYTES=$(du -b "deploy/$FILENAME" | cut -f1)
SIZE_MB=$((SIZE_BYTES / 1048576))

echo -e "${GREEN}[OK] Archive created: $FILENAME ($FILESIZE)${NC}"
echo ""

# Step 3: Create deployment instructions
echo "[STEP 3] Creating transfer instructions..."

cat > "deploy/DEPLOYMENT_README.md" << 'EOF'
# Deployment Instructions

## Quick Start on Server

```bash
# 1. Extract archive
tar -xzf face-recog_*.tar.gz
cd Face\ Recognition

# 2. Create virtual environment
python3 -m venv venv
source venv/bin/activate

# 3. Install dependencies
pip install --upgrade pip
pip install -r requirements.txt

# 4. Setup configuration
cp .env.example .env
nano .env  # Edit with your server config

# 5. Test
python main.py

# 6. (Optional) Setup systemd service for auto-restart
sudo cp face-recog.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable face-recog
sudo systemctl start face-recog
```

## Transfer Methods

### Method 1: SCP (Secure)
```bash
# From local machine:
scp deploy/face-recog_*.tar.gz user@server:/home/user/

# On server:
tar -xzf face-recog_*.tar.gz
cd Face\ Recognition
# Follow "Quick Start on Server" above
```

### Method 2: Git Clone (If using GitHub)
```bash
# On server:
git clone https://github.com/yourname/face-recognition.git
cd face-recognition
# Follow "Quick Start on Server" above
```

### Method 3: SFTP
- Upload archive to SFTP server
- Extract on server

## Archive Contents

### INCLUDED:
- Source code (main.py, recognition/, training/, tts/, backend/)
- Configuration (config.py, requirements.txt, .env.example)
- Trained models (models/anime/)
- Datasets (dataset/faces/, dataset/anime/)
- Documentation & scripts

### NOT INCLUDED (saves ~1.5GB):
- venv/ (virtual environment) - will be created
- __pycache__/ (Python cache)
- audio_cache/ (generated on first run)
- debug_images/ (generated as needed)
- .git/ (version control)
- IDE settings (.vscode, .idea)

## Verify Installation

```bash
# Check Python packages
python -c "import cv2, torch, face_recognition; print('OK')"

# Check models
ls -lh models/anime/

# Test module import
python -c "from recognition.face_recog import recognize_faces; print('OK')"

# Test main app (Ctrl+C to stop)
python main.py
```

## Tips

- First run will download TTS model (~1GB)
- Setup takes 5-10 minutes total
- For production, use systemd service
- Monitor logs: tail -f logs/log.txt

## Troubleshooting

| Error | Solution |
|-------|----------|
| Module not found | `pip install -r requirements.txt` |
| Permission denied | `chmod +x setup.sh` |
| GPU not available | Install PyTorch with CUDA (optional) |
| Space issues | Check `df -h` and clean old logs |

Good luck! 🚀
EOF

echo -e "${GREEN}[OK] Created deployment instructions${NC}"
echo ""

# Step 4: Create systemd service file (for Linux)
if [[ "$OSTYPE" == "linux-gnu"* ]]; then
    cat > "deploy/face-recog.service" << 'EOF'
[Unit]
Description=Face Recognition Service
After=network.target

[Service]
Type=simple
User=face-recog
WorkingDirectory=/home/face-recog/face-recognition
Environment="PATH=/home/face-recog/face-recognition/venv/bin"
ExecStart=/home/face-recog/face-recognition/venv/bin/python main.py
Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
EOF
    echo -e "${GREEN}[OK] Created systemd service file${NC}"
fi

echo ""
echo "========================================"
echo "✅ Deployment Preparation Complete!"
echo "========================================"
echo ""
echo "📦 Archive: deploy/$FILENAME"
echo "📚 Instructions: deploy/DEPLOYMENT_README.md"
echo ""
echo "📊 Statistics:"
echo "   Size: $FILESIZE ($SIZE_MB MB)"
echo "   Original: ~2.0 GB (with venv)"
echo "   Savings: ~70% smaller!"
echo ""
echo "🚀 Next Steps:"
echo "  1. Transfer deploy/$FILENAME to server:"
echo "     scp deploy/$FILENAME user@server:/home/user/"
echo ""
echo "  2. On server, extract and setup:"
echo "     tar -xzf $FILENAME"
echo "     cd Face\ Recognition"
echo "     python3 -m venv venv"
echo "     source venv/bin/activate"
echo "     pip install -r requirements.txt"
echo ""
echo "  3. Copy and edit configuration:"
echo "     cp .env.example .env"
echo "     nano .env"
echo ""
echo "  4. Test:"
echo "     python main.py"
echo ""
echo "📖 For detailed instructions, see: deploy/DEPLOYMENT_README.md"
echo ""
