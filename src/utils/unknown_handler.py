"""
Handler untuk unknown faces dan storage optimization
"""

import os
import cv2
import logging
import time
from datetime import datetime
from pathlib import Path

logger = logging.getLogger('FaceRecognition.UnknownHandler')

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
        if not os.path.exists(debug_folder):
            os.makedirs(debug_folder, exist_ok=True)
            return {"deleted": 0, "remaining": 0, "status": "success"}
        
        # Get all JPG files
        files = [f for f in os.listdir(debug_folder) if f.endswith('.jpg')]
        
        if len(files) < max_files:
            return {"deleted": 0, "remaining": len(files), "status": "success"}
        
        # Sort by modification time (oldest first)
        file_paths = [os.path.join(debug_folder, f) for f in files]
        file_paths.sort(key=os.path.getmtime)
        
        # Calculate how many to delete
        num_to_delete = len(files) - max_files + 1
        files_to_delete = file_paths[:num_to_delete]
        
        # Delete files
        deleted_count = 0
        for file_path in files_to_delete:
            try:
                os.remove(file_path)
                logger.info(f"Deleted debug image: {os.path.basename(file_path)}")
                deleted_count += 1
            except Exception as e:
                logger.error(f"Failed to delete {file_path}: {e}")
        
        remaining = len(files) - deleted_count
        logger.info(f"Cleanup complete: deleted {deleted_count} files, {remaining} remaining")
        
        return {
            "deleted": deleted_count,
            "remaining": remaining,
            "status": "success"
        }
    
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
        # Ensure debug folder exists
        os.makedirs(debug_folder, exist_ok=True)
        
        # Create filename dengan timestamp
        timestamp = int(time.time() * 1000)
        filename = f"frame_{timestamp}.jpg"
        filepath = os.path.join(debug_folder, filename)
        
        # Save image
        success = cv2.imwrite(filepath, frame)
        
        if not success:
            logger.error(f"Failed to save debug image: {filepath}")
            return {"status": "error", "message": "Failed to write image"}
        
        logger.debug(f"Saved debug image: {filename}")
        
        # Cleanup if needed (max 20 files)
        cleanup_result = cleanup_debug_folder(max_files=20, debug_folder=debug_folder)
        
        return {
            "status": "success",
            "filename": filename,
            "filepath": filepath,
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
        
        # Ensure dataset path exists
        os.makedirs(dataset_path, exist_ok=True)
        
        # Create filename
        timestamp = int(time.time() * 1000)
        filename = f"{valid_name}_{timestamp}.jpg"
        filepath = os.path.join(dataset_path, filename)
        
        # Save image
        success = cv2.imwrite(filepath, frame)
        
        if not success:
            logger.error(f"Failed to save unknown face: {filepath}")
            return {"status": "error", "message": "Failed to write image"}
        
        logger.info(f"Saved unknown face: {valid_name} -> {filename}")
        
        return {
            "status": "success",
            "name": valid_name,
            "filename": filename,
            "filepath": filepath,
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
        if not os.path.exists(dataset_path):
            return []
        
        files = [f for f in os.listdir(dataset_path) if f.endswith('.jpg')]
        
        # Extract names dari filename (sebelum underscore)
        # Format: NAME_timestamp.jpg atau nama.jpg
        names = set()
        for f in files:
            # Handle both "NAME_timestamp.jpg" dan "nama.jpg" formats
            name = f.replace('.jpg', '').split('_')[0].upper()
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
        if not os.path.exists(dataset_path):
            return {"total": 0, "unique_names": 0, "names": []}
        
        files = [f for f in os.listdir(dataset_path) if f.endswith('.jpg')]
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
        debug_info = {
            "folder": "debug_images",
            "exists": os.path.exists("debug_images"),
            "count": 0,
            "size_mb": 0
        }
        
        if debug_info["exists"]:
            files = [f for f in os.listdir("debug_images") if f.endswith('.jpg')]
            debug_info["count"] = len(files)
            
            total_size = 0
            for f in files:
                filepath = os.path.join("debug_images", f)
                total_size += os.path.getsize(filepath)
            debug_info["size_mb"] = round(total_size / (1024 * 1024), 2)
        
        dataset_info = count_faces_in_dataset()
        dataset_info["folder"] = "data/dataset/faces"
        
        return {
            "debug_images": debug_info,
            "dataset": dataset_info,
            "status": "success"
        }
    
    except Exception as e:
        logger.error(f"Error getting storage info: {e}")
        return {"status": "error", "message": str(e)}
