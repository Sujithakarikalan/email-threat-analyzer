from __future__ import annotations

from dataclasses import dataclass
from threading import Lock
from typing import Optional

import joblib

from app.config import FEEDBACK_DATASET_PATH, MODEL_PATH, SPAM_DATASET_PATH, VECTORIZER_PATH
from app.ml.preprocess import preprocess_text
from app.ml.train import train_and_save


@dataclass
class SpamModelArtifacts:
    vectorizer: object
    model: object


_artifacts: Optional[SpamModelArtifacts] = None
_lock = Lock()


def ensure_model_loaded() -> SpamModelArtifacts:
    global _artifacts

    with _lock:
        if _artifacts is not None:
            return _artifacts

        if not MODEL_PATH.exists() or not VECTORIZER_PATH.exists():
            train_and_save(
                spam_dataset_path=SPAM_DATASET_PATH,
                feedback_dataset_path=FEEDBACK_DATASET_PATH,
                vectorizer_path=VECTORIZER_PATH,
                model_path=MODEL_PATH,
            )

        vectorizer = joblib.load(VECTORIZER_PATH)
        model = joblib.load(MODEL_PATH)
        _artifacts = SpamModelArtifacts(vectorizer=vectorizer, model=model)
        return _artifacts


def predict_spam_probability(text: str) -> float:
    artifacts = ensure_model_loaded()

    processed = preprocess_text(text)
    X = artifacts.vectorizer.transform([processed])
    proba = artifacts.model.predict_proba(X)[0][1]
    return float(proba)


def retrain_now() -> None:
    global _artifacts

    with _lock:
        train_and_save(
            spam_dataset_path=SPAM_DATASET_PATH,
            feedback_dataset_path=FEEDBACK_DATASET_PATH,
            vectorizer_path=VECTORIZER_PATH,
            model_path=MODEL_PATH,
        )
        vectorizer = joblib.load(VECTORIZER_PATH)
        model = joblib.load(MODEL_PATH)
        _artifacts = SpamModelArtifacts(vectorizer=vectorizer, model=model)
