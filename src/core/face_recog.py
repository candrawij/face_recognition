import cv2
import face_recognition
import os
import numpy as np
import time
import logging
from threading import Lock

# Setup basic logging for this module
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('FaceRecognition.FaceRecog')

# ========================
# THREAD-SAFE GLOBAL STATE
# ========================
_lock = Lock()
_dataset_path = None
_images = []
_classNames = []
_encodeListKnown = []

def _get_dataset_path():
    """Get absolute path ke dataset folder"""
    return os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'data', 'dataset', 'faces')

def _load_dataset():
    """
    Load semua images dari dataset folder dan encode mereka.
    This function is called at startup dan saat reload_dataset.
    """
    global _dataset_path, _images, _classNames, _encodeListKnown
    
    _dataset_path = _get_dataset_path()
    _images = []
    _classNames = []
    
    # Ensure dataset directory exists
    if not os.path.exists(_dataset_path):
        logger.error(f"Dataset folder tidak ditemukan di {_dataset_path}")
        return False
    
    # Load semua JPEG files dari dataset
    files = [f for f in os.listdir(_dataset_path) if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
    
    if not files:
        logger.warning(f"No images found in {_dataset_path}")
        _encodeListKnown = []
        return False
    
    logger.info(f"Loading {len(files)} images from dataset...")
    
    for file in files:
        file_path = os.path.join(_dataset_path, file)
        try:
            img = cv2.imread(file_path)
            if img is not None:
                _images.append(img)
                # Extract name dari filename (format: NAME_timestamp.jpg atau name.jpg)
                name = os.path.splitext(file)[0]
                _classNames.append(name)
                logger.debug(f"[LOADED] {file} -> {name}")
            else:
                logger.warning(f"Failed to load image: {file}")
        except Exception as e:
            logger.error(f"Error loading {file}: {e}")
    
    if not _images:
        logger.error("No valid images loaded from dataset!")
        _encodeListKnown = []
        return False
    
    logger.info(f"Encoding {len(_images)} images...")
    _encodeListKnown = _findEncodings(_images)
    
    if not _encodeListKnown:
        logger.error("Failed to encode any images!")
        return False
    
    logger.info(f"✅ Dataset loaded successfully: {len(_encodeListKnown)} faces encoded")
    return True

def _findEncodings(images):
    """Encode images to face encodings"""
    encodeList = []
    for i, img in enumerate(images):
        try:
            img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            encodes = face_recognition.face_encodings(img_rgb)
            if encodes:
                encodeList.append(encodes[0])
                logger.debug(f"Encoded image {i+1}/{len(images)}")
            else:
                logger.warning(f"No face found in image {i+1}")
        except Exception as e:
            logger.error(f"Error encoding image {i+1}: {e}")
    
    return encodeList

# ========================
# INITIALIZATION
# ========================
# Load dataset pada startup
logger.info("Initializing face recognition system...")
if not _load_dataset():
    logger.warning("Failed to initialize dataset. Recognition will fail.")

# ========================
# PUBLIC API FUNCTIONS
# ========================

def reload_dataset():
    """
    Reload dataset tanpa restart server.
    Use this ketika ada faces baru yang ditambahkan ke data/dataset/faces/
    
    Returns:
        dict: {"status": "success/error", "faces_loaded": count, "message": "..."}
    """
    global _lock
    
    with _lock:
        try:
            logger.info("Reloading dataset...")
            success = _load_dataset()
            
            if success:
                return {
                    "status": "success",
                    "faces_loaded": len(_encodeListKnown),
                    "unique_names": len(set(_classNames)),
                    "message": f"Dataset reloaded: {len(_encodeListKnown)} faces"
                }
            else:
                return {
                    "status": "error",
                    "faces_loaded": 0,
                    "message": "Failed to reload dataset"
                }
        except Exception as e:
            logger.error(f"Error reloading dataset: {e}")
            return {
                "status": "error",
                "message": str(e)
            }

def recognize_faces(frame, confidence_threshold=0.45):
    """
    Recognize faces in a frame.
    Returns: (names, locations) where names is list of recognized names, locations is face locations
    
    Args:
        frame: OpenCV image/frame
        confidence_threshold: Jarak maksimal untuk dianggap match (default 0.6)
    """
    global _lock
    
    start_time = time.time()

    # Handle empty frame
    if frame is None:
        logger.warning("Empty frame received")
        return [], []

    logger.debug(f"Processing frame of size: {frame.shape}")

    # Thread-safe access to encodings
    with _lock:
        if not _encodeListKnown:
            logger.warning("No encoded faces available for comparison")
            return [], []
        
        encodeListKnown = _encodeListKnown.copy()
        classNames = _classNames.copy()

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
        # Compare dengan known faces
        matches = face_recognition.compare_faces(encodeListKnown, face_encoding)
        face_distances = face_recognition.face_distance(encodeListKnown, face_encoding)

        name = "UNKNOWN"
        if len(face_distances) > 0:
            best_match_index = np.argmin(face_distances)
            distance = face_distances[best_match_index]
            
            if matches[best_match_index] and distance < confidence_threshold:
                # Extract unique name (remove timestamp suffix if present)
                full_name = classNames[best_match_index].upper()
                # For names with timestamp (NAME_1234567890), extract just NAME
                name = full_name.split('_')[0] if '_' in full_name else full_name
            
            logger.debug(f"Face {i+1}: {name} (distance: {distance:.3f}, threshold: {confidence_threshold})")
        else:
            logger.debug(f"Face {i+1}: No known faces to compare")

        names.append(name)

    compare_time = time.time() - t3
    logger.info(f"Face comparison: {len(names)} matches in {compare_time:.3f}s")

    # Scale back face locations to original frame size (adjusted for fx=0.4)
    scaled_locations = []
    for (top, right, bottom, left) in face_locations:
        scaled_locations.append((int(top/0.4), int(right/0.4), int(bottom/0.4), int(left/0.4)))

    total_time = time.time() - start_time
    logger.info(f"Recognition completed - Total time: {total_time:.3f}s")

    return names, scaled_locations

def get_loaded_faces():
    """
    Get info tentang faces yang sudah loaded.
    
    Returns:
        dict: {"total": count, "unique_names": count, "names": [...]}
    """
    global _lock
    
    with _lock:
        unique_names = set(_classNames)
        # Remove timestamp suffix from names
        clean_names = set(name.split('_')[0] for name in unique_names)
        
        return {
            "total": len(_encodeListKnown),
            "unique_names": len(clean_names),
            "names": sorted(list(clean_names))
        }

def load_faces():
    """
    DEPRECATED: Use get_loaded_faces() instead.
    Kept for backward compatibility.
    
    Returns: (encodeListKnown, classNames)
    """
    global _lock
    
    with _lock:
        return _encodeListKnown.copy(), _classNames.copy()

