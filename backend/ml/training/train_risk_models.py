import argparse
import json
import os
from dataclasses import dataclass
from typing import List, Dict, Any

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.metrics import classification_report, roc_auc_score, mean_absolute_error
from sklearn.dummy import DummyClassifier
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
import joblib


@dataclass
class TrainConfig:
    output_dir: str
    test_size: float = 0.2
    random_state: int = 42
    max_features: int = 5000


RISK_LABELS = [
    "financial",
    "schedule",
    "regulatory",
    "environmental",
]


def load_dataset(path: str) -> pd.DataFrame:
    # Expect CSV with columns: text, financial, schedule, regulatory, environmental, mitigation, overall_score
    # Booleans as 0/1 for risk categories and mitigation; overall_score in [0,1]
    df = pd.read_csv(path)
    if "text" not in df.columns:
        raise ValueError("Dataset must contain a 'text' column")
    for col in RISK_LABELS + ["mitigation", "overall_score"]:
        if col not in df.columns:
            raise ValueError(f"Dataset missing required column: {col}")
    return df


def train_multilabel_classifiers(df: pd.DataFrame, cfg: TrainConfig, out_dir: str) -> Dict[str, Any]:
    results = {}
    X_train, X_test, y_train, y_test = train_test_split(
        df["text"], df[RISK_LABELS + ["mitigation"]], test_size=cfg.test_size, random_state=cfg.random_state
    )

    for label in RISK_LABELS + ["mitigation"]:
        ytr = y_train[label]
        # Choose classifier based on class diversity
        if hasattr(ytr, "nunique"):
            classes_n = int(ytr.nunique())
        else:
            classes_n = len(set(list(ytr)))

        if classes_n < 2:
            # Fallback to constant classifier when only one class is present
            const_val = int(ytr.iloc[0]) if hasattr(ytr, "iloc") else int(list(ytr)[0])
            clf = DummyClassifier(strategy="constant", constant=const_val)
        else:
            clf = LogisticRegression(max_iter=1000, solver="liblinear")

        pipe = Pipeline([
            ("tfidf", TfidfVectorizer(max_features=cfg.max_features, ngram_range=(1,2))),
            ("clf", clf),
        ])
        pipe.fit(X_train, ytr)
        y_pred = pipe.predict(X_test)
        # Predict proba if available, else synthesize from hard predictions
        try:
            y_prob = pipe.predict_proba(X_test)[:, 1]
        except Exception:
            y_prob = y_pred.astype(float)
        try:
            auc = roc_auc_score(y_test[label], y_prob)
        except Exception:
            auc = float("nan")
        report = classification_report(y_test[label], y_pred, output_dict=True, zero_division=0)

        model_path = os.path.join(out_dir, f"{label}_clf.joblib")
        joblib.dump(pipe, model_path)
        results[label] = {"auc": auc, "report": report, "model_path": model_path}

    return results


def train_regressor(df: pd.DataFrame, cfg: TrainConfig, out_dir: str) -> Dict[str, Any]:
    X_train, X_test, y_train, y_test = train_test_split(
        df["text"], df["overall_score"], test_size=cfg.test_size, random_state=cfg.random_state
    )

    pipe = Pipeline([
        ("tfidf", TfidfVectorizer(max_features=cfg.max_features, ngram_range=(1,2))),
        ("reg", Ridge(alpha=1.0)),
    ])
    pipe.fit(X_train, y_train)
    y_pred = pipe.predict(X_test)
    mae = mean_absolute_error(y_test, y_pred)

    model_path = os.path.join(out_dir, "overall_reg.joblib")
    joblib.dump(pipe, model_path)
    return {"mae": mae, "model_path": model_path}


def main():
    parser = argparse.ArgumentParser(description="Train risk classifiers and regressor")
    parser.add_argument("--dataset", required=True, help="Path to CSV dataset")
    parser.add_argument("--out", default=os.path.join("..", "..", "..", "ai_models", "risk_models"), help="Output dir")
    parser.add_argument("--max_features", type=int, default=5000)
    parser.add_argument("--test_size", type=float, default=0.2)
    args = parser.parse_args()

    out_dir = os.path.abspath(args.out)
    os.makedirs(out_dir, exist_ok=True)

    cfg = TrainConfig(output_dir=out_dir, max_features=args.max_features, test_size=args.test_size)
    df = load_dataset(args.dataset)

    cls_results = train_multilabel_classifiers(df, cfg, out_dir)
    reg_results = train_regressor(df, cfg, out_dir)

    summary = {
        "classifiers": cls_results,
        "regressor": reg_results,
        "out_dir": out_dir,
    }
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
