import cv2
import face_recognition
import os
import numpy as np
import time
import logging
import pickle
from threading import Lock
from pathlib import Path

# Setup basic logging for this module
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('FaceRecognition.FaceRecog')

# ========================
# THREAD-SAFE GLOBAL STATE
# ========================
_lock = Lock()
_dataset_path = None
_classNames = []
_encodeListKnown = []
_dataset_files = []


def _get_project_root():
    return Path(__file__).resolve().parents[2]

def _get_dataset_path():
    """Get absolute path ke dataset folder"""
    return str(_get_project_root() / 'data' / 'dataset' / 'faces')


def _get_cache_path():
    return str(_get_project_root() / 'models' / 'face_encoding_cache.pkl')


def _dataset_signature():
    signature = []
    if not _dataset_path or not os.path.exists(_dataset_path):
        return signature

    for file_name in sorted(os.listdir(_dataset_path)):
        if file_name.lower().endswith(('.jpg', '.jpeg', '.png')):
            file_path = os.path.join(_dataset_path, file_name)
            if os.path.isfile(file_path):
                try:
                    signature.append((file_name, os.path.getmtime(file_path), os.path.getsize(file_path)))
                except OSError:
                    continue
    return signature


def _load_encoding_cache():
    global _classNames, _encodeListKnown, _dataset_files

    cache_path = _get_cache_path()
    if not os.path.exists(cache_path):
        return False

    try:
        with open(cache_path, 'rb') as cache_file:
            cache = pickle.load(cache_file)

        if not isinstance(cache, dict):
            return False

        if cache.get('signature', []) != _dataset_signature():
            return False

        _classNames = cache.get('classNames', [])
        _encodeListKnown = cache.get('encodings', [])
        _dataset_files = cache.get('files', [])

        if _classNames and _encodeListKnown:
            logger.info(f"Loaded face encodings from cache: {len(_encodeListKnown)} faces")
            return True

        return False
    except Exception as exc:
        logger.warning(f"Failed to load encoding cache: {exc}")
        return False


def _save_encoding_cache():
    try:
        cache_path = _get_cache_path()
        os.makedirs(os.path.dirname(cache_path), exist_ok=True)
        cache = {
            'signature': _dataset_signature(),
            'files': _dataset_files,
            'classNames': _classNames,
            'encodings': _encodeListKnown,
            'saved_at': time.time(),
        }
        with open(cache_path, 'wb') as cache_file:
            pickle.dump(cache, cache_file, protocol=pickle.HIGHEST_PROTOCOL)
        return True
    except Exception as exc:
        logger.warning(f"Failed to save encoding cache: {exc}")
        return False

def _load_dataset():
    """
    Load semua images dari dataset folder dan encode mereka.
    This function is called at startup dan saat reload_dataset.
    """
    global _dataset_path, _classNames, _encodeListKnown, _dataset_files
    
    _dataset_path = _get_dataset_path()
    _classNames = []
    _dataset_files = []
    
    # Ensure dataset directory exists
    if not os.path.exists(_dataset_path):
        logger.error(f"Dataset folder tidak ditemukan di {_dataset_path}")
        return False

    if _load_encoding_cache():
        return True
    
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
                # Extract name dari filename (format: NAME_timestamp.jpg atau name.jpg)
                name = os.path.splitext(file)[0]
                _classNames.append(name)
                _dataset_files.append(file_path)
                logger.debug(f"[LOADED] {file} -> {name}")
            else:
                logger.warning(f"Failed to load image: {file}")
        except Exception as e:
            logger.error(f"Error loading {file}: {e}")
    
    if not _dataset_files:
        logger.error("No valid images loaded from dataset!")
        _encodeListKnown = []
        return False
    
    logger.info(f"Encoding {len(_dataset_files)} images...")
    _encodeListKnown = []
    for file_path in _dataset_files:
        encoding = _encode_face_from_file(file_path)
        if encoding is not None:
            _encodeListKnown.append(encoding)
    
    if not _encodeListKnown:
        logger.error("Failed to encode any images!")
        return False
    
    _save_encoding_cache()
    logger.info(f"✅ Dataset loaded successfully: {len(_encodeListKnown)} faces encoded")
    return True

def _encode_face_from_file(file_path):
    try:
        img = cv2.imread(file_path)
        if img is None:
            logger.warning(f"Failed to read image for encoding: {file_path}")
            return None

        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        encodes = face_recognition.face_encodings(img_rgb)
        if encodes:
            return encodes[0]

        logger.warning(f"No face found in image: {file_path}")
        return None
    except Exception as e:
        logger.error(f"Error encoding file {file_path}: {e}")
        return None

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

def reload_dataset(force_rebuild=False):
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
            success = _rebuild_dataset() if force_rebuild else _load_dataset()
            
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


def _rebuild_dataset():
    global _dataset_path, _classNames, _encodeListKnown, _dataset_files

    _dataset_path = _get_dataset_path()
    _classNames = []
    _encodeListKnown = []
    _dataset_files = []

    if not os.path.exists(_dataset_path):
        logger.error(f"Dataset folder tidak ditemukan di {_dataset_path}")
        return False

    files = [f for f in os.listdir(_dataset_path) if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
    if not files:
        logger.warning(f"No images found in {_dataset_path}")
        return False

    logger.info(f"Full rebuild from {len(files)} images...")
    for file in files:
        file_path = os.path.join(_dataset_path, file)
        encoding = _encode_face_from_file(file_path)
        if encoding is not None:
            _encodeListKnown.append(encoding)
            _classNames.append(os.path.splitext(file)[0])
            _dataset_files.append(file_path)

    if not _encodeListKnown:
        logger.error("Failed to encode any images during rebuild!")
        return False

    _save_encoding_cache()
    logger.info(f"✅ Dataset rebuilt successfully: {len(_encodeListKnown)} faces encoded")
    return True


def register_face_from_file(file_path, label=None):
    global _classNames, _encodeListKnown, _dataset_files

    with _lock:
        encoding = _encode_face_from_file(file_path)
        if encoding is None:
            return {"status": "error", "message": f"No face could be encoded from {file_path}"}

        if label is None:
            label = os.path.splitext(os.path.basename(file_path))[0]

        _encodeListKnown.append(encoding)
        _classNames.append(label)
        _dataset_files.append(file_path)
        _save_encoding_cache()

        return {"status": "success", "faces_loaded": len(_encodeListKnown), "message": f"Face registered: {label}"}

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

