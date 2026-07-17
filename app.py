"""
Flask web app for the face-mask detection model.

Loads a trained Keras model (saved from Untitled8.ipynb as mask_model.h5)
and lets a user upload an image through a browser to check whether the
person in the photo is wearing a mask.

Run with:
    python app.py
Then open http://127.0.0.1:5000 in a browser.
"""

import os
import uuid

import numpy as np
from flask import Flask, render_template, request, url_for, flash
from PIL import Image
from tensorflow.keras.models import load_model

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

MODEL_PATH = os.environ.get("MODEL_PATH", "mask_model.h5")
UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static", "uploads")
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "bmp", "gif", "webp"}
IMG_SIZE = (128, 128)  # the model was trained on 128x128 images

# Labels match how the notebook built the training set:
# with_mask images were labeled 1, without_mask images were labeled 0
CLASS_NAMES = {0: "without_mask", 1: "with_mask"}

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app = Flask(__name__)
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024  # 10 MB upload limit
app.secret_key = "change-this-secret-key"  # needed for flash messages

# ---------------------------------------------------------------------------
# Load the model once at startup
# ---------------------------------------------------------------------------

print(f"Loading model from '{MODEL_PATH}' ...")
model = load_model(MODEL_PATH)
print("Model loaded.")


def allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def preprocess_image(image_path: str) -> np.ndarray:
    """Load an image file and turn it into the (1, 128, 128, 3) array the model expects.

    Uses PIL + RGB to match how the training data was built in the notebook
    (Image.open(...).resize((128,128)).convert('RGB')).
    """
    img = Image.open(image_path).convert("RGB")
    img = img.resize(IMG_SIZE)
    arr = np.array(img).astype("float32") / 255.0
    arr = np.expand_dims(arr, axis=0)  # add batch dimension
    return arr


@app.route("/", methods=["GET"])
def index():
    return render_template("index.html")


@app.route("/predict", methods=["POST"])
def predict():
    if "file" not in request.files:
        flash("No file part in the request.")
        return render_template("index.html")

    file = request.files["file"]

    if file.filename == "":
        flash("No file selected.")
        return render_template("index.html")

    if not allowed_file(file.filename):
        flash("Unsupported file type. Please upload a PNG, JPG, JPEG, BMP, GIF or WEBP image.")
        return render_template("index.html")

    # Save uploaded image
    ext = file.filename.rsplit(".", 1)[1].lower()
    unique_name = f"{uuid.uuid4().hex}.{ext}"
    save_path = os.path.join(app.config["UPLOAD_FOLDER"], unique_name)
    file.save(save_path)

    # Preprocess image
    x = preprocess_image(save_path)

    # Predict
    probability = float(model.predict(x, verbose=0)[0][0])

    print(f"Raw Probability: {probability:.4f}")

    # ------------------------------------------------------------------
    # CHANGE THIS BLOCK IF LABELS ARE REVERSED
    # ------------------------------------------------------------------

    if probability >= 0.5:
        predicted_label = "with_mask"
        is_wearing_mask = True
        confidence = probability * 100
    else:
        predicted_label = "without_mask"
        is_wearing_mask = False
        confidence = (1 - probability) * 100

    # ------------------------------------------------------------------

    image_url = url_for("static", filename=f"uploads/{unique_name}")

    return render_template(
        "index.html",
        prediction=predicted_label,
        is_wearing_mask=is_wearing_mask,
        confidence=round(confidence, 2),
        probability=round(probability, 4),
        image_url=image_url,
    )


if __name__ == "__main__":
    app.run(debug=True)