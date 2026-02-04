# Smart Email Threat Analyzer (Full Stack)

This project is a hybrid email risk assessment system:

- ML predicts spam likelihood (Logistic Regression + TF-IDF)
- Rule engines detect scam + phishing patterns
- A risk scorer combines signals into a final risk level with explainable reasons
- Continuous learning via user feedback + retraining

## Backend (FastAPI)

```bash
cd backend
python -m venv .venv
.venv\\Scripts\\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

## Frontend (React + Vite)

```bash
cd frontend
npm install
npm run dev
```

Frontend expects backend at `http://localhost:8000`.
