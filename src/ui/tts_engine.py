import pyttsx3
import os
import time
import simpleaudio as sa

class TTSEngine:
    def __init__(self, voice_path=None):
        # voice_path is ignored for pyttsx3 (no custom voice support)
        self.voice_path = voice_path
        self.engine = pyttsx3.init()

        # Set properties (optional)
        self.engine.setProperty('rate', 180)  # Speed of speech
        self.engine.setProperty('volume', 0.9)  # Volume level (0.0 to 1.0)

        # Persistent cache folder
        self.cache_dir = os.path.join(
            os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
            'data',
            'audio_cache'
        )
        os.makedirs(self.cache_dir, exist_ok=True)

        # In-memory cache for quick access
        self.audio_cache = {}

        # Load existing cache files
        self._load_existing_cache()

    def _load_existing_cache(self):
        """Load existing WAV files from audio_cache folder"""
        if os.path.exists(self.cache_dir):
            for file in os.listdir(self.cache_dir):
                if file.endswith('.wav'):
                    name = os.path.splitext(file)[0].lower()
                    self.audio_cache[name] = os.path.join(self.cache_dir, file)
                    print(f"[CACHE] Loaded existing: {name}")

    def preload(self, names):
        """Pre-generate audio for common names"""
        print("[PRELOAD] Generating audio for common names...")
        for name in names:
            text = f"Hello {name}"
            cache_key = text.lower().strip()
            filename = os.path.join(self.cache_dir, f"{name}.wav")
            
            if not os.path.exists(filename):
                try:
                    self.engine.save_to_file(text, filename)
                    self.engine.runAndWait()
                    self.audio_cache[cache_key] = filename
                    print(f"[PRELOAD] Generated: {name}")
                except Exception as e:
                    print(f"[PRELOAD ERROR] {name}: {e}")
            else:
                print(f"[PRELOAD] Already exists: {name}")

    def load_manual_audio(self, name, wav_path):
        """Load custom audio file manually"""
        if os.path.exists(wav_path):
            cache_key = f"hello {name}".lower().strip()
            filename = os.path.join(self.cache_dir, f"{name}.wav")
            
            # Copy file to cache dir
            import shutil
            shutil.copy2(wav_path, filename)
            
            self.audio_cache[cache_key] = filename
            print(f"[MANUAL] Loaded custom audio for {name}")
        else:
            print(f"[ERROR] Manual audio file not found: {wav_path}")

    def speak(self, text):
        # Generate key cache berdasarkan text
        cache_key = text.lower().strip()
        filename = os.path.join(self.cache_dir, f"{cache_key.replace('hello ', '')}.wav")
        
        if cache_key not in self.audio_cache:
            # Generate audio baru dan simpan persistent
            try:
                self.engine.save_to_file(text, filename)
                self.engine.runAndWait()
                self.audio_cache[cache_key] = filename
                print(f"[CACHE] Generated and saved: {text}")
            except Exception as e:
                print(f"[TTS ERROR] Failed to generate: {e}")
                return
        
        # Play dari cache
        try:
            wave_obj = sa.WaveObject.from_wave_file(self.audio_cache[cache_key])
            play_obj = wave_obj.play()
            play_obj.wait_done()  # Tunggu selesai play
        except Exception as e:
            print(f"[TTS ERROR] Failed to play: {e}")
            # Jika play gagal, hapus dari cache
            if cache_key in self.audio_cache:
                try:
                    os.remove(self.audio_cache[cache_key])
                except:
                    pass
                del self.audio_cache[cache_key]
