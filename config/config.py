import os

# ========================
# BASE DIRECTORY
# ========================
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ========================
# TRAINING CONFIG
# ========================
TRAIN_CONFIG = {
    'DATASET_PATH': os.path.join(BASE_DIR, 'dataset', 'anime'),
    'IMG_SIZE': 224,
    'BATCH_SIZE': 16,
    'EPOCHS': 10,
    'MODEL_SAVE_PATH': os.path.join(BASE_DIR, 'models', 'anime', 'anime_model.pth'),
    'CLASS_NAMES_PATH': os.path.join(BASE_DIR, 'models', 'anime', 'class_names.txt'),
}

# ========================
# ANIME PREDICTION CONFIG
# ========================
ANIME_CONFIG = {
    'MODEL_PATH': TRAIN_CONFIG['MODEL_SAVE_PATH'],
    'CLASS_NAMES_PATH': TRAIN_CONFIG['CLASS_NAMES_PATH'],
    'IMG_SIZE': TRAIN_CONFIG['IMG_SIZE'],
}

# ========================
# MAIN APPLICATION CONFIG
# ========================
MAIN_CONFIG = {
    'sources': [
        0,  # webcam
        "http://192.168.1.7:8080/video?dummy=param.mjpg"  # IP Webcam Stream
        # "rtsp://username:password@192.168.1.11:554/stream"
    ],
    'MAX_NAMED_FACES': 15,
    'COOLDOWN': 300,  # detik minimal antara salam ulang untuk nama sama
    'SPEAK_DELAY': 2,  # detik minimal antar suara apapun agar tidak spam
    'DISAPPEAR_TIME': 300,  # detik untuk reset global
    'log_path': os.path.join(BASE_DIR, 'logs', 'log.txt'),
}

# ========================
# TTS CONFIG
# ========================
TTS_CONFIG = {
    'mode': 'auto',  # 'gtts', 'pyttsx3', 'none', 'auto'
    'lang': 'id',  # bahasa untuk gTTS
    'preload_on_startup': False,  # disable heavy TTS generation during main startup
    'preload_names': ["CANDRA", "EDI", "ARIF", "UNKNOWN"]
}

# ========================
# DEBUGGING & LOGGING CONFIG
# ========================
DEBUG_CONFIG = {
    'log_level': 'INFO',  # DEBUG, INFO, WARNING, ERROR
    'log_file': os.path.join(BASE_DIR, 'logs', 'debug.log'),
    'enable_performance_timing': True,
    'enable_cpu_monitoring': True,
    'performance_thresholds': {
        'decode_time': 0.1,  # seconds
        'detection_time': 0.5,
        'encoding_time': 0.8,
        'compare_time': 0.1,
        'total_time': 1.0
    }
}