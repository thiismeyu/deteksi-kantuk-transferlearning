import numpy as np
import tensorflow as tf
from huggingface_hub import hf_hub_download
from config import CLASS_NAMES

class DrowsinessPredictor:
    def __init__(self):
        self.model = None
        self.load_model()

    def load_model(self):
        print("[INFO] Load MobileNetV2...")

        model_path = hf_hub_download(
            repo_id="ayuuuuuuu/drowsiness-model",
            filename="MobileNetV2_after_finetune.h5"
        )

        self.model = tf.keras.models.load_model(model_path, compile=False)

        print("✅ Model siap")

    def predict(self, roi_input):
        try:
            prob = self.model.predict(roi_input, verbose=0)[0]
            idx = np.argmax(prob)

            return {
                "class_name": CLASS_NAMES[idx],
                "confidence": float(prob[idx])
            }

        except Exception as e:
            return {
                "class_name": "error",
                "confidence": 0.0,
                "error": str(e)
            }