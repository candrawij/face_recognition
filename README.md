# Face Recognition Project

AI-powered face recognition system with anime character detection, REST API, and text-to-speech capabilities.

## Features
- Real-time face recognition using OpenCV and face_recognition
- Anime character classification with PyTorch
- Flask REST API for integration
- Text-to-speech with caching
- Modular architecture with separated virtual environments

## Project Structure
```
├── envs/                    # Virtual environments (core, ai, tts)
├── requirements/            # Separated requirements files
├── scripts/                 # Utility scripts and activation scripts
├── src/                     # Source code
│   ├── core/               # Core recognition modules
│   ├── api/                # API endpoints
│   └── ui/                 # User interface
├── training/               # AI training scripts
├── models/                 # Trained models
├── data/                   # Datasets
├── audio_cache/            # TTS audio cache
├── logs/                   # Application logs
└── docs/                   # Documentation
```

## Setup

1. Clone the repository
2. Run the launcher: `python launcher.py`
3. Select option 6 to setup all environments
4. Use other options to run specific components

## Environments

- **Core**: Face recognition and API (OpenCV, Flask)
- **AI**: Model training (PyTorch, torchvision)
- **TTS**: Text-to-speech (pyttsx3, torchaudio)

## Usage

Run `python launcher.py` and select from the menu options.

## Contributing

1. Create a feature branch
2. Make changes
3. Test with appropriate environment
4. Submit pull request