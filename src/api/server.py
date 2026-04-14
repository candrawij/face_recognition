import os
import sys
import time
from threading import Lock
from flask import Flask, request, jsonify
import cv2
import numpy as np

# Tambahkan root project ke sys.path agar folder parent dikenali
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

# Import dari project kamu
from src.core.face_recog import recognize_faces, reload_dataset, get_loaded_faces, register_face_from_file
from src.utils.utils import setup_logging, PerformanceTimer, log_system_info, log_face_detection_info, get_cpu_usage
from src.utils.unknown_handler import (
    save_debug_image, save_unknown_face, cleanup_debug_folder, 
    get_storage_info, get_unique_names, count_faces_in_dataset
)
from config.config import DEBUG_CONFIG

# Setup logging
logger = setup_logging()

app = Flask(__name__)
_reload_lock = Lock()
_dataset_dirty = False

# ========================
# HELPER FUNCTIONS
# ========================

def get_face_from_frame(frame, location):
    """Extract face region dari frame berdasarkan location"""
    y1, x2, y2, x1 = location
    return frame[int(y1):int(y2), int(x1):int(x2)]

# ========================
# ROUTE: HOME
# ========================
@app.route('/')
def home():
    loaded_info = get_loaded_faces()
    return jsonify({
        "status": "running",
        "message": "Face Recognition API Server",
        "endpoints": {
            "/detect": "POST - Detect faces (send image)",
            "/save_unknown": "POST - Save unknown face with name",
            "/reload_dataset": "GET - Reload dataset without restart",
            "/dataset_info": "GET - Get dataset information",
            "/storage_info": "GET - Get storage usage info"
        },
        "dataset": loaded_info
    })

# ========================
# ROUTE: DETECT ⭐ MAIN
# ========================
@app.route('/detect', methods=['POST'])
def detect():
    """
    Main detection endpoint.
    Send JPEG/PNG image ke endpoint ini untuk detect wajah.
    
    Request:
        - multipart/form-data dengan key 'image'
        - Body: binary image file
    
    Response:
        - JSON dengan detected faces dan performance metrics
    """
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
        # STEP 2: Save Debug Image (with cleanup)
        # ========================
        debug_result = save_debug_image(img, "debug_images")
        if debug_result['status'] == 'success':
            logger.debug(f"[{request_id}] {debug_result['filename']} saved")

        # ========================
        # STEP 3: Face Recognition Pipeline
        # ========================
        with PerformanceTimer(f"[{request_id}] Face Recognition Pipeline", logger, DEBUG_CONFIG['performance_thresholds']['total_time']):
            names, locations = recognize_faces(img)

        # Log detection results
        log_face_detection_info(len(names), logger)

        # Prepare results
        results = []
        for name, location in zip(names, locations):
            y1, x2, y2, x1 = location
            results.append({
                "name": name,
                "is_unknown": name == "UNKNOWN",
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
                "total_time": round(total_time, 3)
            }
        }), 500


# ========================
# ROUTE: SAVE UNKNOWN FACE
# ========================
@app.route('/save_unknown', methods=['POST'])
def save_unknown():
    """
    Simpan unknown face ke dataset dengan nama yang diberikan.
    Digunakan ketika ada orang baru yang terdeteksi sebagai UNKNOWN.
    
    Request:
        - multipart/form-data dengan:
          - 'image': binary image file (face region atau full image)
          - 'name': nama orang (string)
    
    Response:
        - JSON dengan status dan nama file yang disimpan
    """
    try:
        logger.info("Processing save_unknown request")

        # Get image dan name dari request
        file = request.files.get('image')
        name = request.form.get('name', '').strip()

        if file is None:
            return jsonify({"error": "No image provided"}), 400

        if not name:
            return jsonify({"error": "Name required"}), 400

        # Decode image
        npimg = np.frombuffer(file.read(), np.uint8)
        img = cv2.imdecode(npimg, cv2.IMREAD_COLOR)

        if img is None:
            return jsonify({"error": "Invalid image format"}), 400

        logger.info(f"Saving unknown face: {name}")

        # Simpan ke dataset
        result = save_unknown_face(img, name, "data/dataset/faces")

        if result['status'] == 'success':
            register_result = register_face_from_file(result['filepath'], result['name'])
            global _dataset_dirty
            if register_result.get('status') != 'success':
                _dataset_dirty = True
                logger.warning(f"Saved image but cache update failed; marked dataset dirty: {register_result.get('message')}")

            logger.info(f"Unknown face saved: {name} -> {result['filename']}")
            return jsonify({
                "status": "success",
                "message": f"Face saved as {result['name']}",
                "name": result['name'],
                "filename": result['filename'],
                "cache_updated": register_result.get('status') == 'success'
            })
        else:
            logger.error(f"Failed to save unknown face: {result['message']}")
            return jsonify({
                "status": "error",
                "message": result['message']
            }), 400

    except Exception as e:
        logger.error(f"Error in save_unknown: {e}", exc_info=True)
        return jsonify({"error": str(e)}), 500


