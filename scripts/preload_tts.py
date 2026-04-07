#!/usr/bin/env python3
"""Preload TTS audio for the Face Recognition project.

This script generates WAV files for common greetings and stores them in the
persistent audio cache directory, so the main app does not block while starting.
"""

import os
import sys

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from config.config import TTS_CONFIG
from src.ui.tts_engine import TTSEngine


def main():
    names = TTS_CONFIG.get('preload_names', ["CANDRA", "EDI", "ARIF", "UNKNOWN"])
    engine = TTSEngine()
    print('Preloading TTS files for:', names)
    engine.preload(names)
    print('TTS preload complete.')


if __name__ == '__main__':
    main()
