# 🤖 Face Recognition Project - Complete Guide

## 📋 Project Overview

**Face Recognition System** adalah aplikasi AI canggih yang dapat mendeteksi dan mengenali wajah manusia secara real-time menggunakan kamera. Sistem ini dilengkapi dengan fitur tambahan seperti prediksi karakter anime dan Text-to-Speech (TTS) untuk memberikan respons suara.

### 🎯 Fitur Utama
- ✅ **Real-time Face Detection** - Deteksi wajah dalam video stream
- ✅ **Face Recognition** - Kenali wajah dari dataset terlatih
- ✅ **Multi-Camera Support** - Dukungan multiple kamera/IP camera
- ✅ **Anime Character Prediction** - Prediksi karakter anime dari wajah
- ✅ **Text-to-Speech** - Response suara saat wajah dikenali
- ✅ **REST API** - API endpoint untuk integrasi dengan aplikasi lain
- ✅ **Performance Monitoring** - Sistem debugging dan monitoring lengkap
- ✅ **Attendance Logging** - Pencatatan kehadiran otomatis

### 🏗️ Arsitektur Sistem

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Camera Input  │───▶│ Face Detection  │───▶│ Face Recognition │
│   (IP/Webcam)   │    │   (dlib/HOG)    │    │   (face_recog)   │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│  Anime Predict  │    │   TTS Engine    │    │   Attendance     │
│   (Optional)    │    │  (pyttsx3/gTTS) │    │     Logger       │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

---

## 📁 Project Structure

```
face-recognition-project/
├── src/                          # Source code
│   ├── core/                     # Core face recognition logic
│   │   ├── __init__.py
│   │   ├── face_recog.py         # Face recognition functions
│   │   └── anime_predict.py      # Anime character prediction
│   ├── api/                      # REST API server
│   │   ├── __init__.py
│   │   ├── server.py             # Recommended Flask API server
│   │   └── legacy_app.py         # Legacy Flask API compatibility
│   ├── ui/                       # User interface & TTS
│   │   ├── __init__.py
│   │   ├── main.py               # Main application
│   │   ├── tts_engine.py         # TTS functionality
│   │   └── tts_test.py           # TTS testing
│   └── utils/                    # Utility functions
│       ├── __init__.py
│       ├── utils.py              # General utilities
│       └── train.py              # Training scripts
├── config/                       # Configuration files
│   ├── __init__.py
│   └── config.py                 # All configuration settings
├── scripts/                      # Launcher scripts
│   ├── run_server.py            # API server launcher
│   └── run_main.py               # Main app launcher
├── tests/                        # Test files
│   └── test_api.py               # API testing script
├── launcher.py                  # Interactive project launcher
├── data/                         # Data files
│   ├── dataset/                  # Training datasets
│   │   ├── faces/                # Face images for recognition
│   │   └── anime/                # Anime character images
│   └── audio_cache/              # Cached audio files
├── models/                       # Trained models
│   ├── anime/                    # Anime prediction model
│   └── object/                   # Object detection models
├── logs/                         # Log files
│   ├── debug.log                 # Debug logs
│   └── log.txt                   # Attendance logs
├── temp/                         # Temporary files
├── debug_images/                 # Debug image outputs
├── docs_archive/                 # Archived documentation
├── requirements.txt              # Python dependencies
├── venv/                         # Virtual environment
└── PROJECT_GUIDE.md             # This guide
```

---

## 🚀 Quick Start

### Persiapan Environment

1. **Clone Repository**
   ```bash
   git clone <repository-url>
   cd face-recognition-project
   ```

2. **Setup Virtual Environment**
   ```bash
   python -m venv venv
   # Windows
   venv\Scripts\activate
   # Linux/Mac
   source venv/bin/activate
   ```

3. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Prepare Dataset**
   - Letakkan gambar wajah di `data/dataset/faces/`
   - Nama file akan digunakan sebagai label (contoh: `john_doe.jpg`)

### Menjalankan Aplikasi

#### Mode API Server (untuk integrasi)
```bash
python scripts/run_server.py
```
Server akan berjalan di `http://localhost:5000`

#### Mode Desktop Application (dengan UI)
```bash
python scripts/run_main.py
```
Aplikasi akan membuka window kamera dan mendeteksi wajah secara real-time.

