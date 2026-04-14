"""
Handler untuk unknown faces dan storage optimization.
"""

import os
import cv2
import logging
import time
from pathlib import Path

logger = logging.getLogger('FaceRecognition.UnknownHandler')
PROJECT_ROOT = Path(__file__).resolve().parents[2]


def resolve_project_path(*parts):
    return PROJECT_ROOT.joinpath(*parts)


def ensure_writable_directory(target_dir, fallback_dir=None):
    """Ensure a directory exists and is writable; otherwise use fallback."""
    target_path = Path(target_dir)
    target_path.mkdir(parents=True, exist_ok=True)

    test_file = target_path / '.write_test'
    try:
        test_file.write_text('ok', encoding='utf-8')
        test_file.unlink(missing_ok=True)
        return target_path
    except Exception:
        if fallback_dir is None:
            raise

        fallback_path = Path(fallback_dir)
        fallback_path.mkdir(parents=True, exist_ok=True)
        test_file = fallback_path / '.write_test'
        test_file.write_text('ok', encoding='utf-8')
        test_file.unlink(missing_ok=True)
        return fallback_path


def get_debug_folder_path(debug_folder='debug_images'):
    primary = resolve_project_path(debug_folder)
    fallback = resolve_project_path('temp', debug_folder)
    return ensure_writable_directory(primary, fallback)


def get_dataset_faces_path(dataset_path='data/dataset/faces'):
    primary = resolve_project_path(dataset_path)
    return ensure_writable_directory(primary)

# ========================
# STORAGE OPTIMIZATION
# ========================

def cleanup_debug_folder(max_files=20, debug_folder="debug_images"):
    """
    Cleanup debug folder ketika jumlah file melebihi max_files.
    Hapus file paling lama (oldest first).
    
    Args:
        max_files: Maksimal file yang boleh dalam folder (default 20)
        debug_folder: Path ke debug folder
    
    Returns:
        dict: {"deleted": count, "remaining": count, "status": "success"}
    """
    try:
        folder = get_debug_folder_path(debug_folder)
        files = sorted(
            [p for p in folder.iterdir() if p.is_file() and p.suffix.lower() == '.jpg'],
            key=lambda p: p.stat().st_mtime
        )

        if len(files) <= max_files:
            return {"deleted": 0, "remaining": len(files), "status": "success", "folder": str(folder)}

        num_to_delete = len(files) - max_files
        deleted_count = 0
        for file_path in files[:num_to_delete]:
            try:
                file_path.unlink()
                deleted_count += 1
                logger.info(f"Deleted debug image: {file_path.name}")
            except Exception as e:
                logger.error(f"Failed to delete {file_path}: {e}")

        remaining = max(0, len(files) - deleted_count)
        logger.info(f"Cleanup complete: deleted {deleted_count} files, {remaining} remaining")
        return {"deleted": deleted_count, "remaining": remaining, "status": "success", "folder": str(folder)}
    
    except Exception as e:
        logger.error(f"Error in cleanup_debug_folder: {e}")
        return {"status": "error", "message": str(e)}


def save_debug_image(frame, debug_folder="debug_images"):
    """
    Save debug image dengan automatic cleanup jika folder penuh.
    
    Args:
        frame: OpenCV frame/image
        debug_folder: Path ke debug folder
    
    Returns:
        dict: {"status": "success", "filename": "...", "cleanup": {...}}
    """
    try:
        folder = get_debug_folder_path(debug_folder)
        
        # Create filename dengan timestamp
        timestamp = int(time.time() * 1000)
        filename = f"frame_{timestamp}.jpg"
        filepath = folder / filename
        
        # Save image
        success = cv2.imwrite(str(filepath), frame)
        
        if not success:
            logger.error(f"Failed to save debug image: {filepath}")
            return {"status": "error", "message": "Failed to write image", "folder": str(folder)}
        
        logger.debug(f"Saved debug image: {filename}")
        
        # Cleanup if needed (max 20 files)
        cleanup_result = cleanup_debug_folder(max_files=20, debug_folder=str(folder))
        
        return {
            "status": "success",
            "filename": filename,
            "filepath": str(filepath),
            "folder": str(folder),
            "cleanup": cleanup_result
        }
    
    except Exception as e:
        logger.error(f"Error saving debug image: {e}")
        return {"status": "error", "message": str(e)}


# ========================
# UNKNOWN FACES HANDLER
# ========================

