import re
from typing import List, Tuple

_CREDENTIAL_RE = re.compile(
    r"\b(password|otp|one\s*time\s*password|login|sign\s*in|verify\s*account|update\s*password|credentials)\b",
    re.IGNORECASE,
)
_URGENCY_RE = re.compile(
    r"\b(urgent|immediately|within\s*(24|48)\s*hours|act\s*now|last\s*chance|account\s*will\s*be\s*locked)\b",
    re.IGNORECASE,
)
_IMPERSONATION_RE = re.compile(
    r"\b(bank|microsoft|google|paypal|amazon|it\s*support|hr\s*team|security\s*team)\b",
    re.IGNORECASE,
)
_LINK_RE = re.compile(r"https?://\S+", re.IGNORECASE)
_SHORTENER_RE = re.compile(r"https?://(bit\.ly|tinyurl\.com|t\.co)/\S+", re.IGNORECASE)


def detect_phishing(subject: str, body: str) -> Tuple[bool, List[str]]:
    text = f"{subject}\n{body}".strip()
    reasons: List[str] = []

    if _CREDENTIAL_RE.search(text):
        reasons.append("credential request detected")
    if _URGENCY_RE.search(text):
        reasons.append("urgent language identified")
    if _IMPERSONATION_RE.search(text):
        reasons.append("possible impersonation indicators found")

    if _LINK_RE.search(text):
        reasons.append("suspicious link detected")

    if _SHORTENER_RE.search(text):
        reasons.append("link shortener detected")

    return (len(reasons) > 0), reasons
