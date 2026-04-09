import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[3]))

import os
import cv2
import pickle
import face_recognition

from project.config import DATASET_PATH, MODEL_FILE

# Updated paths to match your folder structure


def train_model():
    known_encodings = []
    known_labels = []

    print("[INFO] Training started...")

    # Check if dataset exists
    if not os.path.exists(DATASET_PATH):
        print(f"[ERROR] Dataset path '{DATASET_PATH}' not found.")
        return

    for student_folder in os.listdir(DATASET_PATH):
        student_path = os.path.join(DATASET_PATH, student_folder)

        if not os.path.isdir(student_path):
            continue

        print(f"[INFO] Processing {student_folder}")

        for image_name in os.listdir(student_path):
            image_path = os.path.join(student_path, image_name)

            image = cv2.imread(image_path)
            if image is None:
                continue

            rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            face_locations = face_recognition.face_locations(rgb_image)

            # Skip if no face or multiple faces
            if len(face_locations) != 1:
                continue

            encoding = face_recognition.face_encodings(
                rgb_image, face_locations
            )[0]

            known_encodings.append(encoding)
            known_labels.append(student_folder)

    # Save the encodings directly to the root directory
    with open(str(MODEL_FILE), "wb") as f:
        pickle.dump((known_encodings, known_labels), f)

    print(f"[SUCCESS] Model updated successfully!")
    print(f"[INFO] Total face samples trained: {len(known_encodings)}")


if __name__ == "__main__":
    train_model()