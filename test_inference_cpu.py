# test_inference_cpu.py
import os
os.environ['CUDA_VISIBLE_DEVICES'] = ''  # force CPU usage

import json
import numpy as np
from tensorflow import keras
from PIL import Image

MODEL_PATH = r"C:\VTU\backend\models\captcha_model_best.keras"
INT_TO_CHAR = r"C:\VTU\backend\models\int_to_char.json"  # or char_to_int.json inverted
SAMPLE_IMG = r"C:\VTU\some_sample_captcha.png"  # point to any captcha image you have

print("Python:", os.sys.version)
import tensorflow as tf
print("TF:", tf.__version__, "Keras:", keras.__version__)
print("Using device:", tf.config.list_physical_devices())

# Load model
model = keras.models.load_model(MODEL_PATH, compile=False)
print("Model loaded.")

# Load char map
with open(INT_TO_CHAR, 'r', encoding='utf-8') as f:
    int_to_char = json.load(f)

def preprocess(path):
    img = Image.open(path).convert("L")  # grayscale if your pipeline expects it
    img = img.resize((80,160))  # adjust to model's input (width,height) used in training
    arr = np.asarray(img).astype(np.float32) / 255.0
    # expand dims for channels if model expects it
    if arr.ndim == 2:
        arr = np.expand_dims(arr, axis=-1)
    arr = np.expand_dims(arr, axis=0)  # batch
    return arr

x = preprocess(SAMPLE_IMG)
print("Input shape:", x.shape)

pred = model.predict(x)
print("Raw prediction shape:", pred.shape)  # expect (1, time_steps, num_classes)

# Greedy CTC-like decode (collapse repeats + remove blank index at last position)
blank_index = pred.shape[-1] - 1
argmax_seq = np.argmax(pred[0], axis=-1)
print("Argmax seq:", argmax_seq)

# collapse and remove blanks
collapsed = []
prev = None
for idx in argmax_seq:
    if idx == prev:
        continue
    prev = idx
    if idx != blank_index:
        collapsed.append(idx)
decoded = ''.join(int_to_char.get(str(i), '?') for i in collapsed)
print("Decoded (greedy collapse):", decoded)