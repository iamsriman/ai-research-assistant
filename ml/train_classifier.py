import json
import os

import pandas as pd
import tensorflow as tf
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from tensorflow.keras import layers


DATASET_PATH = "data/dataset/document_categories.csv"

MODEL_DIR = "models"
MODEL_PATH = os.path.join(
    MODEL_DIR,
    "tf_classifier.keras"
)

LABELS_PATH = os.path.join(
    MODEL_DIR,
    "labels.json"
)

MAX_TOKENS = 10000
SEQUENCE_LENGTH = 200


def train_model():
    os.makedirs(
        MODEL_DIR,
        exist_ok=True
    )

    # -------------------------
    # 1. Load dataset
    # -------------------------

    dataframe = pd.read_csv(
        DATASET_PATH
    )

    texts = (
        dataframe["text"]
        .astype(str)
        .values
    )

    labels = (
        dataframe["label"]
        .astype(str)
        .values
    )

    # -------------------------
    # 2. Encode labels
    # -------------------------

    label_encoder = LabelEncoder()

    encoded_labels = label_encoder.fit_transform(
        labels
    )

    number_of_classes = len(
        label_encoder.classes_
    )

    # -------------------------
    # 3. Train / test split
    # -------------------------

    X_train, X_test, y_train, y_test = train_test_split(
        texts,
        encoded_labels,
        test_size=0.25,
        random_state=42,
        stratify=encoded_labels
    )

    # -------------------------
    # 4. Text vectorization
    # -------------------------

    vectorizer = layers.TextVectorization(
        max_tokens=MAX_TOKENS,
        output_mode="int",
        output_sequence_length=SEQUENCE_LENGTH
    )

    vectorizer.adapt(
        X_train
    )

    # -------------------------
    # 5. TensorFlow model
    # -------------------------

    model = tf.keras.Sequential([
        layers.Input(
            shape=(1,),
            dtype=tf.string
        ),

        vectorizer,

        layers.Embedding(
            input_dim=MAX_TOKENS,
            output_dim=64
        ),

        layers.GlobalAveragePooling1D(),

        layers.Dense(
            128,
            activation="relu"
        ),

        layers.Dropout(0.3),

        layers.Dense(
            number_of_classes,
            activation="softmax"
        )
    ])

    model.compile(
        optimizer="adam",
        loss="sparse_categorical_crossentropy",
        metrics=["accuracy"]
    )

    model.summary()

    # -------------------------
    # 6. Train
    # -------------------------

    model.fit(
        X_train,
        y_train,
        validation_split=0.2,
        epochs=20,
        batch_size=4
    )

    # -------------------------
    # 7. Evaluate
    # -------------------------

    test_loss, test_accuracy = model.evaluate(
        X_test,
        y_test,
        verbose=0
    )

    print(
        f"Test accuracy: {test_accuracy:.4f}"
    )

    # -------------------------
    # 8. Save model
    # -------------------------

    model.save(
        MODEL_PATH
    )

    # Save category mapping
    labels_mapping = {
        str(index): label
        for index, label in enumerate(
            label_encoder.classes_
        )
    }

    with open(
        LABELS_PATH,
        "w",
        encoding="utf-8"
    ) as file:
        json.dump(
            labels_mapping,
            file,
            indent=2
        )

    print(
        f"Model saved: {MODEL_PATH}"
    )

    print(
        f"Labels saved: {LABELS_PATH}"
    )


if __name__ == "__main__":
    train_model()