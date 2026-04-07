# ============================================
# DEPLOYMENT GUIDE - Production Server Setup
# Face Recognition Project
# ============================================

## 🚨 JANGAN DIPINDAHKAN (Hemat 3-5 GB!)

```
❌ venv/                    (~1-2 GB) - Virtual environment
❌ __pycache__/             (~100 MB) - Python cache
❌ *.egg-info/              (~50 MB)  - Package info
❌ .pytest_cache/           (~10 MB)  - Test cache
❌ audio_cache/             ~(var)    - Dapat di-regenerate
❌ debug_images/            ~(var)    - Debug files saja
❌ logs/ (optional)         ~(var)    - Besar kalau sudah lama
❌ .vscode/                 (~1 MB)   - IDE settings
❌ .idea/                   (~1 MB)   - IDE settings
```

**💾 Hemat hingga 5+ GB dengan tidak memindahkan ini!**

---

## ✅ WAJIB DIPINDAHKAN

```
✅ Source Code:
   ├── main.py
   ├── app.py
   ├── config.py
   ├── recognition/         (face_recog.py, anime_predict.py)
   ├── training/            (train.py, utils.py)
   ├── tts/                 (tts_engine.py, tts_test.py)
   └── backend/             (server.py)

✅ Configuration:
   ├── requirements.txt     ⭐ PALING PENTING
   ├── requirements-optional.txt
   ├── config.py           (customize di server)
   ├── .env.example        (rename ke .env di server)
   └── .gitignore

✅ Models:
   ├── models/anime/
   │   ├── anime_model.pth    (trained model)
   │   └── class_names.txt
   └── models/object/         (jika ada)

✅ Dataset:
   └── dataset/
       ├── faces/            (wajah yang akan dikenali)
       └── anime/            (jika perlu training)

✅ Documentation:
   ├── README.md
   ├── SETUP.md
   ├── QUICK_REFERENCE.md
   └── DOCUMENTATION_MANIFEST.md

✅ Setup Scripts:
   ├── setup.bat
   ├── setup.sh
   └── DEPLOYMENT.md (file ini)
```

---

## 🚀 STRATEGI DEPLOYMENT (Pilih Salah Satu)

### STRATEGI 1️⃣: Git Clone (RECOMMENDED untuk production)

**Keuntungan:**
- ✅ Paling cepat & aman
- ✅ Version control terintegrasi
- ✅ Mudah update kode
- ✅ .gitignore otomatis exclude file besar

**Langkah:**

```bash
# Local Machine:
1. git init
2. git add .
3. git commit -m "Initial commit"
4. git remote add origin <your-repo-url>
5. git push -u origin main

# Server:
1. git clone <your-repo-url>
2. cd Face-Recognition
3. python -m venv venv
4. source venv/bin/activate    (Linux/Mac)
   # atau venv\Scripts\activate (Windows)
5. pip install -r requirements.txt
6. cp .env.example .env
7. # Edit .env dengan konfigurasi server
8. python main.py
```

**Size:** ~20-50 MB saja (tanpa venv & cache)!

---

### STRATEGI 2️⃣: Compressed Archive (.zip/.tar.gz)

**Untuk kasus tanpa Git/Github:**

```bash
# LOCAL MACHINE - Buat Archive

# Windows (PowerShell):
$exclude = @('venv', '__pycache__', '.pytest_cache', 
             'audio_cache', 'debug_images', '.vscode', '.idea',
             'logs', '*.pyc', '.egg-info')
7z a -xr!venv -xr!__pycache__ -xr!.pytest_cache face-recog.zip *

# Linux/Mac (Bash):
tar --exclude='venv' \
    --exclude='__pycache__' \
    --exclude='.pytest_cache' \
    --exclude='audio_cache' \
    --exclude='debug_images' \
    --exclude='.vscode' \
    --exclude='.idea' \
    --exclude='*.pyc' \
    -czf face-recog.tar.gz .

# Server - Extract & Setup:
tar -xzf face-recog.tar.gz
cd Face-Recognition
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Edit config
python main.py
```

**Size:** ~30-70 MB

---

### STRATEGI 3️⃣: Manual Copy (Untuk FTP/SCP)

```bash
# LOCAL - Copy hanya file penting

# Windows PowerShell:
$files = @('main.py', 'app.py', 'config.py', 'requirements.txt', 
           'requirements-optional.txt', '.env.example')
$folders = @('recognition', 'training', 'tts', 'backend', 
             'models', 'dataset')

foreach ($f in $files) { Copy-Item $f -Destination "C:\temp\deploy\" }
foreach ($d in $folders) { Copy-Item -Path $d -Destination "C:\temp\deploy\$d" -Recurse }

# Linux/Mac Bash:
mkdir -p ~/deploy/Face-Recognition
cp main.py app.py config.py requirements*.txt .env.example ~/deploy/
cp -r recognition training tts backend models dataset ~/deploy/

# Server - Setup:
scp -r ~/deploy/* user@server:/home/user/face-recog/
# atau via FTP upload folder ~/deploy
```

