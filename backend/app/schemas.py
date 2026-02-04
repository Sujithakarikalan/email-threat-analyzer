from typing import List, Literal, Optional

from pydantic import BaseModel, Field


class EmailAnalyzeRequest(BaseModel):
    subject: Optional[str] = None
    body: str = Field(min_length=1)


class EmailAnalyzeResponse(BaseModel):
    spam_probability_percent: float
    threat_type: Literal["none", "scam", "phishing", "scam_and_phishing"]
    risk_level: Literal["Low", "High", "Critical"]
    reasons: List[str]


class FeedbackRequest(BaseModel):
    subject: Optional[str] = None
    body: str = Field(min_length=1)
    label: Literal["safe", "scam"]


class FeedbackResponse(BaseModel):
    status: Literal["ok"]


class RetrainResponse(BaseModel):
    status: Literal["started", "ok"]
