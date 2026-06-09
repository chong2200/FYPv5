import os
import sys
import time
import subprocess
import signal
import gpiozero

USERNAME = os.getenv("SUDO_USER") or os.getenv("USER")
SD_MOUNT_BASE = f"/media/{USERNAME}"
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
IMAGE_PROCESSING_SCRIPT = os.path.join(SCRIPT_DIR, "frame_manager.py")
process = None
sd_was_removed = False


def get_refresh_time(sd_path, filename="refresh_time.txt"):
    file_path = os.path.join(sd_path, filename)
    if os.path.exists(file_path):
        try:
            with open(file_path, "r") as f:
                number = f.read().strip()
                if number.isdigit():
                    return int(number)
                print(f"Invalid number in {filename}, defaulting to 600")
                return 600
        except Exception as e:
            print(f"Error reading {filename}: {e}")
            return 600
    print(f"{filename} not found, defaulting to 600")
    return 600


def start_frame_manager(sd_path):
    global process
    if process is not None and process.poll() is None:
        print("Stopping existing image processing script...")
        process.send_signal(signal.SIGTERM)
        process.wait()

    refresh_time_sec = get_refresh_time(sd_path)
    print(f"Starting image processing script with path {sd_path}...")
    process = subprocess.Popen(
        ["python3", IMAGE_PROCESSING_SCRIPT, sd_path, str(refresh_time_sec)],
        stdout=sys.stdout,
        stderr=sys.stderr,
        text=True,
    )


def monitor_sd_card():
    global process, sd_was_removed
    sd_inserted = False

    while True:
        try:
            items = os.listdir(SD_MOUNT_BASE)
            valid_dirs = [
                item
                for item in items
                if os.path.isdir(os.path.join(SD_MOUNT_BASE, item))
            ]

            if valid_dirs:
                sd_path = os.path.join(SD_MOUNT_BASE, valid_dirs[0])
                if not sd_inserted or sd_was_removed:
                    start_frame_manager(sd_path)
                    sd_inserted = True
                    sd_was_removed = False
            else:
                if sd_inserted:
                    sd_inserted = False
                    sd_was_removed = True
        except Exception as e:
            print(f"Error monitoring SD card: {e}")

        time.sleep(2)


if __name__ == "__main__":
    monitor_sd_card()
