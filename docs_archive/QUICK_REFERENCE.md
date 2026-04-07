# ============================================
# QUICK REFERENCE CARD
# Face Recognition Project Cheat Sheet
# ============================================

## VIRTUAL ENVIRONMENT

### Create venv
```bash
python -m venv venv
```

### Activate venv
```bash
# Windows
venv\Scripts\activate

# Linux/macOS
source venv/bin/activate
```

### Deactivate venv
```bash
deactivate
```

---

## INSTALLATION

### Initial Setup (Automatic)
```bash
# Windows
setup.bat

# Linux/macOS
chmod +x setup.sh
./setup.sh
```

### Install Core Dependencies
```bash
pip install -r requirements.txt
```

### Install Optional Dependencies
```bash
pip install -r requirements-optional.txt
```

### Install GPU Support
```bash
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118
```

### Update Single Package
```bash
pip install --upgrade opencv-python
```

### List Installed Packages
```bash
pip list
# Or with versions
pip freeze
```

### Check Specific Package
```bash
pip show face-recognition
```

---

## RUNNING APPLICATIONS

### Main Real-Time Detection
```bash
python main.py
```

### REST API Server
```bash
python backend/server.py
# Runs on http://localhost:5000
```

### Train Anime Model
```bash
python training/train.py
```

### Test TTS Engine
```bash
python tts/tts_test.py
```

---

## QUICK DIAGNOSTICS

### Check Python Version
```bash
python --version
```

### Check venv Active
```bash
# In venv, should show venv path
where python
# or
which python
```

### Test OpenCV
```bash
python -c "import cv2; print(cv2.__version__)"
```

### Test Face Recognition
```bash
python -c "import face_recognition; print('OK')"
```

### Test PyTorch
```bash
python -c "import torch; print(torch.__version__); print(torch.cuda.is_available())"
```

### Test Camera
```bash
python -c "import cv2; cap = cv2.VideoCapture(0); print('Camera OK' if cap.isOpened() else 'Camera ERROR')"
```

### Check Dataset
```bash
python -c "import os; print(os.listdir('dataset/faces'))"
```

---

## DATASET PREPARATION

### Add Known Face
```
1. Take clear photo of person
2. Save as: dataset/faces/[PERSON_NAME].jpg
   Example: dataset/faces/john.jpg
3. Restart python main.py
```

### Prepare Anime Dataset
```
1. Create folders: dataset/anime/[CHARACTER_NAME]/
2. Add character images to each folder
3. Run: python training/train.py
```

### Verify Dataset
```bash
# Check known faces
ls dataset/faces/
python -c "import os; print(len(os.listdir('dataset/faces')))"

# Check anime dataset
ls dataset/anime/
python -c "import os; folders = os.listdir('dataset/anime'); print([f for f in folders if os.path.isdir(f'dataset/anime/{f}')])"
```

---

## CONFIGURATION

### Edit Configuration
```bash
# Edit main settings
code config.py
```

### Common Settings to Adjust
```python
# In config.py:
MAIN_CONFIG['MAX_NAMED_FACES'] = 20      # More faces to greet
MAIN_CONFIG['COOLDOWN'] = 600             # 10 min before re-greet
MAIN_CONFIG['SPEAK_DELAY'] = 1            # Less delay between sounds
TTS_CONFIG['lang'] = 'en'                 # Change language
```

### Using .env File (Optional)
```bash
# Create .env from template
cp .env.example .env

# Edit .env with your settings
code .env

# Load in Python
from dotenv import load_dotenv
import os
load_dotenv()
camera_index = int(os.getenv('CAMERA_LOCAL', 0))
```

---

## DEBUGGING

### Check Logs
```bash
# View attendance log
type logs/log.txt        # Windows
cat logs/log.txt         # Linux/macOS

# View recent entries
tail -n 20 logs/log.txt
```

### Enable Debug Mode (in main.py)
```python
DEBUG_MODE = True  # Saves detected faces to debug_images/
```

### Common Issues & Fixes

