from flask import Flask, request, jsonify
import numpy as np
import cv2
from PIL import Image
import os
import sys
import time

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from src.core.face_recog import recognize_faces

DEBUG_SAVE = True
DEBUG_FOLDER = "debug_images"

os.makedirs(DEBUG_FOLDER, exist_ok=True)

# Optional anime
try:
    from src.core.anime_predict import predict_anime
    ANIME_AVAILABLE = True
    print("[INFO] Anime model loaded")
except:
    ANIME_AVAILABLE = False
    print("[WARNING] Anime model not available")

app = Flask(__name__)

# =========================
# HELPER: convert image
# =========================
def read_image(file):
    image = Image.open(file.stream).convert('RGB')
    image = np.array(image)
    image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
    return image

# =========================
# ROUTE: DETECT
# =========================
@app.route('/detect', methods=['POST'])
def detect():
    if 'image' not in request.files:
        return jsonify({"error": "No image uploaded"}), 400

    try:
        file = request.files['image']
        frame = read_image(file)

        if DEBUG_SAVE:
            filename = f"{DEBUG_FOLDER}/frame_{int(time.time()*1000)}.jpg"
            cv2.imwrite(filename, frame)
            print(f"[DEBUG] Saved: {filename}")

        names, locations = recognize_faces(frame)
        results = []

        for name, (y1, x2, y2, x1) in zip(names, locations):
            face_data = {
                "name": name,
                "confidence": 0.0,
                "type": "human"
            }

            # =====================
            # HUMAN DETECTED
            # =====================
            if name != "UNKNOWN":
                face_data["confidence"] = 1.0  # simple version

            # =====================
            # UNKNOWN → ANIME CHECK
            # =====================
            else:
                if ANIME_AVAILABLE:
                    try:
                        face_img = frame[y1:y2, x1:x2]

                        if face_img.size > 0:
                            label, conf = predict_anime(face_img)

                            face_data["name"] = label
                            face_data["confidence"] = float(conf)
                            face_data["type"] = "anime"
                    except Exception as e:
                        print("[ERROR anime]", e)

            results.append(face_data)

        print(f"[DETECT] {len(results)} wajah terdeteksi")

        return jsonify({
            "status": "success",
            "faces": results
        })

    except Exception as e:
        print("[ERROR]", e)
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500


# =========================
# RUN SERVER
# =========================
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)