#!/usr/bin/env python3
"""
Face Recognition Main Application with Enhanced Debugging
Run this script to start the main face recognition application with comprehensive logging.
"""

import os
import sys
import signal
import logging

# Add project root to Python path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from src.ui.main import *  # Import everything from main.py
from training.utils import setup_logging, log_system_info
from config import DEBUG_CONFIG

def signal_handler(sig, frame):
    """Handle graceful shutdown"""
    logger = logging.getLogger('FaceRecognition')
    logger.info("Received shutdown signal, cleaning up...")
    # Cleanup will be handled in main.py
    sys.exit(0)

def main():
    # Setup logging first
    logger = setup_logging()

    # Setup signal handlers
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)

    # Log startup information
    logger.info("="*60)
    logger.info("FACE RECOGNITION APPLICATION STARTING")
    logger.info("="*60)

    # Log system information
    log_system_info(logger)

    # Log configuration
    logger.info("Application Configuration:")
    logger.info(f"  - Sources: {MAIN_CONFIG['sources']}")
    logger.info(f"  - Max Named Faces: {MAIN_CONFIG['MAX_NAMED_FACES']}")
    logger.info(f"  - Cooldown: {MAIN_CONFIG['COOLDOWN']}s")
    logger.info(f"  - Speak Delay: {MAIN_CONFIG['SPEAK_DELAY']}s")
    logger.info(f"  - Frame Skip: {FRAME_SKIP} (process every {FRAME_SKIP+1} frames)")
    logger.info(f"  - Max Faces Per Frame: {MAX_FACES_PER_FRAME}")

    try:
        logger.info("Starting main application loop...")
        logger.info("Press Ctrl+C to stop")

        # Run the main loop (imported from main.py)
        # This will run the while True loop

    except Exception as e:
        logger.error(f"Application failed: {e}", exc_info=True)
        sys.exit(1)

if __name__ == '__main__':
    main()