# ========================
# ROUTE: RELOAD DATASET
# ========================
@app.route('/reload_dataset', methods=['GET'])
def reload_dataset_endpoint():
    """
    Reload dataset dari data/dataset/faces/ tanpa restart server.
    Gunakan endpoint ini setelah menambahkan faces baru.
    
    Response:
        - JSON dengan jumlah faces yang di-load
    """
    try:
        logger.info("Reloading dataset...")
        global _dataset_dirty
        with _reload_lock:
            result = reload_dataset(force_rebuild=_dataset_dirty)
            if result.get('status') == 'success':
                _dataset_dirty = False

        if result['status'] == 'success':
            logger.info(f"Dataset reloaded: {result['faces_loaded']} faces")
            return jsonify(result)
        else:
            logger.error(f"Failed to reload dataset: {result['message']}")
            return jsonify(result), 400

    except Exception as e:
        logger.error(f"Error in reload_dataset: {e}", exc_info=True)
        return jsonify({"status": "error", "message": str(e)}), 500


# ========================
# ROUTE: DATASET INFO
# ========================
@app.route('/dataset_info', methods=['GET'])
def dataset_info():
    """
    Get informasi tentang dataset yang di-load saat ini.
    
    Response:
        - JSON dengan total faces, unique names, dan list names
    """
    try:
        info = get_loaded_faces()
        return jsonify({
            "status": "success",
            "dataset": info,
            "unique_names": info['unique_names'],
            "total_faces": info['total']
        })

    except Exception as e:
        logger.error(f"Error in dataset_info: {e}")
        return jsonify({"status": "error", "message": str(e)}), 500


# ========================
# ROUTE: STORAGE INFO
# ========================
@app.route('/storage_info', methods=['GET'])
def storage_info():
    """
    Get informasi pemakaian storage.
    
    Response:
        - JSON dengan info debug_images, dataset, sizes
    """
    try:
        info = get_storage_info()
        return jsonify(info)

    except Exception as e:
        logger.error(f"Error in storage_info: {e}")
        return jsonify({"status": "error", "message": str(e)}), 500


# ========================
# ROUTE: CLEANUP DEBUG
# ========================
@app.route('/cleanup_debug', methods=['POST'])
def cleanup_debug():
    """
    Manually cleanup debug_images folder.
    Keep maksimal 20 files terbaru.
    
    Response:
        - JSON dengan jumlah files yang dihapus
    """
    try:
        result = cleanup_debug_folder(max_files=20, debug_folder="debug_images")
        
        return jsonify({
            "status": "success",
            "message": f"Deleted {result['deleted']} files, {result['remaining']} remaining"
        })

    except Exception as e:
        logger.error(f"Error in cleanup_debug: {e}")
        return jsonify({"status": "error", "message": str(e)}), 500


# ========================
# RUN SERVER
# ========================
if __name__ == '__main__':
    logger.info("="*60)
    logger.info("🤖 FACE RECOGNITION API SERVER")
    logger.info("="*60)
    logger.info(f"Loaded faces: {get_loaded_faces()['unique_names']} unique persons")
    logger.info(f"Storage info: {get_storage_info()['debug_images']['count']} debug images")
    logger.info("Starting Flask server on http://0.0.0.0:5000")
    logger.info("Press Ctrl+C to stop")
    logger.info("="*60)
    
    app.run(host='0.0.0.0', port=5000, debug=False, threaded=False, use_reloader=False)
