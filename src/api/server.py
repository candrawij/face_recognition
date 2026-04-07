import os
import sys
import time
from flask import Flask, request, jsonify
import cv2
import numpy as np

# Tambahkan root project ke sys.path agar folder parent dikenali
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

# Import dari project kamu
from src.core.face_recog import recognize_faces
from src.utils.utils import setup_logging, PerformanceTimer, log_system_info, log_face_detection_info, get_cpu_usage
from config.config import DEBUG_CONFIG

# Setup logging
logger = setup_logging()

app = Flask(__name__)

# ========================
# ROUTE: TEST
# ========================
@app.route('/')
def home():
    return "Face Recognition API Running"

# ========================
# ROUTE: DETECT
# ========================
@app.route('/detect', methods=['POST'])
def detect():
    start_total = time.time()
    request_id = f"REQ_{int(time.time()*1000)}"

    try:
        logger.info(f"[{request_id}] Processing detection request")

        # Ambil file dari request
        file = request.files.get('image')
        if file is None:
            logger.error(f"[{request_id}] No image provided")
            return jsonify({"error": "No image provided"}), 400

        # ========================
        # STEP 1: Decode Image
        # ========================
        with PerformanceTimer(f"[{request_id}] Image Decode", logger, DEBUG_CONFIG['performance_thresholds']['decode_time']):
            npimg = np.frombuffer(file.read(), np.uint8)
            img = cv2.imdecode(npimg, cv2.IMREAD_COLOR)

        if img is None:
            logger.error(f"[{request_id}] Invalid image format")
            return jsonify({"error": "Invalid image"}), 400

        logger.info(f"[{request_id}] Image decoded - Size: {img.shape}")

        # Log system info if enabled
        if DEBUG_CONFIG['enable_cpu_monitoring']:
            cpu_usage = get_cpu_usage()
            logger.info(f"[{request_id}] CPU Usage: {cpu_usage:.1f}%")

        # ========================
        # STEP 2: Face Recognition Pipeline
        # ========================
        with PerformanceTimer(f"[{request_id}] Face Recognition Pipeline", logger, DEBUG_CONFIG['performance_thresholds']['total_time']):
            names, locations = recognize_faces(img)

        # Log detection results
        log_face_detection_info(len(names), logger)

        # Prepare results
        results = []
        for name, (y1, x2, y2, x1) in zip(names, locations):
            results.append({
                "name": name,
                "box": {
                    "x1": int(x1),
                    "y1": int(y1),
                    "x2": int(x2),
                    "y2": int(y2)
                }
            })

        total_time = time.time() - start_total
        logger.info(f"[{request_id}] Detection completed - Faces: {len(results)}, Total time: {total_time:.3f}s")

        return jsonify({
            "status": "success",
            "faces": results,
            "performance": {
                "total_time": round(total_time, 3),
                "faces_detected": len(results)
            }
        })

    except Exception as e:
        total_time = time.time() - start_total
        logger.error(f"[{request_id}] Detection failed after {total_time:.3f}s - Error: {str(e)}", exc_info=True)
        return jsonify({
            "error": str(e),
            "performance": {
                "total_time": round(total_time, 3),
                "error": True
            }
        }), 500

# ========================
# RUN SERVER
# ========================
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)