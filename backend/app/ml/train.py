from __future__ import annotations

from pathlib import Path
from typing import Optional, Tuple

import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

from app.ml.preprocess import preprocess_many


def _normalize_dataset(df: pd.DataFrame) -> Tuple[pd.Series, pd.Series]:
    cols = {c.lower(): c for c in df.columns}

    label_col = None
    for candidate in ("label", "spam", "target", "class"):
        if candidate in cols:
            label_col = cols[candidate]
            break
    if label_col is None:
        raise ValueError("Dataset must contain a label column (e.g., 'label')")

    text_col = None
    for candidate in ("text", "message", "body", "email"):
        if candidate in cols:
            text_col = cols[candidate]
            break
    if text_col is None:
        raise ValueError("Dataset must contain a text column (e.g., 'text' or 'message')")

    y_raw = df[label_col]
    if y_raw.dtype == object:
        y = y_raw.astype(str).str.lower().map({"spam": 1, "ham": 0, "scam": 1, "safe": 0})
    else:
        y = y_raw

    y = y.astype(int)
    X = df[text_col].astype(str)
    return X, y


def train_model(
    spam_dataset_path: Path,
    feedback_dataset_path: Optional[Path] = None,
) -> tuple[TfidfVectorizer, LogisticRegression]:
    if not spam_dataset_path.exists():
        raise FileNotFoundError(f"Spam dataset not found at {spam_dataset_path}")

    df = pd.read_csv(spam_dataset_path)

    if feedback_dataset_path and feedback_dataset_path.exists():
        feedback_df = pd.read_csv(feedback_dataset_path)
        if len(feedback_df.index) > 0:
            df = pd.concat([df, feedback_df], ignore_index=True)

    X_raw, y = _normalize_dataset(df)
    X = preprocess_many(X_raw.tolist())

    vectorizer = TfidfVectorizer(lowercase=False)
    X_vec = vectorizer.fit_transform(X)

    model = LogisticRegression(max_iter=2000)
    model.fit(X_vec, y)

    return vectorizer, model


def train_and_save(
    spam_dataset_path: Path,
    vectorizer_path: Path,
    model_path: Path,
    feedback_dataset_path: Optional[Path] = None,
) -> None:
    vectorizer_path.parent.mkdir(parents=True, exist_ok=True)
    model_path.parent.mkdir(parents=True, exist_ok=True)

    vectorizer, model = train_model(
        spam_dataset_path=spam_dataset_path,
        feedback_dataset_path=feedback_dataset_path,
    )

    joblib.dump(vectorizer, vectorizer_path)
    joblib.dump(model, model_path)
