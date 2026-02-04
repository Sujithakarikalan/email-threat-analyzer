from __future__ import annotations

from dataclasses import dataclass
from typing import List, Literal

from app.ml.model import predict_spam_probability
from app.rules.phishing import detect_phishing
from app.rules.scam import detect_scam

ThreatType = Literal["none", "scam", "phishing", "scam_and_phishing"]
RiskLevel = Literal["Low", "High", "Critical"]


@dataclass
class AnalysisResult:
    spam_probability_percent: float
    threat_type: ThreatType
    risk_level: RiskLevel
    reasons: List[str]


def _risk_level(spam_prob: float, scam: bool, phishing: bool) -> RiskLevel:
    if phishing and spam_prob >= 0.30:
        return "Critical"
    if phishing:
        return "High"
    if scam and spam_prob >= 0.50:
        return "High"
    if spam_prob >= 0.85:
        return "High"
    return "Low"


def analyze_email(subject: str | None, body: str) -> AnalysisResult:
    subject = subject or ""
    text = f"{subject}\n{body}".strip()

    spam_prob = predict_spam_probability(text)

    scam, scam_reasons = detect_scam(subject, body)
    phishing, phishing_reasons = detect_phishing(subject, body)

    if scam and phishing:
        threat_type: ThreatType = "scam_and_phishing"
    elif phishing:
        threat_type = "phishing"
    elif scam:
        threat_type = "scam"
    else:
        threat_type = "none"

    reasons: List[str] = []

    spam_percent = round(spam_prob * 100.0, 2)
    if spam_prob >= 0.70:
        reasons.append("high spam probability")
    elif spam_prob >= 0.40:
        reasons.append("moderate spam probability")

    reasons.extend(scam_reasons)
    reasons.extend(phishing_reasons)

    risk = _risk_level(spam_prob, scam=scam, phishing=phishing)

    if len(reasons) == 0:
        reasons.append("no strong spam/scam/phishing indicators detected")

    return AnalysisResult(
        spam_probability_percent=spam_percent,
        threat_type=threat_type,
        risk_level=risk,
        reasons=reasons,
    )
