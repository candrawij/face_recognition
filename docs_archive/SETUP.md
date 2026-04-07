# ============================================
# SETUP GUIDE - Face Recognition Project
# ============================================

## System Requirements

- **OS**: Windows 10+, Linux, atau macOS
- **Python**: 3.8+ (recommended 3.10 atau 3.11)
- **RAM**: Minimal 4GB (8GB+ recommended)
- **GPU**: Optional (NVIDIA GPU untuk faster training)

---

## Installation Steps

### 1. Install Python
Download dari https://www.python.org/downloads/
Pastikan checklist: ✅ "Add Python to PATH"

### 2. Clone/Setup Project
```bash
cd e:\Face Recognition
```

### 3. Create Virtual Environment
```bash
python -m venv venv
```

### 4. Activate Virtual Environment

**Windows:**
```bash
venv\Scripts\activate
```

**Linux/macOS:**
```bash
source venv/bin/activate
```

### 5. Upgrade pip
```bash
python -m pip install --upgrade pip
```

### 6. Install Core Dependencies
```bash
pip install -r requirements.txt
```

### 7. (Optional) Install Optional Dependencies
```bash
pip install -r requirements-optional.txt
```

### 8. (Optional) GPU Support for PyTorch
Jika punya NVIDIA GPU:
```bash
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

---

## System Dependencies

### Windows
- **ffmpeg** (untuk IP camera streams)
  ```bash
  choco install ffmpeg
  ```
  Atau download dari: https://ffmpeg.org/download.html

### Linux (Ubuntu/Debian)
```bash
sudo apt-get update
sudo apt-get install ffmpeg libsndfile1 libportaudio2
```

### macOS
```bash
brew install ffmpeg
```

---

## Folder Structure yang Diperlukan

```
dataset/
├── faces/           ← Taruh foto wajah orang yang mau dikenali
│   ├── nama1.jpg
│   ├── nama2.jpg
│   └── nama3.jpg
└── anime/           ← Dataset untuk training anime model (opsional)
    ├── character1/
    ├── character2/
    └── ...

models/
├── anime/
│   ├── anime_model.pth      (akan di-generate setelah training)
│   └── class_names.txt      (akan di-generate setelah training)

logs/                ← Akan di-create otomatis, tempat log attendance

audio_cache/         ← Akan di-create otomatis, cache TTS audio

temp/                ← File-file temporary
```

---

## Quick Start

### 1. Prepare Dataset
- Masukkan foto wajah ke folder `dataset/faces/`
- Nama file = nama orang yang akan dikenali
- Contoh: `dataset/faces/john.jpg` → akan dikenali sebagai "JOHN"

### 2. Run Real-Time Detection
```bash
python main.py
```

### 3. (Optional) Train Anime Model
```bash
python training/train.py
```

### 4. (Optional) Run REST API Server
```bash
python backend/server.py
```
Server akan running di: `http://localhost:5000`

---

## Configuration

Edit file `config.py` untuk customize:

```python
MAIN_CONFIG = {
    'sources': [
        0,                                              # Webcam utama
        "http://192.168.1.7:8080/video?dummy=param.mjpg" # IP camera
    ],
    'MAX_NAMED_FACES': 15,          # Jumlah wajah yang akan disapa
    'COOLDOWN': 300,                # Cooldown sebelum sapa ulang (detik)
    'SPEAK_DELAY': 2,               # Delay antar suara (detik)
    'DISAPPEAR_TIME': 300,          # Reset setelah tidak terdeteksi (detik)
}

TTS_CONFIG = {
    'mode': 'auto',                 # 'gtts', 'pyttsx3', 'none', 'auto'
    'lang': 'id',                   # Bahasa ('id', 'en', dll)
}
```

---

## Troubleshooting

### Error: Module "face_recognition" not found
```bash
pip install face-recognition
```

### Error: No module named "torch"
```bash
pip install torch torchvision
```

### TTS Audio tidak bisa diplay
- Install simpleaudio: `pip install simpleaudio`
- Linux: `sudo apt-get install libsndfile1 libportaudio2`

### Camera tidak terdeteksi
- Cek kamera USB sudah terplugin
- Untuk IP camera, pastikan format URL benar
- Test dengan: `python -c "import cv2; cap = cv2.VideoCapture(0); print(cap.isOpened())"`

### Model anime tidak ada
- Jalankan: `python training/train.py` untuk training
- Atau download pre-trained model (jika tersedia)

### Slow performance
- Kurangi MAX_NAMED_FACES di config.py
- Gunakan GPU (install CUDA)
- Reduce camera resolution

---

## File Structure Summary

```
Face Recognition/
├── main.py                    (main aplikasi real-time)
├── app.py                     (Flask API alternatif)
├── config.py                  (konfigurasi)
├── requirements.txt           (core dependencies)
├── requirements-optional.txt  (optional dependencies)
│
├── recognition/
│   ├── face_recog.py         (face recognition logic)
│   └── anime_predict.py      (anime character prediction)
│
├── training/
│   ├── train.py              (model training script)
│   └── utils.py              (helper functions)
│
├── tts/
│   ├── tts_engine.py         (TTS engine)
│   └── tts_test.py           (TTS testing)
│
├── backend/
│   └── server.py             (REST API server)
│
├── dataset/
│   ├── faces/                (known faces untuk recognition)
│   └── anime/                (anime dataset untuk training)
│
├── models/
│   └── anime/                (trained models)
│
├── logs/
│   └── log.txt               (attendance logs)
│
├── audio_cache/              (cached TTS audio)
├── debug_images/             (debug screenshots)
└── temp/                      (temporary files)
```

---

## Commands Reference

```bash
# Activate environment
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run main app
python main.py

# Train anime model
python training/train.py

# Run REST API
python backend/server.py

# Check installed packages
pip list

# Export current environment
pip freeze > requirements.txt

# Deactivate environment
deactivate
```

---

## Next Steps

1. ✅ Setup virtual environment
2. ✅ Install dependencies
3. 📁 Prepare dataset (masukkan foto ke `dataset/faces/`)
4. ▶️  Run `python main.py`
5. 🎉 Start detecting faces!

---

**Happy Face Recognition! 🎉**
