import numpy as np

import streamlit as st
from src.database.db import get_all_students


@st.cache_resource
def load_dlib_models():
    import dlib
    import face_recognition_models

    detector = dlib.get_frontal_face_detector()

    sp = dlib.shape_predictor(face_recognition_models.pose_predictor_model_location())

    facerec = dlib.face_recognition_model_v1(
        face_recognition_models.face_recognition_model_location()
    )

    return detector, sp, facerec


def get_face_embeddings(image_np):
    detector, sp, facerec = load_dlib_models()
    faces = detector(image_np, 1)

    encodings = []

    for face in faces:
        shape = sp(image_np, face)
        face_descriptor = facerec.compute_face_descriptor(image_np, shape, 1)  # 128 embedding

        encodings.append(np.array(face_descriptor))
    return encodings


@st.cache_resource(ttl=300)
def get_trained_model():
    embeddings = {}
    for student in get_all_students():
        face = np.asarray(student.get("face_embedding"), dtype=float)
        if face.shape == (128,) and np.isfinite(face).all():
            embeddings[int(student["student_id"])] = face

    classifier = None
    if len(embeddings) >= 2:
        from sklearn.svm import SVC

        classifier = SVC(kernel="linear", class_weight="balanced")
        classifier.fit(list(embeddings.values()), list(embeddings))
    return classifier, embeddings


def train_classifier():
    get_trained_model.clear()
    _, embeddings = get_trained_model()
    return bool(embeddings)


def predict_attendance(class_image_np):
    encodings = get_face_embeddings(class_image_np)
    classifier, embeddings = get_trained_model()
    detected = {}
    for encoding in encodings:
        if not embeddings:
            break
        if classifier is None:
            student_id = next(iter(embeddings))
        else:
            student_id = int(classifier.predict([encoding])[0])
        if np.linalg.norm(embeddings[student_id] - encoding) <= 0.6:
            detected[student_id] = True
    return detected, sorted(embeddings), len(encodings)
