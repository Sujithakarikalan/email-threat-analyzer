from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]

DATA_DIR = BASE_DIR / "data"
MODELS_DIR = BASE_DIR / "models"

SPAM_DATASET_PATH = DATA_DIR / "spam.csv"
FEEDBACK_DATASET_PATH = DATA_DIR / "feedback.csv"

VECTORIZER_PATH = MODELS_DIR / "tfidf_vectorizer.joblib"
MODEL_PATH = MODELS_DIR / "logreg_spam_model.joblib"
