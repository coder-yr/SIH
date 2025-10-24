import os
import random
import csv
from pathlib import Path

DATA_DIR = Path(__file__).parent / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)
OUT = DATA_DIR / "synthetic_risk.csv"

FINANCIAL = [
    "budget overrun", "cost escalation", "insufficient funds", "unrealistic budget",
]
SCHEDULE = [
    "delay", "tight deadline", "timeline slippage", "late milestones",
]
REGULATORY = [
    "regulatory approval", "compliance issue", "licensing pending", "legal clearance required",
]
ENVIRONMENTAL = [
    "environmental impact", "ecological risk", "EIA report pending", "pollution concerns",
]
MITIGATION = [
    "mitigation plan", "contingency", "risk reduction", "backup strategy",
]

NEUTRAL = [
    "the project will improve connectivity", "stakeholder meetings are planned",
    "resources are allocated", "design is finalized",
]

random.seed(42)

rows = [("text","financial","schedule","regulatory","environmental","mitigation","overall_score")]

# Generate 200 samples
for i in range(200):
    parts = []
    labels = {"financial":0, "schedule":0, "regulatory":0, "environmental":0, "mitigation":0}

    # Randomly include risks
    if random.random() < 0.4:
        parts.append(random.choice(FINANCIAL)); labels["financial"] = 1
    if random.random() < 0.4:
        parts.append(random.choice(SCHEDULE)); labels["schedule"] = 1
    if random.random() < 0.3:
        parts.append(random.choice(REGULATORY)); labels["regulatory"] = 1
    if random.random() < 0.3:
        parts.append(random.choice(ENVIRONMENTAL)); labels["environmental"] = 1

    # Occasionally add mitigation terms
    if random.random() < 0.5:
        parts.append(random.choice(MITIGATION)); labels["mitigation"] = 1

    # Add neutral content
    parts.append(random.choice(NEUTRAL))

    text = ". ".join(parts)

    # Synthesize overall score: more risks => higher score; mitigation reduces
    base = labels["financial"] + labels["schedule"] + labels["regulatory"] + labels["environmental"]
    score = base / 4.0
    if labels["mitigation"]:
        score *= 0.7
    # add small noise and clip
    score = max(0.0, min(1.0, score + random.uniform(-0.05, 0.05)))

    rows.append((text, labels["financial"], labels["schedule"], labels["regulatory"], labels["environmental"], labels["mitigation"], round(score,3)))

with open(OUT, "w", newline='', encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerows(rows)

print(f"Wrote synthetic dataset: {OUT}")
