import os
import joblib
from typing import Dict, Any

LABELS = ["financial", "schedule", "regulatory", "environmental"]

class RiskModel:
    def __init__(self, models_dir: str):
        self.models_dir = models_dir
        self.clf = {}
        for label in LABELS + ["mitigation"]:
            path = os.path.join(models_dir, f"{label}_clf.joblib")
            if os.path.exists(path):
                self.clf[label] = joblib.load(path)
        reg_path = os.path.join(models_dir, "overall_reg.joblib")
        self.reg = joblib.load(reg_path) if os.path.exists(reg_path) else None
        if not self.clf and self.reg is None:
            raise FileNotFoundError(f"No models found in {models_dir}")

    def predict(self, text: str) -> Dict[str, Any]:
        result: Dict[str, Any] = {"probs": {}, "mitigation_prob": None, "overall_score": None}
        for label, model in self.clf.items():
            try:
                prob = float(model.predict_proba([text])[:,1][0])
            except Exception:
                # Fall back to hard prediction if proba not available
                prob = float(model.predict([text])[0])
            if label == "mitigation":
                result["mitigation_prob"] = prob
            else:
                result["probs"][label] = prob
        if self.reg is not None:
            try:
                score = float(self.reg.predict([text])[0])
            except Exception:
                score = None
            if score is not None:
                score = max(0.0, min(1.0, score))
            result["overall_score"] = score
        return result
