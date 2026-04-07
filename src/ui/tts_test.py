import pyttsx3
import os

# Initialize TTS engine
engine = pyttsx3.init()

# Set properties (optional)
engine.setProperty('rate', 180)  # Speed of speech
engine.setProperty('volume', 0.9)  # Volume level (0.0 to 1.0)

# Generate speech to file
output_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '..', 'data', 'audio_cache', 'output_clone.wav')
output_path = os.path.abspath(output_path)
os.makedirs(os.path.dirname(output_path), exist_ok=True)
engine.save_to_file("Hello Candra, welcome", output_path)
engine.runAndWait()

print("Selesai generate suara!")