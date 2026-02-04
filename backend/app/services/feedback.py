from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

import pandas as pd


def append_feedback(feedback_path: Path, subject: str | None, body: str, label: str) -> None:
    feedback_path.parent.mkdir(parents=True, exist_ok=True)

    y = 0 if label == "safe" else 1

    row = {
        "text": f"{subject or ''}\n{body}".strip(),
        "label": y,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }

    if feedback_path.exists():
        df = pd.read_csv(feedback_path)
        df = pd.concat([df, pd.DataFrame([row])], ignore_index=True)
    else:
        df = pd.DataFrame([row])

    df.to_csv(feedback_path, index=False)
