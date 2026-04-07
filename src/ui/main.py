import cv2
import face_recognition
import os
import numpy as np
import time
from datetime import datetime
import sys
import logging

# Add current directory to path for config import
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from config.config import MAIN_CONFIG, TTS_CONFIG, DEBUG_CONFIG
from src.utils.utils import setup_tts, speak, markAttendance, ensure_dir, setup_cameras, setup_logging, log_system_info
from src.ui.tts_engine import TTSEngine

from src.core.face_recog import recognize_faces

# Setup logging
logger = setup_logging()

# Try to import anime prediction (optional)
try:
    from src.core.anime_predict import predict_anime
    ANIME_PREDICT_AVAILABLE = True
    logger.info("Anime prediction module loaded")
except ImportError:
    ANIME_PREDICT_AVAILABLE = False
    logger.warning("Anime prediction module not available")

# ========================
# TTS SETUP
# ========================
TTS_MODE = setup_tts()

tts_engine = TTSEngine(
    voice_path=r"E:\Face Recognition\tts\voice_sample.wav"
)

# Preload common names only if enabled in config
if TTS_CONFIG.get('preload_on_startup', False):
    tts_engine.preload(TTS_CONFIG.get('preload_names', ["CANDRA", "EDI", "ARIF", "UNKNOWN"]))

# ========================
# LOG
# ========================
log_path = MAIN_CONFIG['log_path']
ensure_dir(log_path)

# Log system info at startup
log_system_info(logger)

# ========================
# MULTI CAMERA SOURCE
# ========================
sources = MAIN_CONFIG['sources']
caps = setup_cameras(sources)

# ========================
# CONFIG GLOBAL
# ========================
last_seen = {}
last_detected = {}
first_three_names = []

MAX_NAMED_FACES = MAIN_CONFIG['MAX_NAMED_FACES']
COOLDOWN = MAIN_CONFIG['COOLDOWN']
SPEAK_DELAY = MAIN_CONFIG['SPEAK_DELAY']
DISAPPEAR_TIME = MAIN_CONFIG['DISAPPEAR_TIME']

last_speak_time = 0

# Performance optimization
frame_count = 0
FRAME_SKIP = 2  # Process every 3rd frame (0,3,6,9...)
MAX_FACES_PER_FRAME = 3  # Limit faces to process per frame

# ========================
# MAIN LOOP
# ========================
while True:
    for cam_id, (cap, src) in enumerate(zip(caps, sources)):
        if cap is None:
            continue

        # Frame rate optimization
        frame_count += 1
        if frame_count % (FRAME_SKIP + 1) != 0:
            continue

        if isinstance(src, str) and src.startswith("http"):
            # buang frame lama dari stream HTTP agar lebih real-time
            for _ in range(3):
                cap.grab()

        success, img = cap.read()
        if not success:
            logger.error(f"Kamera {cam_id} gagal read frame")
            continue

        # Use the recognize_faces function from face_recog.py
        names, face_locations = recognize_faces(img)

        # Limit faces to process for performance
        if len(names) > MAX_FACES_PER_FRAME:
            logger.warning(f"Too many faces detected ({len(names)}), limiting to {MAX_FACES_PER_FRAME}")
            names = names[:MAX_FACES_PER_FRAME]
            face_locations = face_locations[:MAX_FACES_PER_FRAME]

        # Process each detected face
        for name, faceLoc in zip(names, face_locations):
            if name != "UNKNOWN":
                now = time.time()
                last_detected[name] = now

                if name not in first_three_names and len(first_three_names) < MAX_NAMED_FACES:
                    first_three_names.append(name)

            # unpack SEKALI
            y1, x2, y2, x1 = faceLoc

            label_name = name

            if name == "UNKNOWN":
                if ANIME_PREDICT_AVAILABLE:
                    try:
                        face_img = img[y1:y2, x1:x2]

                        if face_img.size > 0:
                            label, conf = predict_anime(face_img)

                            if conf > 0.7:
                                label_name = label.upper()

                            anime_text = f"{label_name} ({conf*100:.1f}%)"
                            y_text = max(30, y1 - 30)

                            cv2.putText(img, anime_text, (x1, y_text),
                                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255,0,255), 2)

                            logger.info(f"[ANIME] {label_name} ({conf*100:.1f}%) - Cam {cam_id}")

                    except Exception as e:
                        logger.error(f"Anime prediction failed: {e}")

            # GAMBAR
            cv2.rectangle(img, (x1,y1), (x2,y2), (0,255,0), 2)
            cv2.putText(img, f"{label_name} (Cam {cam_id})", (x1,y2+30),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0,255,0), 2)

            now = time.time()
            can_speak = (now - last_speak_time) >= SPEAK_DELAY

            remaining = COOLDOWN - (now - last_seen.get(name, 0))
            status = "READY" if remaining <= 0 else f"CD:{remaining:.1f}s"

            # Label
            if name in first_three_names:
                order = first_three_names.index(name) + 1
                label = f"[{order}] {status}"
            else:
                label = f"[4+] {status}"

            cv2.putText(img, label, (x1, y1-10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6,
                        (0,255,0) if status=="READY" else (0,0,255), 2)

            # ========================
            # SPEAK LOGIC
            # ========================
            if name not in last_seen or (now - last_seen[name]) > COOLDOWN:
                if can_speak:
                    last_seen[name] = now
                    last_speak_time = now

                    if name in first_three_names:
                        tts_engine.speak(f"Hello {name}")
                        logger.info(f"[SALAM] Halo {name} (Cam {cam_id})")
                    else:
                        tts_engine.speak("Hello")
                        logger.info(f"[SALAM] Halo (Cam {cam_id})")

                    markAttendance(name, cam_id, log_path)

        # Tampilkan kamera
        cv2.imshow(f"Kamera {cam_id}", img)

    # ========================
    # RESET GLOBAL (ANTI FLICKER)
    # ========================
    now = time.time()
    active_faces = []

    for name, last_time in last_detected.items():
        if now - last_time < DISAPPEAR_TIME:
            active_faces.append(name)

    if len(active_faces) == 0 and len(last_detected) > 0:
        first_three_names.clear()
        last_seen.clear()
        last_detected.clear()
        logger.info("[RESET] Semua wajah hilang (global)")

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# ========================
# CLEANUP
# ========================
for cap in caps:
    cap.release()

cv2.destroyAllWindows()