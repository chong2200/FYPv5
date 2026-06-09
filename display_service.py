import os
import sys
import time
import random
import threading

import qrcode
from PIL import Image
from lib.waveshare_epd import epd7in3e

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
LIB_PATH = os.path.join(SCRIPT_DIR, "lib")
sys.path.append(LIB_PATH)

IMAGE_EXTENSIONS = (".jpg", ".jpeg", ".png", ".bmp", ".gif", ".tiff")
DEFAULT_REFRESH_SECONDS = 60


class DisplayService:
    """Thread-safe e-paper display control for the 7.3 inch E6 panel (epd7in3e)."""

    def __init__(self, image_folder, refresh_time=DEFAULT_REFRESH_SECONDS):
        self.image_folder = image_folder
        self.refresh_time = refresh_time
        self.rotation = 0
        self.last_display_time = time.time()
        self.last_selected_image = None
        self._lock = threading.Lock()
        self._stop_event = threading.Event()
        self._slideshow_thread = None
        self.epd = epd7in3e.EPD()
        self.epd.init()

    def _with_epd(self, action):
        with self._lock:
            return action()

    def fetch_image_files(self):
        if not os.path.isdir(self.image_folder):
            return []
        return [
            f
            for f in os.listdir(self.image_folder)
            if not f.startswith(".")
            and f.lower().endswith(IMAGE_EXTENSIONS)
        ]

    def select_random_image(self, images):
        if len(images) <= 1:
            return images[0]
        choices = [img for img in images if img != self.last_selected_image]
        if not choices:
            choices = images
        return random.choice(choices)

    def _show_image_file(self, filename):
        path = os.path.join(self.image_folder, filename)
        with Image.open(path) as pic:
            pic = pic.rotate(self.rotation)
            self.epd.display(self.epd.getbuffer(pic))
        self.last_display_time = time.time()
        self.last_selected_image = filename

    def display_message(self, message_file):
        def _action():
            path = os.path.join(SCRIPT_DIR, "messages", message_file)
            with Image.open(path) as img:
                img = img.rotate(self.rotation)
                self.epd.display(self.epd.getbuffer(img))

        self._with_epd(_action)

    def display_one(self, filename):
        def _action():
            self._show_image_file(filename)

        self._with_epd(_action)

    def clear_display(self):
        def _action():
            self.epd.init()
            self.epd.Clear()

        self._with_epd(_action)

    def display_qrcode(self, ip_address):
        def _action():
            url = f"http://{ip_address}:5000"
            qr = qrcode.QRCode(
                version=1,
                error_correction=qrcode.constants.ERROR_CORRECT_L,
                box_size=10,
                border=4,
            )
            qr.add_data(url)
            qr.make(fit=True)
            qr_img = qr.make_image(fill_color="black", back_color="white").convert(
                "RGB"
            )
            qr_img = qr_img.resize((400, 400))

            full_img = Image.new("RGB", (800, 480), color="white")
            qr_x = (full_img.width - qr_img.width) // 2
            qr_y = (full_img.height - qr_img.height) // 2
            full_img.paste(qr_img, (qr_x, qr_y))

            full_img = full_img.rotate(self.rotation)
            self.epd.display(self.epd.getbuffer(full_img))

        self._with_epd(_action)

    def _slideshow_loop(self):
        while not self._stop_event.is_set():
            images = self.fetch_image_files()
            if not images:
                time.sleep(1)
                continue

            elapsed = time.time() - self.last_display_time
            if elapsed < self.refresh_time:
                if self._stop_event.wait(timeout=min(5, self.refresh_time - elapsed)):
                    break
                continue

            random_image = self.select_random_image(images)

            def _action():
                print(f"Displaying new image: {random_image}")
                self._show_image_file(random_image)

            try:
                self._with_epd(_action)
            except Exception as e:
                print(f"Slideshow display error: {e}")
                time.sleep(5)

    def start_slideshow(self):
        images = self.fetch_image_files()
        if not images:
            self.display_message("no_valid_images.jpg")
            return False

        self.stop_slideshow()
        self._stop_event.clear()

        def _first():
            random_image = self.select_random_image(images)
            self._show_image_file(random_image)

        self._with_epd(_first)

        self._slideshow_thread = threading.Thread(
            target=self._slideshow_loop, daemon=True
        )
        self._slideshow_thread.start()
        return True

    def stop_slideshow(self):
        self._stop_event.set()
        if self._slideshow_thread and self._slideshow_thread.is_alive():
            self._slideshow_thread.join(timeout=30)
        self._slideshow_thread = None
        self._stop_event.clear()
