# 🔍 Face Recognition + Anime Prediction

![Python](https://img.shields.io/badge/Python-3.8+-blue)
![License](https://img.shields.io/badge/License-MIT-green)

Aplikasi **real-time face recognition** dengan kemampuan memprediksi karakter anime. Dilengkapi dengan TTS (Text-to-Speech), multi-camera support, dan REST API.

---

## ✨ Features

- 🎯 **Real-time Face Recognition** - Deteksi dan kenali wajah dari webcam atau IP camera
- 🗣️ **Text-to-Speech** - Sapa orang dengan suara yang natural menggunakan XTTS v2
- 🎨 **Anime Character Prediction** - Prediksi karakter anime untuk wajah yang tidak dikenal
- 📷 **Multi-Camera Support** - Support webcam lokal + IP camera streaming
- 📋 **Attendance Logging** - Catat setiap pengenalan ke file log
- 🔌 **REST API** - API untuk integrasi dengan sistem lain
- ⚡ **GPU Support** - Accelerated processing dengan NVIDIA GPU

---

## 📁 Project Structure

```
Face Recognition/
├── main.py                    ⭐ Aplikasi utama (real-time detection)
├── app.py                     REST API Flask
├── config.py                  Konfigurasi terpusat
│
├── recognition/
│   ├── face_recog.py         Core face recognition engine
│   └── anime_predict.py      Anime character prediction model
│
├── training/
│   ├── train.py              Training script untuk anime model
│   └── utils.py              Helper functions
│
├── tts/
│   ├── tts_engine.py         XTTS v2 TTS engine with caching
│   └── tts_test.py           Testing script
│
├── backend/
│   └── server.py             Production Flask API server
│
├── dataset/
│   ├── faces/                Known faces untuk recognition
│   └── anime/                Anime dataset untuk training
│
├── models/
│   └── anime/                Trained CNN models
│
├── logs/
│   └── log.txt               Attendance logs
│
├── requirements.txt          ✅ Core dependencies
├── requirements-optional.txt Optional dependencies
├── SETUP.md                  Panduan setup lengkap
├── README.md                 File ini
├── setup.bat                 Quick setup untuk Windows
└── setup.sh                  Quick setup untuk Linux/macOS
```

---

## 🚀 Quick Start

### Windows Users
```bash
# Double-click setup.bat
# Ikuti instruksi di terminal
# Selesai!
```

### Linux/macOS Users
```bash
chmod +x setup.sh
./setup.sh
```

### Manual Setup
```bash
# 1. Create virtual environment
python -m venv venv

# 2. Activate (Windows: venv\Scripts\activate, Linux/Mac: source venv/bin/activate)
venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Prepare dataset
# Put face photos in dataset/faces/
# Filename = person name (e.g., john.jpg → recognized as "JOHN")

# 5. Run!
python main.py
```

---

## 📖 Detailed Setup Guide

Lihat [SETUP.md](SETUP.md) untuk panduan setup lengkap dengan troubleshooting.

---

## 📦 Dependencies

### Core
- `opencv-python` - Computer vision
- `face-recognition` - Face detection & recognition
- `torch` + `torchvision` - Deep learning
- `TTS` (Coqui) - Text-to-speech
- `flask` - REST API
- `numpy` + `pillow` - Data processing

### Optional
- `gtts` + `pygame` - Google Text-to-Speech
- `pyttsx3` - Offline TTS
- `jupyter` - Development

Lihat `requirements.txt` dan `requirements-optional.txt` untuk detail lengkap.

---

## 🎯 Usage

### Run Main Application
```bash
python main.py
```
Live detection dari kamera ke monitor real-time dengan suara.

**Controls:**
- `q` - Quit
- `Space` - Pause/Resume

### Train Anime Model (Optional)
```bash
python training/train.py
```
Memerlukan dataset anime di `dataset/anime/`

### Start REST API Server (Optional)
```bash
python backend/server.py
```
API available di `http://localhost:5000`

**Endpoints:**
- `GET /` - Test server
- `POST /detect` - Upload gambar untuk deteksi

---

## ⚙️ Configuration

Edit `config.py` untuk customize:

```python
MAIN_CONFIG = {
    'sources': [0, "http://192.168.1.7:8080/video?dummy=param.mjpg"],
    'MAX_NAMED_FACES': 15,      # Jumlah wajah yang akan disapa
    'COOLDOWN': 300,            # Cooldown sebelum sapa ulang (detik)
    'SPEAK_DELAY': 2,           # Delay antar suara (detik)
    'DISAPPEAR_TIME': 300,      # Reset setelah tidak terdeteksi
}

TTS_CONFIG = {
    'mode': 'auto',             # 'gtts', 'pyttsx3', 'none', 'auto'
    'lang': 'id',              # Bahasa
}
```

---

## 📝 Dataset Preparation

### Known Faces Recognition
```
dataset/faces/
├── john.jpg         → Recognized as "JOHN"
├── jane.jpg         → Recognized as "JANE"
├── alice.jpg        → Recognized as "ALICE"
└── bob.jpg          → Recognized as "BOB"
```

Setiap file = 1 orang, filename = nama yang akan dikenali.

### Anime Character Training (Optional)
```
dataset/anime/
├── ayame/           → Folder karakter Ayame
│   ├── img1.jpg
│   ├── img2.jpg
│   └── ...
└── hiura/           → Folder karakter Hiura
    ├── img1.jpg
    └── ...
```

---

## 🔧 Troubleshooting

### Camera not detected?
```bash
python -c "import cv2; cap = cv2.VideoCapture(0); print('OK' if cap.isOpened() else 'ERROR')"
```

### TTS not working?
- Install: `pip install -r requirements-optional.txt`
- Linux: `sudo apt-get install libsndfile1 libportaudio2`

### Slow performance?
- Reduce `MAX_NAMED_FACES` di config.py
- Install PyTorch with GPU: `pip install torch --index-url https://download.pytorch.org/whl/cu118`

### Module not found errors?
```bash
pip install -r requirements.txt
```

Lihat [SETUP.md](SETUP.md) untuk troubleshooting lengkap.

---

## 📊 Performance

| Component | Time | Device |
|-----------|------|--------|
| Face Detection | ~50ms | CPU |
| Face Recognition | ~100ms | CPU |
| Anime Prediction | ~200ms | CPU |
| TTS Generation | Cached | 1st: ~5s, 2nd+: instant |

*Dengan GPU, detection/prediction akan lebih cepat 3-5x*

---

## 🎓 Architecture

### Face Recognition Pipeline
```
Frame Input
    ↓
Resize (0.4 scale for speed)
    ↓
Face Detection (dlib)
    ↓
Face Encoding (128-d vector)
    ↓
Compare with Known Faces
    ↓
Output: Name + Confidence
```

### Anime Prediction Model
```
Input Face (224×224)
    ↓
CNN Feature Extraction (Conv layers)
    ↓
Adaptive Pooling
    ↓
Classification (Fully Connected)
    ↓
Output: Character + Confidence
```

---

## 🤝 Contributing

Feature requests dan bug reports: silakan buat issue!

---

## 📄 License

MIT License - Bebas digunakan untuk keperluan komersial maupun non-komersial.

---

## 🎉 Getting Started

1. **Setup**: Jalankan `setup.bat` (Windows) atau `./setup.sh` (Linux/Mac)
2. **Dataset**: Taruh foto di `dataset/faces/`
3. **Run**: `python main.py`
4. **Customize**: Edit `config.py` sesuai kebutuhan

---

## 📞 Support

- Lihat [SETUP.md](SETUP.md) untuk install guide lengkap
- Check `logs/log.txt` untuk debug information
- Review comments di source code untuk penjelasan teknis

---

**Happy Face Recognition! 🎉**

Made with ❤️ for face recognition enthusiasts.
