# Face Mask Detection — Flask App

A simple web app that wraps the model from `mask_detection.ipynb` so a user can
upload a photo and get a prediction of whether the person is wearing a mask.



## 1. Install dependencies

```bash
pip install -r requirements.txt
```

## 2. Run the app

```bash
python app.py
```

Then open **http://127.0.0.1:5000**, upload a photo, and click "Predict".

## Project structure

```
app.py                  Flask app: loads model, handles upload + prediction
templates/index.html    Upload form + results page
static/style.css        Styling
static/uploads/         Uploaded images get saved here (auto-created)
requirements.txt        Python dependencies
mask_model.h5            <- you need to add this (see step 1)
```

## Notes

- The model expects **128×128 RGB** images, scaled to 0–1 — matching how the
  training data was built in the notebook (`Image.open(...).resize((128,
  128)).convert('RGB')`, then `/255`) . The app's `preprocess_image` function
  replicates that exactly.
- One thing worth flagging: the prediction cell in your notebook (`cell 36`)
  reads the image with `cv2.imread`, which loads in **BGR** order, then
  resizes it — but the training data was loaded with PIL in **RGB** order.
  That mismatch could quietly hurt accuracy at inference time. This Flask
  app uses PIL/RGB throughout (matching training) rather than reproducing
  that inconsistency, so predictions should be more reliable than the
  notebook's manual test cell.
- Labels: `1` = wearing a mask, `0` = not wearing a mask (matches how
  `with_mask_labels` / `without_mask_labels` were built in the notebook).
- This is a binary face-mask classifier, not a face detector — for best
  results, upload a photo where a face fills most of the frame (similar to
  the training images), rather than a wide shot of a scene.
- For production use, don't run with `debug=True`, set a real
  `app.secret_key`, and consider serving with `gunicorn` behind a proper web
  server.