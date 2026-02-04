from __future__ import annotations

from fastapi import BackgroundTasks, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.config import FEEDBACK_DATASET_PATH
from app.ml.model import ensure_model_loaded, retrain_now
from app.schemas import (
    EmailAnalyzeRequest,
    EmailAnalyzeResponse,
    FeedbackRequest,
    FeedbackResponse,
    RetrainResponse,
)
from app.services.analyzer import analyze_email
from app.services.feedback import append_feedback

app = FastAPI(title="Smart Email Threat Analyzer")

# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # allow all (for deployment)
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def _startup() -> None:
    ensure_model_loaded()


@app.get("/api/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/api/analyze", response_model=EmailAnalyzeResponse)
def analyze(req: EmailAnalyzeRequest) -> EmailAnalyzeResponse:
    try:
        result = analyze_email(subject=req.subject, body=req.body)
    except FileNotFoundError as e:
        raise HTTPException(status_code=500, detail=str(e))

    return EmailAnalyzeResponse(
        spam_probability_percent=result.spam_probability_percent,
        threat_type=result.threat_type,
        risk_level=result.risk_level,
        reasons=result.reasons,
    )


@app.post("/api/feedback", response_model=FeedbackResponse)
def feedback(req: FeedbackRequest) -> FeedbackResponse:
    append_feedback(
        feedback_path=FEEDBACK_DATASET_PATH,
        subject=req.subject,
        body=req.body,
        label=req.label,
    )
    return FeedbackResponse(status="ok")


@app.post("/api/retrain", response_model=RetrainResponse)
def retrain(background_tasks: BackgroundTasks) -> RetrainResponse:
    background_tasks.add_task(retrain_now)
    return RetrainResponse(status="started")
