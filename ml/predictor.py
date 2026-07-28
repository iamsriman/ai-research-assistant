import json
import os

MODEL_PATH = "models/tf_classifier.keras"
LABELS_PATH = "models/labels.json"

ENABLE_CLASSIFIER = (
    os.getenv("ENABLE_CLASSIFIER", "true").lower() == "true"
)

_model = None
_labels = None


def load_classifier():
    if not ENABLE_CLASSIFIER:
        raise RuntimeError("Classifier is disabled.")

    global _model, _labels

    if _model is None:
        import tensorflow as tf

        if not os.path.exists(MODEL_PATH):
            raise FileNotFoundError(
                "TensorFlow classifier not found. Train the model first."
            )

        _model = tf.keras.models.load_model(MODEL_PATH)

    if _labels is None:
        if not os.path.exists(LABELS_PATH):
            raise FileNotFoundError(
                "Classifier labels file not found."
            )

        with open(LABELS_PATH, "r", encoding="utf-8") as file:
            _labels = json.load(file)

    return _model, _labels


def predict_category(text: str):
    if not ENABLE_CLASSIFIER:
        raise RuntimeError("Classification is disabled in this deployment.")

    import tensorflow as tf

    if not text or not text.strip():
        raise ValueError("Document text is empty.")

    model, labels = load_classifier()

    text = text[:20000]

    input_tensor = tf.constant([text], dtype=tf.string)

    predictions = model(input_tensor, training=False).numpy()[0]

    predicted_index = int(tf.argmax(predictions).numpy())

    confidence = float(predictions[predicted_index])

    category = labels[str(predicted_index)]

    return {
        "category": category,
        "confidence": round(confidence, 4)
    }