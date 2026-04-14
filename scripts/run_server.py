#!/usr/bin/env python3
"""
Face Recognition Server with Enhanced Debugging
Run this script to start the server with comprehensive logging and performance monitoring.
"""

import os
import sys
import logging

# Add project root to Python path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from src.api.server import app
from src.utils.utils import setup_logging, log_system_info
from config.config import DEBUG_CONFIG

def main():
    # Setup logging
    logger = setup_logging()

    # Log startup information
    logger.info("="*60)
    logger.info("FACE RECOGNITION SERVER STARTING")
    logger.info("="*60)

    # Log system information
    log_system_info(logger)

    # Log configuration
    logger.info("Configuration:")
    logger.info(f"  - Log Level: {DEBUG_CONFIG['log_level']}")
    logger.info(f"  - Performance Timing: {DEBUG_CONFIG['enable_performance_timing']}")
    logger.info(f"  - CPU Monitoring: {DEBUG_CONFIG['enable_cpu_monitoring']}")
    logger.info(f"  - Thresholds: {DEBUG_CONFIG['performance_thresholds']}")

    try:
        logger.info("Starting Flask server on http://0.0.0.0:5000")
        logger.info("Press Ctrl+C to stop")
        app.run(host='0.0.0.0', port=5000, debug=False, threaded=False, use_reloader=False)  # safer, quieter runtime
    except KeyboardInterrupt:
        logger.info("Server stopped by user")
    except Exception as e:
        logger.error(f"Server failed to start: {e}", exc_info=True)
        sys.exit(1)

if __name__ == '__main__':
    main()