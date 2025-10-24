import os
import sys
import json
from datetime import datetime
from typing import Any, Dict

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
if BASE_DIR not in sys.path:
    sys.path.append(BASE_DIR)

from ml.inference.enhanced_risk_model import EnhancedRiskModel  # type: ignore
from ml.training.dataset_builder import fetch_documents, build_dataset  # type: ignore

METRICS_PATH = os.path.join(os.path.dirname(__file__), '..', 'inference', 'saved_models', 'metrics.json')


def main(limit: int = 1000) -> None:
    docs = fetch_documents(limit=limit)
    X, y = build_dataset(docs)

    if not X:
        msg = {
            'trained_at': None,
            'n_docs': 0,
            'message': 'No documents found in MongoDB for training. Upload DPRs first.'
        }
        print(json.dumps(msg, indent=2))
        return

    model = EnhancedRiskModel()
    model.train(X, y)

    # Naive metrics: proportion of positive labels per category in training set
    metrics: Dict[str, Any] = {
        'trained_at': datetime.utcnow().isoformat() + 'Z',
        'n_docs': len(X),
        'label_distribution': {k: float(sum(v)) / max(len(v), 1) for k, v in y.items()},
        'models_dir': model.models_dir,
        'artifacts': {
            'preprocess': os.path.join(model.models_dir, 'preprocess.joblib'),
            'category_models': {k: os.path.join(model.models_dir, f'{k}_model.joblib') for k in model.RISK_CATEGORIES},
        }
    }

    os.makedirs(os.path.dirname(METRICS_PATH), exist_ok=True)
    with open(METRICS_PATH, 'w', encoding='utf-8') as f:
        json.dump(metrics, f, indent=2)

    print(json.dumps(metrics, indent=2))


if __name__ == '__main__':
    # Allow LIMIT via env var
    try:
        limit = int(os.environ.get('TRAIN_LIMIT', '1000'))
    except Exception:
        limit = 1000
    main(limit)
