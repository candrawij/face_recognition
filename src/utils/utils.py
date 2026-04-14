import os
import time
from datetime import datetime
import sys
import logging
from logging.handlers import RotatingFileHandler
import psutil

# Add parent directory to path for config import
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from config.config import TTS_CONFIG, DEBUG_CONFIG

# ========================
# TTS FUNCTIONS
# ========================
def setup_tts():
    """Setup TTS mode based on available libraries"""
    mode = TTS_CONFIG['mode']
    if mode == 'auto':
        try:
            from gtts import gTTS
            import pygame
            pygame.mixer.init()
            return 'gtts'
        except ImportError:
            try:
                import pyttsx3
                pyttsx3.init()
                return 'pyttsx3'
            except ImportError:
                return 'none'
    elif mode == 'gtts':
        try:
            from gtts import gTTS
            import pygame
            pygame.mixer.init()
            return 'gtts'
        except ImportError:
            return 'none'
    elif mode == 'pyttsx3':
        try:
            import pyttsx3
            pyttsx3.init()
            return 'pyttsx3'
        except ImportError:
            return 'none'
    else:
        return 'none'

def speak(text, tts_mode=None):
    """Speak text using TTS"""
    if tts_mode is None:
        tts_mode = setup_tts()

    if tts_mode == 'gtts':
        try:
            from gtts import gTTS
            import pygame
            filename = f"temp_{int(time.time()*1000)}.mp3"
            tts = gTTS(text=text, lang=TTS_CONFIG['lang'], slow=False)
            tts.save(filename)
            pygame.mixer.music.load(filename)
            pygame.mixer.music.play()
            while pygame.mixer.music.get_busy():
                time.sleep(0.1)
            pygame.mixer.music.unload()
            os.remove(filename)
        except Exception as e:
            print(f"[ERROR TTS gTTS] {e}")

    elif tts_mode == 'pyttsx3':
        try:
            import pyttsx3
            engine = pyttsx3.init()
            engine.say(text)
            engine.runAndWait()
        except Exception as e:
            print(f"[ERROR TTS pyttsx3] {e}")
    else:
        print(f"[NO TTS] {text}")

# ========================
# LOGGING FUNCTIONS
# ========================
def markAttendance(name, cam_id, log_path):
    """Mark attendance in log file"""
    try:
        with open(log_path, 'a') as f:
            now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            f.write(f'{name},{now},Kamera {cam_id}\n')
    except Exception as e:
        print(f"[ERROR LOG] {e}")

# ========================
# UTILITY FUNCTIONS
# ========================
def ensure_dir(path):
    """Ensure directory exists"""
    os.makedirs(os.path.dirname(path), exist_ok=True)

def load_class_names(class_names_path):
    """Load class names from file"""
    if os.path.exists(class_names_path):
        with open(class_names_path, "r") as f:
            return [line.strip() for line in f.readlines() if line.strip()]
    return ["Unknown"]

def get_device():
    """Get torch device (CPU/GPU)"""
    import torch
    return torch.device("cuda" if torch.cuda.is_available() else "cpu")

# ========================
# CAMERA FUNCTIONS
# ========================
def setup_cameras(sources):
    """Setup camera captures from sources list"""
    import cv2
    caps = []
    for i, src in enumerate(sources):
        if isinstance(src, str) and src.startswith("http"):
            cap = cv2.VideoCapture(src, cv2.CAP_FFMPEG)
            cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
        else:
            cap = cv2.VideoCapture(src)

        if cap.isOpened():
            print(f"[KAMERA {i}] Berhasil dibuka: {src}")
            caps.append(cap)
        else:
            print(f"[KAMERA {i}] Gagal dibuka: {src}")
            caps.append(None)  # Placeholder untuk skip
    return caps

# ========================
# DEBUGGING & MONITORING FUNCTIONS
# ========================
def setup_logging():
    """Setup structured logging with rotation and cleaner console output."""
    log_level = getattr(logging, DEBUG_CONFIG['log_level'].upper(), logging.INFO)

    log_file = DEBUG_CONFIG['log_file']
    os.makedirs(os.path.dirname(log_file), exist_ok=True)

    logger = logging.getLogger('FaceRecognition')
    logger.setLevel(log_level)
    logger.propagate = False

    if logger.handlers:
        logger.handlers.clear()

    formatter = logging.Formatter('%(asctime)s [%(levelname)s] %(name)s: %(message)s')

    file_handler = RotatingFileHandler(
        log_file,
        maxBytes=10 * 1024 * 1024,
        backupCount=5,
        encoding='utf-8'
    )
    file_handler.setLevel(log_level)
    file_handler.setFormatter(formatter)

    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.WARNING if log_level <= logging.INFO else log_level)
    console_handler.setFormatter(formatter)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    return logger

def get_cpu_usage():
    """Get current CPU usage percentage"""
    return psutil.cpu_percent(interval=0.1)

def get_memory_usage():
    """Get current memory usage"""
    mem = psutil.virtual_memory()
    return {
        'percent': mem.percent,
        'used_gb': mem.used / (1024**3),
        'available_gb': mem.available / (1024**3)
    }

class PerformanceTimer:
    """Context manager for timing code blocks"""
    def __init__(self, name, logger=None, threshold=None):
        self.name = name
        self.logger = logger or logging.getLogger('FaceRecognition')
        self.threshold = threshold
        self.start_time = None

    def __enter__(self):
        self.start_time = time.time()
        self.logger.debug(f"[TIMER START] {self.name}")
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        duration = time.time() - self.start_time
        level = 'WARNING' if self.threshold and duration > self.threshold else 'INFO'
        self.logger.log(getattr(logging, level), f"[TIMER] {self.name}: {duration:.3f}s")
        return False

def log_system_info(logger=None):
    """Log system information"""
    logger = logger or logging.getLogger('FaceRecognition')
    cpu = get_cpu_usage()
    mem = get_memory_usage()
    logger.info(f"[SYSTEM] CPU: {cpu:.1f}%, Memory: {mem['percent']:.1f}% ({mem['used_gb']:.2f}GB used)")

def log_face_detection_info(faces_count, logger=None):
    """Log face detection information"""
    logger = logger or logging.getLogger('FaceRecognition')
    logger.info(f"[DETECTION] Faces detected: {faces_count}")
    if faces_count == 0:
        logger.warning("[DETECTION] No faces detected - check camera/lighting")
    elif faces_count > 5:
        logger.warning(f"[DETECTION] Many faces detected ({faces_count}) - may impact performance")