---

## 🔄 WORKFLOW DEPLOYMENT TERBAIK

### Step 1: Prepare Local Machine
```bash
# Pastikan sudah clean
rm -r venv
rm -r __pycache__ 
rm -r .pytest_cache
rm -r audio_cache
rm -r debug_images
rm logs/log.txt        # optional, tapi besar kalau lama
```

### Step 2: Commit ke Git (Recommended)
```bash
git init
git add .
git commit -m "Initial commit - Face Recognition"
git remote add origin https://github.com/yourname/face-recognition.git
git push -u origin main
```

### Step 3: Di Server - Clone & Setup
```bash
# SSH ke server
ssh user@your-server.com

# Clone repository
git clone https://github.com/yourname/face-recognition.git face-recog
cd face-recog

# Setup environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install --upgrade pip
pip install -r requirements.txt

# Configure for server
cp .env.example .env
nano .env    # Edit konfigurasi server

# Copy/update large files jika perlu (models, dataset)
# scp local_file user@server:/path/to/destination
```

### Step 4: Run & Monitor
```bash
# Test run
python main.py

# Or run dengan systemd (production):
# Buat file /etc/systemd/system/face-recog.service
```

---

## 📊 SIZE COMPARISON

```
Total Project Size Breakdown:
─────────────────────────────────────

❌ WITH Virtual Environment:
   venv/                     ~1.5 GB
   models/anime/             ~500 MB
   source code               ~5 MB
   ─────────────────────────────────
   TOTAL:                    ~2.0 GB

✅ FOR DEPLOYMENT (Git):
   source code               ~5 MB
   models/anime/             ~500 MB
   dataset/faces/            ~50 MB (your photos)
   ─────────────────────────────────
   TOTAL:                    ~555 MB

💾 SAVINGS: 72% lebih kecil!
```

---

## 🔐 SECURITY CHECKLIST

```
SEBELUM DEPLOY KE SERVER:

☐ Remove sensitive info:
  ☐ Jika ada API keys → pindahkan ke .env
  ☐ Remove hardcoded passwords
  ☐ Check config.py tidak ada credential

☐ File permissions:
  ☐ chmod 755 untuk folders
  ☐ chmod 644 untuk files
  ☐ chmod 700 untuk .env (sensitive)

☐ Git security:
  ☐ .gitignore sudah cover .env
  ☐ Jangan push .env ke repo
  ☐ .gitignore exclude: .env, *.pem, *.key

☐ Server security:
  ☐ Use HTTPS untuk API endpoint
  ☐ Firewall rules untuk camera streams
  ☐ Regular backups
```

---

## 📋 DEPLOYMENT CHECKLIST

```
Pre-Deployment:
☐ Test local: python main.py works
☐ Commit code: git commit & push
☐ Verify .gitignore works
☐ Create .env for server configuration
☐ Test deployment script locally

Deployment:
☐ Clone/upload ke server
☐ Create venv di server
☐ pip install -r requirements.txt
☐ Copy/download models if needed
☐ Configure .env
☐ Test: python main.py

Post-Deployment:
☐ Verify face recognition works
☐ Check logs
☐ Monitor CPU/Memory
☐ Setup auto-restart (systemd/supervisor)
☐ Backup models & dataset
```

---

## 🛠️ SYSTEMD SERVICE (Production)

**Untuk auto-restart jika crash:**

```ini
# /etc/systemd/system/face-recog.service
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

[Install]
WantedBy=multi-user.target
```

**Start service:**
```bash
sudo systemctl enable face-recog
sudo systemctl start face-recog
sudo systemctl status face-recog
```

---

## 🚀 UPDATE CODE (After Deployment)

```bash
# Development machine:
git add .
git commit -m "Bugfix: xxx"
git push

# Server:
cd /home/user/face-recognition
git pull
# Service auto-restart jika menggunakan systemd
# atau manual restart
```

---

## 📦 DOCKER DEPLOYMENT (Optional)

**Untuk scaling/consistency:**

```dockerfile
# Dockerfile
FROM python:3.10-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    ffmpeg libsndfile1 libportaudio2 \
    && rm -rf /var/lib/apt/lists/*

# Copy project
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["python", "main.py"]
```

**Build & Run:**
```bash
docker build -t face-recog .
docker run -d --name face-recog \
  -v /path/to/dataset:/app/dataset \
  -v /path/to/models:/app/models \
  face-recog
```

