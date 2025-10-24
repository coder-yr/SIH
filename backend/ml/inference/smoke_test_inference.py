import os
from risk_inference import RiskModel

CUR_DIR = os.path.dirname(os.path.abspath(__file__))
MODELS_DIR = os.path.abspath(os.path.join(CUR_DIR, "..", "..", "..", "ai_models", "risk_models"))

rm = RiskModel(MODELS_DIR)

texts = [
    "budget overrun and delay without mitigation",
    "regulatory approval and mitigation plan in place",
    "environmental impact addressed, contingency prepared",
]

for t in texts:
    print("TEXT:", t)
    print(rm.predict(t))
    print("-"*60)
