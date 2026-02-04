import re
from typing import List, Tuple

_PAYMENT_RE = re.compile(
    r"\b(fee|payment|pay|deposit|registration\s*fee|processing\s*fee|upi|bank\s*transfer|wire\s*transfer)\b",
    re.IGNORECASE,
)
_REWARD_RE = re.compile(r"\b(congratulations|selected|winner|reward|prize|gift|claim)\b", re.IGNORECASE)
_OFFER_RE = re.compile(
    r"\b(job\s*offer|offer\s*letter|internship|hiring|work\s*from\s*home|urgent\s*hiring|placement)\b",
    re.IGNORECASE,
)


def detect_scam(subject: str, body: str) -> Tuple[bool, List[str]]:
    text = f"{subject}\n{body}".strip()
    reasons: List[str] = []

    if _PAYMENT_RE.search(text):
        reasons.append("payment request detected")
    if _REWARD_RE.search(text):
        reasons.append("reward/claim language identified")
    if _OFFER_RE.search(text):
        reasons.append("offer-based job/internship language detected")

    return (len(reasons) > 0), reasons
