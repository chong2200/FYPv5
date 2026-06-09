import os
import socket

from flask import (
    Flask,
    redirect,
    render_template,
    request,
    send_from_directory,
    url_for,
)
from werkzeug.utils import secure_filename

from display_service import DEFAULT_REFRESH_SECONDS, DisplayService
from image_converter import ImageConverter

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PIC_PATH = os.path.join(SCRIPT_DIR, "pic")
os.makedirs(PIC_PATH, exist_ok=True)

display = DisplayService(image_folder=PIC_PATH, refresh_time=DEFAULT_REFRESH_SECONDS)

app = Flask(__name__)
app.config["UPLOAD_FOLDER"] = PIC_PATH
app.config["ALLOWED_EXTENSIONS"] = {"png", "jpg", "jpeg"}
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "change-me-in-production")


def allowed_file(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in app.config["ALLOWED_EXTENSIONS"]
    )


def get_pi_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        return s.getsockname()[0]
    finally:
        s.close()


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        file = request.files.get("file")
        if file and file.filename:
            filename = secure_filename(file.filename)
            if not allowed_file(filename):
                return redirect(url_for("index"))
            file.save(os.path.join(app.config["UPLOAD_FOLDER"], filename))
            converter = ImageConverter(
                source_dir=PIC_PATH, output_dir=PIC_PATH
            )
            converter.process_single_file(filename)
        return redirect(url_for("index"))

    images = sorted(
        f
        for f in os.listdir(app.config["UPLOAD_FOLDER"])
        if allowed_file(f) and os.path.isfile(os.path.join(PIC_PATH, f))
    )
    return render_template("index.html", images=images)


@app.route("/start-display")
def start_display():
    display.start_slideshow()
    return redirect(url_for("index"))


@app.route("/reset-display")
def reset_display():
    display.stop_slideshow()
    display.display_qrcode(get_pi_ip())
    return redirect(url_for("index"))


@app.route("/delete-image/<filename>", methods=["POST"])
def delete_image(filename):
    safe_name = secure_filename(filename)
    path = os.path.join(app.config["UPLOAD_FOLDER"], safe_name)
    if os.path.isfile(path):
        os.remove(path)
    return redirect(url_for("index"))


@app.route("/images/<filename>")
def uploaded_file(filename):
    return send_from_directory(app.config["UPLOAD_FOLDER"], secure_filename(filename))


@app.route("/select-image")
def select_image():
    image_name = request.args.get("image")
    if image_name:
        display.stop_slideshow()
        display.display_one(secure_filename(image_name))
    return "", 204


if __name__ == "__main__":
    ip_address = get_pi_ip()
    display.display_qrcode(ip_address)
    app.run(host="0.0.0.0", port=5000)
