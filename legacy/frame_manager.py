# Legacy entry point for SD-card-based updates (upstream eInkFrame).
# Not compatible with the Web UI build without restoring display_manager.py.

import os
import shutil
import sys

SCRIPT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, SCRIPT_DIR)

from image_converter import ImageConverter

PIC_PATH = os.path.join(SCRIPT_DIR, "pic")


if __name__ == "__main__":
    sd_path = sys.argv[1]
    refresh_time = int(sys.argv[2])
    print(f"Legacy frame_manager: SD={sd_path}, refresh={refresh_time}s")
    print("Use web_server.py for the integrated Web UI project.")

    if os.path.exists(PIC_PATH):
        shutil.rmtree(PIC_PATH)
    os.makedirs(PIC_PATH)

    image_converter = ImageConverter(source_dir=sd_path, output_dir=PIC_PATH)
    image_converter.process_images()