#### Mode Peluncur Tunggal
```bash
python launcher.py
```
Launcher akan menampilkan pilihan interaktif:
1) server       - Jalankan Flask API server utama
2) main         - Jalankan aplikasi utama (kamera UI)
3) test         - Jalankan script pengujian API
4) legacy-api   - Jalankan legacy Flask API kompatibilitas (gunakan hanya jika diperlukan)
   - `src/api/server.py` adalah server utama yang lebih lengkap dan direkomendasikan
5) preload-tts  - Buat file WAV TTS sebelum startup agar `main.py` lebih cepat
6) clear-cache  - Bersihkan cache audio, debug images, dan temp files
7) info         - Tampilkan daftar perintah

> Launcher ini membuat eksekusi lebih mudah tanpa perlu berpindah folder.

#### TTS Preload Best Practice
Jika Anda ingin menghindari delay saat membuka `main.py`, jalankan sekali:
```bash
python launcher.py preload-tts
```
File WAV akan dibuat di `data/audio_cache/`.

Setelah preload selesai, `main.py` akan memakai cache yang sudah ada tanpa membuat suara ulang saat startup.

Jika cache tidak tersedia, kode TTS akan tetap membuat suara saat pertama kali dibutuhkan, tapi itu akan terjadi secara on-demand saat `speak()` dipanggil.

#### Testing API
```bash
python tests/test_api.py
```

---

## ⚙️ Konfigurasi

### File Konfigurasi Utama (`config/config.py`)

#### Main Application Config
```python
MAIN_CONFIG = {
    'sources': [
        0,  # Webcam default
        "http://192.168.1.7:8080/video?dummy=param.mjpg"  # IP Camera
    ],
    'MAX_NAMED_FACES': 15,      # Max faces to track
    'COOLDOWN': 300,            # Greeting cooldown (seconds)
    'SPEAK_DELAY': 2,           # Delay between speeches
    'DISAPPEAR_TIME': 300,      # Face disappear timeout
    'log_path': 'logs/log.txt'  # Attendance log path
}
```

#### Debug & Performance Config
```python
DEBUG_CONFIG = {
    'log_level': 'INFO',        # DEBUG, INFO, WARNING, ERROR
    'log_file': 'logs/debug.log',
    'enable_performance_timing': True,
    'enable_cpu_monitoring': True,
    'performance_thresholds': {
        'decode_time': 0.1,
        'detection_time': 0.5,
        'encoding_time': 0.8,
        'compare_time': 0.1,
        'total_time': 1.0
    }
}
```

#### TTS Configuration
```python
TTS_CONFIG = {
    'mode': 'auto',  # 'gtts', 'pyttsx3', 'none', 'auto'
    'lang': 'id'     # Language for gTTS
}
```

---

## 🔧 Development Workflow

### 1. Setup Development Environment
```bash
# Install development dependencies
pip install -r requirements-dev.txt

# Setup pre-commit hooks
pre-commit install
```

### 2. Running Tests
```bash
# Run all tests
python -m pytest tests/

# Run specific test
python tests/test_api.py

# Run with coverage
python -m pytest --cov=src tests/
```

### 3. Code Quality
```bash
# Format code
black src/ config/ scripts/ tests/

# Lint code
flake8 src/ config/ scripts/ tests/

# Type checking
mypy src/
```

### 4. Performance Profiling
```bash
# Run with profiling
python -m cProfile scripts/run_server.py

# Memory profiling
python -m memory_profiler scripts/run_main.py
```

---

## 📊 API Documentation

### Endpoints

#### `GET /`
**Health Check**
- **Response**: `"Face Recognition API Running"`

#### `POST /detect`
**Face Detection & Recognition**
- **Input**: `image` (multipart/form-data)
- **Response**:
```json
{
  "status": "success",
  "faces": [
    {
      "name": "JOHN_DOE",
      "box": {
        "x1": 100, "y1": 50,
        "x2": 200, "y2": 150
      }
    }
  ],
  "performance": {
    "total_time": 0.456,
    "faces_detected": 1
  }
}
```

### Testing API
```python
import requests

# Test with image file
with open('test_image.jpg', 'rb') as f:
    response = requests.post('http://localhost:5000/detect',
                           files={'image': f})
    print(response.json())
```

---

## 🎯 Performance Optimization

### Current Optimizations
- ✅ **Frame Rate Limiting** - Process every 3rd frame
- ✅ **Face Count Limiting** - Max 3 faces per frame
- ✅ **Image Resizing** - 40% of original size
- ✅ **Model Selection** - HOG model for CPU efficiency
- ✅ **Caching** - Audio cache for TTS responses

