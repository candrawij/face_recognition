import cv2
import face_recognition
import os
import numpy as np
import time
import logging

# Setup basic logging for this module
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('FaceRecognition.FaceRecog')

# ========================
# LOAD DATASET
# ========================
# Load dari subdirectori faces
dataset_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'data', 'dataset', 'faces')
images = []
classNames = []

# Ensure dataset directory exists
if not os.path.exists(dataset_path):
    print(f"ERROR: Dataset folder tidak ditemukan di {dataset_path}")
    exit()

for file in os.listdir(dataset_path):
    file_path = os.path.join(dataset_path, file)
    if os.path.isfile(file_path):
        img = cv2.imread(file_path)
        if img is not None:
            images.append(img)
            classNames.append(os.path.splitext(file)[0])
            print(f"[LOADED] {file}")

# ========================
# ENCODING
# ========================
def findEncodings(images):
    encodeList = []
    for img in images:
        img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        encodes = face_recognition.face_encodings(img)
        if encodes:
            encodeList.append(encodes[0])
    return encodeList

encodeListKnown = findEncodings(images)

if not encodeListKnown:
    print("ERROR: Dataset tidak valid!")
    exit()

print("Encoding selesai...")

# ========================
# FACE RECOGNITION FUNCTION
# ========================
def recognize_faces(frame):
    """
    Recognize faces in a frame
    Returns: (names, locations) where names is list of recognized names, locations is face locations
    """
    start_time = time.time()

    # Handle empty frame
    if frame is None:
        logger.warning("Empty frame received")
        return [], []

    logger.debug(f"Processing frame of size: {frame.shape}")

    # ========================
    # STEP 1: Resize Frame
    # ========================
    t0 = time.time()
    small_frame = cv2.resize(frame, (0, 0), fx=0.4, fy=0.4)
    rgb_small_frame = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)
    resize_time = time.time() - t0
    logger.debug(f"Resize time: {resize_time:.3f}s")

    # ========================
    # STEP 2: Face Detection
    # ========================
    t1 = time.time()
    face_locations = face_recognition.face_locations(rgb_small_frame)
    detection_time = time.time() - t1
    logger.info(f"Face detection: {len(face_locations)} faces in {detection_time:.3f}s")

    if len(face_locations) == 0:
        total_time = time.time() - start_time
        logger.info(f"No faces detected. Total time: {total_time:.3f}s")
        return [], []

    # ========================
    # STEP 3: Face Encoding
    # ========================
    t2 = time.time()
    face_encodings = face_recognition.face_encodings(rgb_small_frame, face_locations)
    encoding_time = time.time() - t2
    logger.info(f"Face encoding: {len(face_encodings)} encodings in {encoding_time:.3f}s")

    # ========================
    # STEP 4: Face Comparison
    # ========================
    t3 = time.time()
    names = []
    for i, face_encoding in enumerate(face_encodings):
        # Compare with known faces
        matches = face_recognition.compare_faces(encodeListKnown, face_encoding)
        face_distances = face_recognition.face_distance(encodeListKnown, face_encoding)

        name = "UNKNOWN"
        if len(face_distances) > 0:
            best_match_index = np.argmin(face_distances)
            if matches[best_match_index] and face_distances[best_match_index] < 0.6:
                name = classNames[best_match_index].upper()

        names.append(name)
        logger.debug(f"Face {i+1}: {name} (distance: {face_distances[best_match_index]:.3f})")

    compare_time = time.time() - t3
    logger.info(f"Face comparison: {len(names)} matches in {compare_time:.3f}s")

    # Scale back face locations to original frame size (adjusted for fx=0.4)
    scaled_locations = []
    for (top, right, bottom, left) in face_locations:
        scaled_locations.append((int(top/0.4), int(right/0.4), int(bottom/0.4), int(left/0.4)))

    total_time = time.time() - start_time
    logger.info(f"Recognition completed - Total time: {total_time:.3f}s")

    return names, scaled_locations

# ========================
# LOAD FACES FUNCTION
# ========================
def load_faces():
    """
    Return the loaded face encodings and class names
    Returns: (encodeListKnown, classNames)
    """
    return encodeListKnown, classNames
