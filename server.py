"""
FastAPI Password Strength Prediction Server
Loads strength_model.pkl (Decision Tree) and classifies a password as Weak / Medium / Strong.
Run:  uvicorn server:app --reload      (default port 8000)
"""

import os
import pickle
import warnings

warnings.filterwarnings("ignore")

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import pandas as pd

app = FastAPI(title="Password Strength API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

print("Loading strength_model.pkl ...")
with open(os.path.join(BASE_DIR, "strength_model.pkl"), "rb") as f:
    model = pickle.load(f)
print("Server Ready")

FEATURES = ["length", "uppercase", "lowercase", "numeric", "special"]
LABELS = {0: "Weak", 1: "Medium", 2: "Strong"}
COLORS = {0: "#e74c3c", 1: "#f39c12", 2: "#2ecc71"}
SCORE_BY_CLASS = {0: 25, 1: 55, 2: 85}


class PasswordRequest(BaseModel):
    password: str


def analyse_password(password: str):
    return {
        "lowercase": sum(c.islower() for c in password),
        "uppercase": sum(c.isupper() for c in password),
        "special": sum(not c.isalnum() for c in password),
        "numeric": sum(c.isdigit() for c in password),
        "length": len(password),
    }


def predict_strength(password: str):
    if not password:
        return {"error": "empty password"}

    s = analyse_password(password)

    # Steps 2-4 of the assignment: extract features -> send to .pkl model -> get result
    row = pd.DataFrame(
        [[s["length"], s["uppercase"], s["lowercase"], s["numeric"], s["special"]]],
        columns=FEATURES,
    )
    cls = int(model.predict(row)[0])
    label = LABELS[cls]

    # Display score for the progress bar: class base + small bonus for extra length
    score = min(SCORE_BY_CLASS[cls] + min(max(s["length"] - 8, 0), 3) * 4, 100)

    tips = []
    if s["length"] < 12:
        tips.append("Use at least 12 characters" if s["length"] >= 8 else "Use at least 8 characters")
    if s["uppercase"] == 0:
        tips.append("Add uppercase letters (A-Z)")
    if s["lowercase"] == 0:
        tips.append("Add lowercase letters (a-z)")
    if s["numeric"] == 0:
        tips.append("Include numbers (0-9)")
    if s["special"] == 0:
        tips.append("Add special characters (!@#$…)")

    return {
        "score": score,
        "label": label,
        "color": COLORS[cls],
        "model_score": cls,
        "stats": s,
        "tips": tips,
    }


@app.get("/")
def root():
    return {"message": "Password Strength API running"}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/predict")
def predict(request: PasswordRequest):
    return predict_strength(request.password)