### Performance Targets
- **Detection**: < 0.2s per frame
- **Recognition**: < 0.3s per face
- **Total**: < 0.5s end-to-end
- **CPU Usage**: < 50% average

### Monitoring Performance
```bash
# View real-time logs
tail -f logs/debug.log

# Monitor system resources
python -c "import psutil; print(f'CPU: {psutil.cpu_percent()}%')"
```

---

## 🛠️ Troubleshooting

### Common Issues

#### 1. No Faces Detected
```
WARNING: [DETECTION] No faces detected - check camera/lighting
```
**Solutions**:
- Check camera connection
- Improve lighting conditions
- Adjust camera angle
- Verify image quality

#### 2. High CPU Usage
```
INFO: [SYSTEM] CPU: 95.2%
```
**Solutions**:
- Increase `FRAME_SKIP` in main.py
- Reduce `MAX_FACES_PER_FRAME`
- Use smaller resize factor
- Consider GPU acceleration

#### 3. Memory Issues
```
WARNING: Memory usage high: 85%
```
**Solutions**:
- Clear audio cache periodically
- Reduce face tracking limits
- Monitor for memory leaks

#### 4. TTS Not Working
```
ERROR: TTS Engine failed
```
**Solutions**:
- Install system TTS engines
- Check audio device
- Use alternative TTS mode
- Verify audio permissions

### Debug Mode
```python
# Enable debug logging
DEBUG_CONFIG['log_level'] = 'DEBUG'

# Run with verbose output
python scripts/run_server.py --debug
```

---

## 📈 Implementation Phases

### Phase 1: Core Setup (Week 1)
- [x] Project structure setup
- [x] Basic face detection
- [x] Dataset preparation
- [x] Simple recognition

### Phase 2: Feature Development (Week 2)
- [x] Multi-camera support
- [x] REST API development
- [x] TTS integration
- [x] Anime prediction

### Phase 3: Optimization (Week 3)
- [x] Performance monitoring
- [x] Frame rate optimization
- [x] Memory management
- [x] Error handling

### Phase 4: Production Ready (Week 4)
- [x] Comprehensive logging
- [x] Testing suite
- [x] Documentation
- [x] Deployment scripts

---

## 🔄 CI/CD Pipeline

### Automated Testing
```yaml
# .github/workflows/ci.yml
name: CI
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Set up Python
        uses: actions/setup-python@v2
        with:
          python-version: '3.8'
      - name: Install dependencies
        run: pip install -r requirements.txt
      - name: Run tests
        run: python -m pytest tests/
```

### Code Quality
```yaml
# .github/workflows/lint.yml
name: Lint
on: [push, pull_request]
jobs:
  lint:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Black formatting
        run: black --check src/
      - name: Flake8 linting
        run: flake8 src/
```

---

## 📦 Deployment

### Docker Deployment
```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 5000

CMD ["python", "scripts/run_server.py"]
```

### Systemd Service
```ini
# /etc/systemd/system/face-recognition.service
[Unit]
Description=Face Recognition Service
After=network.target

[Service]
Type=simple
User=face-recognition
WorkingDirectory=/opt/face-recognition
ExecStart=/opt/face-recognition/venv/bin/python scripts/run_server.py
Restart=always

[Install]
WantedBy=multi-user.target
```

---

## 🤝 Contributing

### Code Standards
- Follow PEP 8 style guide
- Use type hints for function parameters
- Write comprehensive docstrings
- Add unit tests for new features

### Pull Request Process
1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

### Commit Message Format
```
type(scope): description

[optional body]

[optional footer]
```

Types: `feat`, `fix`, `docs`, `style`, `refactor`, `test`, `chore`

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 📞 Support

### Documentation
- [API Documentation](docs/api.md)
- [Setup Guide](docs/setup.md)
- [Troubleshooting](docs/troubleshooting.md)

### Community
- **Issues**: [GitHub Issues](https://github.com/your-repo/issues)
- **Discussions**: [GitHub Discussions](https://github.com/your-repo/discussions)
- **Wiki**: [Project Wiki](https://github.com/your-repo/wiki)

### Contact
- **Email**: your-email@example.com
- **Discord**: [Join our server](https://discord.gg/your-server)

---

## 🎉 Acknowledgments

- **face_recognition** library by Adam Geitgey
- **dlib** library for computer vision
- **Flask** for API framework
- **OpenCV** for image processing

---

*Last updated: April 2026*
*Version: 1.0.0*