| Problem | Solution |
|---------|----------|
| Module not found | `pip install -r requirements.txt` |
| Camera not working | Check camera connected, try `python -c "import cv2; cap = cv2.VideoCapture(0)"` |
| No TTS sound | Install: `pip install simpleaudio` |
| Slow detection | Reduce `MAX_NAMED_FACES` in config |
| Face not recognized | Add clearer photo to `dataset/faces/` |
| Model not found | Run `python training/train.py` |

---

## PERFORMANCE OPTIMIZATION

### For Slow PC
```python
# In config.py:
MAIN_CONFIG['MAX_NAMED_FACES'] = 5      # Fewer faces
MAIN_CONFIG['SPEAK_DELAY'] = 3          # More delay between sounds
# In main.py:
FRAME_RESIZE_FACTOR = 0.3               # Smaller resize = faster (line ~77)
```

### For Fast PC with GPU
```bash
# Install CUDA support
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118

# Verify GPU
python -c "import torch; print(torch.cuda.is_available())"
```

### Profile Performance
```bash
# Check top CPU/memory consuming lines
pip install memory-profiler

# Run with profiling
python -m memory_profiler main.py
```

---

## VERSION MANAGEMENT

### Freeze Current Versions
```bash
pip freeze > requirements-freeze.txt
# Next time, use for identical setup:
pip install -r requirements-freeze.txt
```

### Force Specific Versions
```bash
pip install opencv-python==4.8.1.78
pip install face-recognition==1.3.5
```

### Update All Packages
```bash
pip install --upgrade -r requirements.txt
```

---

## CLEANUP

### Remove Cache Files
```bash
# Remove Python cache
find . -type d -name __pycache__ -exec rm -r {} +

# Remove .pyc files
find . -name "*.pyc" -delete

# Clear audio cache (optional)
rm -r audio_cache/*

# Clear debug images (optional)
rm -r debug_images/*
```

### Reset Virtual Environment
```bash
# Deactivate
deactivate

# Remove venv
rm -r venv/

# Recreate
python -m venv venv

# Reactivate and install
venv\Scripts\activate    # Windows
pip install -r requirements.txt
```

---

## USEFUL COMMANDS

### Run with Output Logging
```bash
# Save output to file
python main.py > output.log 2>&1

# View real-time
python main.py | tee output.log
```

### Run in Background (Linux/macOS)
```bash
nohup python main.py > main.log 2>&1 &
```

### Kill Running Process
```bash
# Windows
tasklist                               # Find process
taskkill /F /IM python.exe             # Kill all python

# Linux/macOS
ps aux | grep python                   # Find process
kill -9 <PID>                         # Kill specific process
```

### Check Port Usage
```bash
# Windows
netstat -ano | findstr :5000

# Linux/macOS
lsof -i :5000
```

### Get Help
```bash
# Main script help
python main.py --help   # (if implemented)

# Python help
python -c "import cv2; help(cv2.VideoCapture)"
```

---

## COMMON WORKFLOWS

### First Time Setup
```bash
1. setup.bat                          (or ./setup.sh on Linux)
2. Add photos to dataset/faces/
3. python main.py
```

### Add New Person
```bash
1. Take photo: dataset/faces/NEW_PERSON.jpg
2. Restart python main.py
3. Look at camera → should be recognized
```

### Retrain Anime Model
```bash
1. Add anime images to dataset/anime/
2. python training/train.py
3. python main.py (will use new model)
```

### Deploy REST API
```bash
1. python backend/server.py
2. Upload images to http://localhost:5000/detect
```

---

## USEFUL LINKS

- **Python**: https://www.python.org
- **OpenCV Docs**: https://docs.opencv.org
- **face_recognition**: https://github.com/ageitgey/face_recognition
- **PyTorch**: https://pytorch.org
- **TTS (Coqui)**: https://github.com/coqui-ai/TTS
- **Flask**: https://flask.palletsprojects.com

---

## KEYBOARD SHORTCUTS

Inside `python main.py`:
- `q` - Quit application
- `Space` - Pause/Resume detection
- `s` - Save current frame to debug_images/

---

**Made with ❤️ for developers**
Last Updated: April 2026
