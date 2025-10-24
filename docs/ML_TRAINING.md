# ML Training for Risk Prediction

This document describes how to train simple classification/regression models for DPR risk scoring.

## Dataset format

CSV with columns:
- text: string
- financial, schedule, regulatory, environmental: 0/1 labels per category
- mitigation: 0/1 indicating mitigation language present
- overall_score: float in [0,1]

Example row:
```
text,financial,schedule,regulatory,environmental,mitigation,overall_score
"budget overrun and timeline slippage without mitigation",1,1,0,0,0,0.9
```

## Quick start (synthetic data)

1) Create synthetic dataset
```
python backend/ml/training/generate_synthetic_risk_dataset.py
```

2) Install training deps
```
pip install -r backend/ml/requirements.txt
```

3) Train models
```
python backend/ml/training/train_risk_models.py --dataset backend/ml/training/data/synthetic_risk.csv --out ai_models/risk_models --max_features 2000 --test_size 0.25
```

4) Run inference smoke test
```
python backend/ml/inference/smoke_test_inference.py
```

## Notes
- Models are intentionally lightweight (TF-IDF + LogisticRegression/Ridge) for fast iteration.
- Production can upgrade to transformer encoders or fine-tuned models once labeled data is available.
- Backend integration can detect models and use them if present, with safe fallback to heuristic NLP.
