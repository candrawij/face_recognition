import subprocess
import sys
import os

def print_menu():
    print("\n" + "="*50)
    print("🤖 FACE RECOGNITION PROJECT LAUNCHER")
    print("="*50)
    print("1. Run Main Application (Core Env)")
    print("2. Run Server API (Core Env)")
    print("3. Run Training (AI Env)")
    print("4. Preload TTS Cache (TTS Env)")
    print("5. Clear Cache")
    print("6. Setup Environments")
    print("7. Exit")
    print("="*50)

def get_env_python(env_dir):
    """Return the Python executable path for a virtual environment."""
    if os.name == 'nt':
        return os.path.join(env_dir, "Scripts", "python.exe")
    return os.path.join(env_dir, "bin", "python")


def run_with_env(env_name, script_path, *args):
    """Run script with specific virtual environment"""
    env_dir = os.path.join(os.getcwd(), "envs", env_name)
    env_python = get_env_python(env_dir)
    if not os.path.exists(env_python):
        print(f"❌ Environment '{env_name}' not found. Run option 6 first.")
        return

    cmd = [env_python, script_path] + list(args)
    try:
        subprocess.run(cmd, check=True)
    except subprocess.CalledProcessError as e:
        print(f"❌ Error running {script_path}: {e}")

def setup_environments():
    """Setup all virtual environments"""
    print("🔧 Setting up environments...")

    envs = {
        "core": "core.txt",
        "ai": "ai.txt",
        "tts": "tts.txt"
    }

    for env_name, req_file in envs.items():
        env_path = os.path.join(os.getcwd(), "envs", env_name)
        req_path = os.path.join(os.getcwd(), "requirements", req_file)

        if not os.path.exists(req_path):
            print(f"⚠️  Requirements file {req_path} not found, skipping {env_name}")
            continue

        print(f"📦 Creating {env_name} environment...")
        subprocess.run([sys.executable, "-m", "venv", env_path], check=True)

        # Install requirements
        python_exe = get_env_python(env_path)
        subprocess.run([python_exe, "-m", "pip", "install", "-r", req_path], check=True)

    print("✅ All environments setup complete!")

def clear_cache():
    """Clear all cache files"""
    cache_dirs = ["audio_cache", "temp", "__pycache__"]
    for cache_dir in cache_dirs:
        if os.path.exists(cache_dir):
            import shutil
            shutil.rmtree(cache_dir)
            print(f"🗑️  Cleared {cache_dir}")
    print("✅ Cache cleared!")

def main():
    while True:
        print_menu()
        try:
            choice = input("Select option (1-7): ").strip()

            if choice == "1":
                run_with_env("core", "src/ui/main.py")
            elif choice == "2":
                run_with_env("core", "scripts/run_server.py")
            elif choice == "3":
                print("📚 Training mode - using AI environment")
                print("Run your training scripts with: envs\\ai\\Scripts\\python.exe training/your_script.py")
                print("Or create training/train.py as your main training entry point.")
                input("Press Enter to return to menu...")
            elif choice == "4":
                run_with_env("tts", "scripts/preload_tts.py")
            elif choice == "5":
                clear_cache()
            elif choice == "6":
                setup_environments()
            elif choice == "7":
                print("👋 Goodbye!")
                break
            else:
                print("❌ Invalid choice. Please select 1-7.")

        except KeyboardInterrupt:
            print("\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"❌ Error: {e}")

if __name__ == "__main__":
    main()