def save_unknown_face(frame, name, dataset_path="data/dataset/faces"):
    """
    Simpan unknown face dengan nama ke dataset folder.
    
    Args:
        frame: OpenCV frame containing the face
        name: Nama orang yang akan disimpan
        dataset_path: Path ke dataset faces folder
    
    Returns:
        dict: {"status": "success/error", "filename": "...", "message": "..."}
    """
    try:
        # Validate name
        name = name.strip().upper()
        if not name or len(name) < 2:
            return {"status": "error", "message": "Name must be at least 2 characters"}
        
        # Remove invalid characters
        valid_name = "".join(c for c in name if c.isalnum() or c in (' ', '_', '-'))
        valid_name = valid_name.replace(' ', '_')
        
        if not valid_name:
            return {"status": "error", "message": "Invalid name characters"}
        
        folder = get_dataset_faces_path(dataset_path)
        
        # Create filename
        timestamp = int(time.time() * 1000)
        filename = f"{valid_name}_{timestamp}.jpg"
        filepath = folder / filename
        
        # Save image
        success = cv2.imwrite(str(filepath), frame)
        
        if not success:
            logger.error(f"Failed to save unknown face: {filepath}")
            return {"status": "error", "message": "Failed to write image", "folder": str(folder)}
        
        logger.info(f"Saved unknown face: {valid_name} -> {filename}")
        
        return {
            "status": "success",
            "name": valid_name,
            "filename": filename,
            "filepath": str(filepath),
            "folder": str(folder),
            "message": f"Face saved successfully as {valid_name}"
        }
    
    except Exception as e:
        logger.error(f"Error saving unknown face: {e}")
        return {"status": "error", "message": str(e)}


def get_unique_names(dataset_path="data/dataset/faces"):
    """
    Get list of unique names dari dataset (berdasarkan prefix filename).
    
    Args:
        dataset_path: Path ke dataset faces folder
    
    Returns:
        list: Unik names dari dataset
    """
    try:
        folder = Path(resolve_project_path(dataset_path))
        if not folder.exists():
            return []
        
        files = [p for p in folder.iterdir() if p.is_file() and p.suffix.lower() == '.jpg']
        
        # Extract names dari filename (sebelum underscore)
        # Format: NAME_timestamp.jpg atau nama.jpg
        names = set()
        for f in files:
            # Handle both "NAME_timestamp.jpg" dan "nama.jpg" formats
            name = f.stem.split('_')[0].upper()
            if name:
                names.add(name)
        
        return sorted(list(names))
    
    except Exception as e:
        logger.error(f"Error getting unique names: {e}")
        return []


def count_faces_in_dataset(dataset_path="data/dataset/faces"):
    """
    Count total faces dalam dataset.
    
    Returns:
        dict: {"total": count, "unique_names": count, "names": [...]}
    """
    try:
        folder = Path(resolve_project_path(dataset_path))
        if not folder.exists():
            return {"total": 0, "unique_names": 0, "names": []}
        
        files = [p for p in folder.iterdir() if p.is_file() and p.suffix.lower() == '.jpg']
        names = get_unique_names(dataset_path)
        
        return {
            "total": len(files),
            "unique_names": len(names),
            "names": names
        }
    
    except Exception as e:
        logger.error(f"Error counting dataset: {e}")
        return {"total": 0, "unique_names": 0, "names": []}


# ========================
# STORAGE INFO
# ========================

def get_storage_info():
    """
    Get storage information tentang debug images dan dataset.
    
    Returns:
        dict: Storage info termasuk debug images, dataset, etc
    """
    try:
        debug_folder = get_debug_folder_path('debug_images')
        files = [p for p in debug_folder.iterdir() if p.is_file() and p.suffix.lower() == '.jpg'] if debug_folder.exists() else []
        total_size = sum(p.stat().st_size for p in files)
        debug_info = {
            "folder": str(debug_folder),
            "exists": debug_folder.exists(),
            "count": len(files),
            "size_mb": round(total_size / (1024 * 1024), 2)
        }
        
        dataset_info = count_faces_in_dataset()
        dataset_info["folder"] = str(resolve_project_path('data', 'dataset', 'faces'))
        
        return {
            "debug_images": debug_info,
            "dataset": dataset_info,
            "status": "success"
        }
    
    except Exception as e:
        logger.error(f"Error getting storage info: {e}")
        return {"status": "error", "message": str(e)}
