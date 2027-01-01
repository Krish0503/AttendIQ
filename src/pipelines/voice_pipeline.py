import hashlib
import io
import pickle
from importlib.resources import files
from pathlib import Path
from tempfile import TemporaryDirectory

import librosa
import numpy as np

import streamlit as st

# Resemblyzer 0.1.4's bundled pretrained.pt, verified against the wheel manifest.
_LEGACY_MODEL_SHA256 = "39373b86598fa3da9fcddee6142382efe09777e8d37dc9c0561f41f0070f134e"


@st.cache_resource
def load_voice_encoder():
    import torch
    from resemblyzer import VoiceEncoder

    try:
        return VoiceEncoder()
    except pickle.UnpicklingError:
        # New PyTorch releases reject pre-zip checkpoints in weights-only mode.
        # Only deserialize these exact package bytes, never a path supplied by a user.
        data = files("resemblyzer").joinpath("pretrained.pt").read_bytes()
        if hashlib.sha256(data).hexdigest() != _LEGACY_MODEL_SHA256:
            raise

        checkpoint = torch.load(io.BytesIO(data), map_location="cpu", weights_only=False)
        with TemporaryDirectory(prefix="attendiq-voice-") as folder:
            converted = Path(folder) / "weights.pt"
            torch.save({"model_state": checkpoint["model_state"]}, converted)
            return VoiceEncoder(weights_fpath=converted)


SAMPLE_RATE = 16000
MIN_SAMPLES = SAMPLE_RATE // 2
MAX_SECONDS = 180
MIN_SIMILARITY = 0.65


class RecordingError(ValueError):
    """A recording problem the user can fix by recording again."""


def _read_audio(audio_bytes):
    if not audio_bytes:
        raise RecordingError("Record some speech before continuing.")
    try:
        audio, _ = librosa.load(
            io.BytesIO(audio_bytes), sr=SAMPLE_RATE, mono=True, duration=MAX_SECONDS + 1
        )
    except Exception as exc:
        raise RecordingError("This recording couldn’t be opened. Record it again.") from exc
    if len(audio) > MAX_SECONDS * SAMPLE_RATE:
        raise RecordingError("Use a recording of three minutes or less.")
    if not np.isfinite(audio).all():
        raise RecordingError("This recording is damaged. Record it again.")
    if len(audio) < MIN_SAMPLES or np.max(np.abs(audio)) < 0.001:
        raise RecordingError(
            "No clear speech detected. Move closer to the microphone and try again."
        )
    return audio


def _encode(audio):
    # The encoder pads short input, so an empty VAD result can otherwise look like a match.
    if len(audio) < MIN_SAMPLES or np.max(np.abs(audio)) < 0.001:
        return None
    from resemblyzer import preprocess_wav

    speech = preprocess_wav(audio)
    if len(speech) < MIN_SAMPLES or not np.isfinite(speech).all():
        return None
    vector = load_voice_encoder().embed_utterance(speech)
    if vector.shape != (256,) or not np.isfinite(vector).all():
        return None
    return vector


def get_voice_embedding(audio_bytes):
    vector = _encode(_read_audio(audio_bytes))
    if vector is None:
        raise RecordingError(
            "No clear speech detected. Say your full name and “I am present” again."
        )
    return vector.tolist()


def identify_speaker(new_embedding, candidates_dict, threshold=MIN_SIMILARITY):
    if new_embedding is None or not candidates_dict:
        return None, 0.0
    # Resemblyzer returns unit vectors, so the dot product is cosine similarity.
    scores = [
        (sid, float(np.dot(new_embedding, vector))) for sid, vector in candidates_dict.items()
    ]
    sid, score = max(scores, key=lambda pair: pair[1])
    return (sid if score >= threshold else None), score


def process_bulk_audio(audio_bytes, candidates_dict, threshold=MIN_SIMILARITY):
    audio = _read_audio(audio_bytes)
    identified = {}
    for start, end in librosa.effects.split(audio, top_db=30):
        vector = _encode(audio[start:end])
        if vector is None:
            continue
        sid, score = identify_speaker(vector, candidates_dict, threshold)
        if sid is not None:
            identified[sid] = max(score, identified.get(sid, 0.0))
    return identified
