# 🚀 DEPLOYMENT QUICK START (5 menit)

## Tujuan
Mentransfer project ke server dengan **CEPAT AMAN EFISIEN** tanpa venv & cache yang besar.

---

## ⚡ INSTANT DEPLOYMENT (Recommended)

### **Option 1: Git Clone (TERCEPAT & TERAMAN)**

#### Local Machine:
```bash
# 1. Prepare & commit
git init
git add .
git commit -m "Face Recognition Project"
git remote add origin https://github.com/yourusername/face-recog.git
git push -u origin main
```

#### Server:
```bash
# 1. Clone (hanya ~50 MB!)
git clone https://github.com/yourusername/face-recog.git face-recog
cd face-recog

# 2. Setup venv (2 menit)
python3 -m venv venv
source venv/bin/activate

# 3. Install (3 menit)
pip install -r requirements.txt

# 4. Configure
cp .env.example .env
nano .env  # Edit konfigurasi server

# 5. Run!
python main.py
```

**TOTAL TIME: ~5-10 menit | SIZE: ~50 MB**

---

### **Option 2: Use Deployment Script (Otomatis)**

#### Local Machine:

**Windows:**
```cmd
prepare_deployment.bat
```
Akan generate: `deploy\face-recog_*.7z` (~50 MB)

**Linux/macOS:**
```bash
chmod +x prepare_deployment.sh
./prepare_deployment.sh
```
Akan generate: `deploy/face-recog_*.tar.gz` (~50 MB)

#### Transfer & Setup:
```bash
# Copy ke server
scp deploy/face-recog_*.tar.gz user@server:/home/user/

# Di server:
tar -xzf face-recog_*.tar.gz
cd Face\ Recognition
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
python main.py
```

---

## 📊 SIZE COMPARISON

```
❌ Jika transfer venv:         ~1.5-2 GB (memakan waktu 20-30 menit)
✅ Hanya transfer code:        ~50-100 MB (1-2 menit)
✅ Hemat 95% bandwidth!
```

---

## 🎯 RECOMMENDED WORKFLOW

### STEP 1: Prepare Locally
```bash
# Delete venv & cache (local machine)
rm -r venv __pycache__ audio_cache debug_images .pytest_cache

# Windows: just delete folder via explorer
# Linux/Mac: run prepare_deployment.sh
```

### STEP 2: Upload (Choice 1 of 3)

**A) Via Git (BEST):**
```bash
git push origin main
# Server: git clone
```

**B) Via SCP (Quick):**
```bash
scp -r . user@server:/home/user/face-recog/
```

**C) Via FTP (GUI):**
- Use FileZilla/WinSCP
- Upload all files except `venv/` folder

### STEP 3: Setup di Server
```bash
# Activate existing deployment
cd face-recog

# Create venv
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Configure
cp .env.example .env
nano .env

# Run
python main.py
```

---

## 💡 WHAT NOT TO TRANSFER

| Folder/File | Size | Action |
|---|---|---|
| venv/ | ~1.5 GB | ❌ DELETE locally, recreate on server |
| __pycache__/ | ~100 MB | ❌ Auto-removed by .gitignore |
| .pytest_cache/ | ~10 MB | ❌ Auto-removed by .gitignore |
| audio_cache/ | ~var | ❌ Generated on first run |
| debug_images/ | ~var | ❌ Only for debugging |
| logs/log.txt | ~var | ⚠️ Optional, old logs can be deleted |
| .vscode/, .idea/ | ~1 MB | ❌ IDE only, remove for cleaner deploy |

---

## 🔐 SECURITY CHECKLIST

```
Before Uploading:

☐ Remove .env (never commit!)
☐ .env.example has NO sensitive data
☐ Check config.py - no hardcoded API keys
☐ .gitignore properly configured
☐ No personal credentials in code
```

---

## 🚀 FASTEST METHOD (Copy-Paste)

### Local Machine (Windows CMD):
```batch
REM Delete unnecessary files
rmdir /s /q venv
for /d /r . %%d in (__pycache__) do rmdir /s /q "%%d"
rmdir /s /q .pytest_cache audio_cache debug_images

REM Commit & push to GitHub
git add .
git commit -m "Deploy"
git push
```

### Server (Linux/macOS):
```bash
# Clone (3 seconds)
git clone https://github.com/yourname/face-recog.git
cd face-recog

# Setup (3 minutes)
python3 -m venv venv && source venv/bin/activate && pip install -r requirements.txt

# Done! (3 seconds)
python main.py
```

**⏱️ TOTAL: ~3 MINUTES**

---

## ✅ VERIFICATION CHECKLIST

```bash
# Di server, verify sebelum run:

python -c "import cv2; print('✓ OpenCV')"
python -c "import face_recognition; print('✓ face_recognition')"
python -c "import torch; print('✓ PyTorch')"

ls -lh models/anime/anime_model.pth
ls dataset/faces/

# Test aplikasi:
python main.py
# Tekan CTRL+C setelah 5 detik untuk stop
```

---

## 🎯 TL;DR (Too Long; Didn't Read)

**Fastest Way:**
```bash
# Local
rm -rf venv __pycache__ audio_cache debug_images
git push

# Server  
git clone <url>
cd face-recog
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
python main.py
```

**That's it! 🎉**

---

## 📱 COMMON QUESTIONS

**Q: Berapa lama transfer?**
A: ~2-5 menit (tergantung kecepatan internet & ukuran dataset)

**Q: Apa yang perlu di-customize di server?**
A: Edit `.env` dengan IP camera, TTS language, dll (lihat .env.example)

**Q: Bagaimana update code kedepannya?**
A: 
```bash
git pull     # on server
systemctl restart face-recog  # if using systemd
```

**Q: Bisa pakai Docker?**
A: Ya, tapi lebih kompleks. Git method lebih simple untuk project ini.

**Q: Bagaimana kalau server Windows?**
A: Sama aja, ganti `bash` dengan `cmd`. Lihat prepare_deployment.bat

---

## 🔗 REFERENCE DOCS

- **Detailed Guide**: [DEPLOYMENT.md](DEPLOYMENT.md)
- **Quick Command Reference**: [QUICK_REFERENCE.md](QUICK_REFERENCE.md)
- **Setup Guide**: [SETUP.md](SETUP.md)

---

**DEPLOY NOW! 🚀**