---

## 📊 BANDWIDTH ESTIMATE

```
Initial Push (Git Clone):
├── Source code:        ~5 MB
├── Models:           ~500 MB
├── Dataset (50 photos) ~50 MB
└── Docs:              ~2 MB
─────────────────────────────
TOTAL:               ~557 MB
Time @ 10 Mbps:      ~7.5 minutes
Time @ 100 Mbps:     ~45 seconds

Update (Git Pull):
├── Code changes:      ~100 KB
├── Model update:      ~500 MB (if needed)
─────────────────────────────
TOTAL:               ~500-500 MB
Time @ 10 Mbps:      ~1-7 minutes
```

---

## 🎯 RECOMMENDED WORKFLOW

```
┌─────────────────────┐
│  Local Development  │
├─────────────────────┤
│ Code + requirements │
│ Test locally        │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│  GitHub Repository  │
├─────────────────────┤
│ Push code           │
│ .gitignore handles  │
│ large files         │
└──────────┬──────────┘
           │ git clone
           ▼
┌─────────────────────┐
│  Production Server  │
├─────────────────────┤
│ Setup venv          │
│ pip install         │
│ Configure .env      │
│ Download big files  │
│ Run systemd service │
└─────────────────────┘
```

---

## 💡 TIPS & TRICKS

### Transfer Besar Files ke Server
```bash
# Jangan transfer venv, gunakan requirements.txt

# Untuk models & dataset besar:
# Option 1: AWS S3 / Google Drive (lebih cepat)
# Option 2: rsync (incremental):
rsync -avz --exclude='venv' \
  /local/face-recog \
  user@server:/home/face-recog/

# Option 3: Parallel (untuk multiple files):
parallel -j 4 'rsync -z {} user@server:/home/face-recog/' \
  ::: dataset/faces/* models/*
```

### Monitor Bandwidth
```bash
# Linux:
iftop
nethogs
bmon

# Windows:
taskmgr (Resource Monitor)
```

### Optimize Transfer
```bash
# 1. Compress sebelum transfer:
gzip -r dataset/
tar -czf models.tar.gz models/

# 2. Remove unnecessary files:
find . -name "*.pyc" -delete
find . -name "__pycache__" -type d -exec rm -rf {} +

# 3. Use delta sync:
rsync -avz --delete --ignore-errors \
  source/ destination/
```

---

## 🔍 VERIFY DEPLOYMENT

```bash
# SSH ke server
ssh user@server

# Check installation
python -c "import cv2; import torch; import face_recognition; print('OK')"

# Test face recognition
cd ~/face-recog
python -c "from recognition.face_recog import recognize_faces; print('Recognition module loaded')"

# Check models
ls -lh models/anime/

# Test main app
python main.py &

# Monitor
ps aux | grep python
top
```

---

## 🆘 TROUBLESHOOTING

| Problem | Solution |
|---------|----------|
| **Transfer lambat** | Exclude venv (-xr!venv), use rsync |
| **models not found** | Transfer models/ folder separately |
| **Permission denied** | chmod +x on installation scripts |
| **Module not found** | pip install -r requirements.txt |
| **GPU not detected** | pip install torch with CUDA index |
| **Space penuh** | Remove audio_cache, debug_images, old logs |

---

## 📝 DEPLOYMENT SCRIPT (Automated)

**deploy.sh:**
```bash
#!/bin/bash
set -e

SERVER="user@your-server.com"
REMOTE_PATH="/home/user/face-recog"

echo "[1] Cleaning local files..."
rm -rf venv __pycache__ .pytest_cache audio_cache debug_images

echo "[2] Pushing to Git..."
git add .
git commit -m "Deploy $(date)"
git push

echo "[3] Connecting to server..."
ssh $SERVER << 'EOF'
  cd $REMOTE_PATH
  git pull
  source venv/bin/activate
  pip install -r requirements.txt
  systemctl restart face-recog
  echo "✅ Deployment complete!"
EOF

echo "✅ All done!"
```

**Run:** `bash deploy.sh`

---

## ✨ SUMMARY

| Method | Size | Speed | Security | Best For |
|--------|------|-------|----------|----------|
| **Git** | ~555 MB | ⚡⚡⚡ | ⭐⭐⭐ | Production |
| **Archive** | ~30-70 MB | ⚡⚡ | ⭐⭐ | One-time |
| **SCP/SFTP** | ~555 MB | ⚡ | ⭐⭐⭐ | Secure servers |
| **Docker** | ~1.5 GB | ⚡⚡ | ⭐⭐⭐⭐ | Scaling |

**🎯 REKOMENDASI: Git + .gitignore (Paling efisien & aman)**

---

**Happy Deployment! 🚀**
