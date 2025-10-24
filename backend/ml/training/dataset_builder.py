import os
import sys
import re
from typing import Any, Dict, List, Tuple

# Ensure backend package imports work when running this script directly
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
if BASE_DIR not in sys.path:
    sys.path.append(BASE_DIR)

from app.core.config import settings  # type: ignore
from app.services.finance_service import FinanceService  # type: ignore

try:
    from pymongo import MongoClient  # type: ignore
except Exception:  # pragma: no cover
    MongoClient = None  # type: ignore


def _num_from_text(text: str) -> float:
    if not text:
        return 0.0
    # naive number extractor with crore/lakh handling
    m = re.search(r"(\d+(?:\.\d+)?)\s*(crore|cr|lakh|lac|million|mn)?", text.lower())
    if not m:
        return 0.0
    val = float(m.group(1))
    unit = (m.group(2) or '').lower()
    if unit in ('crore', 'cr'):
        return val * 1e7
    if unit in ('lakh', 'lac'):
        return val * 1e5
    if unit in ('million', 'mn'):
        return val * 1e6
    return val


def _duration_from_text(text: str) -> float:
    if not text:
        return 0.0
    m = re.search(r"(\d{1,3})\s*(months|month|mons|mths)", text.lower())
    if m:
        return float(m.group(1))
    m = re.search(r"(\d{1,2})\s*(years|year|yrs|yr)", text.lower())
    if m:
        return float(m.group(1)) * 12.0
    return 0.0


def _make_risk_factors(text_lower: str, finance: Dict[str, Any]) -> List[Dict[str, Any]]:
    factors: List[Dict[str, Any]] = []
    if finance and not finance.get('boq_found'):
        factors.append({'description': 'BOQ missing', 'severity': 'high'})
    if finance and float(finance.get('unit_rate_coverage') or 0.0) < 0.6:
        factors.append({'description': 'Low unit rate coverage', 'severity': 'medium'})
    if any(k in text_lower for k in ['land acquisition', 'monsoon', 'flood', 'hilly', 'terrain', 'landslide']):
        factors.append({'description': 'Site/terrain risks', 'severity': 'medium'})
    if any(k in text_lower for k in ['permit', 'license', 'licence', 'clearance', 'approval', 'consent']):
        factors.append({'description': 'Regulatory dependencies', 'severity': 'medium'})
    if any(k in text_lower for k in ['shortage', 'scarcity', 'unavailability', 'procurement delays', 'labour shortage']):
        factors.append({'description': 'Resource shortage risk', 'severity': 'high'})
    return factors


def _heuristic_labels(text_lower: str, finance: Dict[str, Any], est_cost: float, duration: float) -> Dict[str, float]:
    labels = {
        'cost_overrun': 0.0,
        'schedule_delay': 0.0,
        'technical_challenges': 0.0,
        'regulatory_issues': 0.0,
        'environmental_impact': 0.0,
        'resource_shortage': 0.0,
    }
    # Financial
    if finance and (not finance.get('boq_found') or float(finance.get('unit_rate_coverage') or 0.0) < 0.5):
        labels['cost_overrun'] = 1.0
    # Budget mismatch heuristic if both present
    tot = float(finance.get('budget_total') or 0.0) if finance else 0.0
    if est_cost and tot:
        ratio = tot / max(est_cost, 1.0)
        if ratio > 1.25 or ratio < 0.5:
            labels['cost_overrun'] = 1.0
    # Schedule
    if duration > 24 or any(k in text_lower for k in ['delay', 'monsoon', 'rain', 'land acquisition']):
        labels['schedule_delay'] = 1.0
    # Technical
    if any(k in text_lower for k in ['geotechnical', 'slope', 'landslide', 'black cotton', 'expansive soil', 'seismic']):
        labels['technical_challenges'] = 1.0
    # Regulatory
    if ('regulatory' in text_lower or 'compliance' in text_lower) and not any(k in text_lower for k in ['permit', 'license', 'licence', 'clearance', 'approval', 'consent']):
        labels['regulatory_issues'] = 1.0
    # Environmental
    if ('environment' in text_lower or 'environmental' in text_lower) and not any(k in text_lower for k in ['eia', 'impact assessment']):
        labels['environmental_impact'] = 1.0
    # Resource
    if any(k in text_lower for k in ['shortage', 'scarcity', 'unavailability', 'labour shortage', 'material shortage']):
        labels['resource_shortage'] = 1.0
    return labels


def fetch_documents(limit: int = 1000) -> List[Dict[str, Any]]:
    if MongoClient is None:
        raise RuntimeError('pymongo is required for dataset building')
    client = MongoClient(settings.MONGODB_URL)
    db = client[settings.MONGODB_DB]
    cursor = db.documents.find({}, projection={})
    docs = []
    for i, doc in enumerate(cursor):
        docs.append(doc)
        if limit and i + 1 >= limit:
            break
    return docs


def build_dataset(docs: List[Dict[str, Any]]) -> Tuple[List[Dict[str, Any]], Dict[str, List[float]]]:
    X: List[Dict[str, Any]] = []
    y: Dict[str, List[float]] = {
        'cost_overrun': [],
        'schedule_delay': [],
        'technical_challenges': [],
        'regulatory_issues': [],
        'environmental_impact': [],
        'resource_shortage': [],
    }

    fin = FinanceService()

    for d in docs:
        extracted = d.get('extracted_info', {}) or {}
        text = extracted.get('text') or d.get('text') or ''
        text_lower = (text or '').lower()
        tables = extracted.get('tables', []) or []
        finance = fin.analyze_tables(tables)

        est_cost = float(d.get('estimated_cost') or 0.0)
        if est_cost <= 0.0:
            # attempt to extract from text (very rough)
            est_cost = _num_from_text(text)
        duration = float(d.get('project_duration') or 0.0)
        if duration <= 0.0:
            duration = _duration_from_text(text)

        # sections approximation (count headings)
        sections = {}
        for m in re.finditer(r"\n\s*(?:[A-Z][\w\s]{3,40})\s*\n", text):
            hdr = m.group(0).strip().strip('\n')
            sections[hdr[:40]] = '...'

        risk_factors = _make_risk_factors(text_lower, finance)

        X.append({
            'project_description': text[:3000],
            'total_cost': est_cost,
            'duration_months': duration,
            'sections': sections,
            'risk_factors': risk_factors,
            'project_type': d.get('project_type') or '',
        })

        labels = _heuristic_labels(text_lower, finance, est_cost, duration)
        for k in y.keys():
            y[k].append(float(labels.get(k) or 0.0))

    return X, y
