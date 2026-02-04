import re
from functools import lru_cache
from typing import Iterable, List

from nltk.stem import PorterStemmer
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS

_TOKEN_RE = re.compile(r"[a-zA-Z]+")


@lru_cache(maxsize=1)
def _stemmer() -> PorterStemmer:
    return PorterStemmer()


def _tokenize(text: str) -> List[str]:
    return _TOKEN_RE.findall(text.lower())


def preprocess_text(text: str) -> str:
    tokens = _tokenize(text)
    filtered = [t for t in tokens if t not in ENGLISH_STOP_WORDS]
    stem = _stemmer()
    stemmed = [stem.stem(t) for t in filtered]
    return " ".join(stemmed)


def preprocess_many(texts: Iterable[str]) -> List[str]:
    return [preprocess_text(t) for t in texts]
