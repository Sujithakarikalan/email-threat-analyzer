# Backend (FastAPI)

## Run

```bash
python -m venv .venv
.venv\\Scripts\\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

## APIs

- `POST /api/analyze`
- `POST /api/feedback`
- `POST /api/retrain`
