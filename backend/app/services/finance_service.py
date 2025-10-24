from typing import Any, Dict, List, Optional, Tuple
import re

class FinanceService:
    def __init__(self) -> None:
        pass

    def analyze_tables(self, tables: List[Dict[str, Any]]) -> Dict[str, Any]:
        if not tables:
            return {
                "boq_found": False,
                "boq_tables": [],
                "unit_rate_coverage": 0.0,
                "budget_total": 0.0,
                "budget_tables": [],
            }

        boq_tables = []
        budget_tables = []
        unit_rate_hits = 0
        unit_rate_rows = 0
        budget_total = 0.0

        for idx, tbl in enumerate(tables):
            cols = [c.strip().lower() for c in (tbl.get("columns") or [])]
            rows = tbl.get("rows") or []
            page = tbl.get("page")

            is_boq = self._is_boq_header(cols)
            is_budget = self._is_budget_header(cols)

            if is_boq:
                boq_tables.append({"index": idx, "page": page})
                ur_cov, amt_sum = self._unit_rate_and_total(cols, rows)
                unit_rate_hits += ur_cov[0]
                unit_rate_rows += ur_cov[1]
                budget_total += amt_sum
            elif is_budget:
                budget_tables.append({"index": idx, "page": page})
                _, amt_sum = self._unit_rate_and_total(cols, rows)
                budget_total += amt_sum

        unit_rate_coverage = (unit_rate_hits / unit_rate_rows) if unit_rate_rows > 0 else 0.0

        return {
            "boq_found": len(boq_tables) > 0,
            "boq_tables": boq_tables,
            "unit_rate_coverage": float(min(1.0, max(0.0, unit_rate_coverage))),
            "budget_total": float(budget_total),
            "budget_tables": budget_tables,
        }

    def _is_boq_header(self, cols: List[str]) -> bool:
        if not cols:
            return False
        joined = "|".join(cols)
        has_item = any(k in joined for k in ["item", "description", "particulars", "work description"])
        has_qty = any(k in joined for k in ["qty", "quantity"])
        has_rate = any(k in joined for k in ["rate", "unit rate", "per unit"])
        has_amt = any(k in joined for k in ["amount", "amt", "total"]) 
        return (has_item and has_qty and has_rate and has_amt)

    def _is_budget_header(self, cols: List[str]) -> bool:
        if not cols:
            return False
        joined = "|".join(cols)
        has_head = any(k in joined for k in ["head", "component", "category", "cost head"])
        has_amt = any(k in joined for k in ["amount", "cost", "expenditure", "budget"]) 
        return has_head and has_amt

    def _unit_rate_and_total(self, cols: List[str], rows: List[List[str]]) -> Tuple[Tuple[int, int], float]:
        qty_idx = self._first_index(cols, ["qty", "quantity"]) 
        rate_idx = self._first_index(cols, ["rate", "unit rate", "per unit"]) 
        amt_idx = self._first_index(cols, ["amount", "amt", "total"]) 

        hit = 0
        total = 0
        denom = 0

        for r in rows:
            if not isinstance(r, list) or len(r) == 0:
                continue
            q_ok = self._as_float(r[qty_idx]) if (qty_idx is not None and qty_idx < len(r)) else None
            rt_ok = self._as_float(r[rate_idx]) if (rate_idx is not None and rate_idx < len(r)) else None
            amt_ok = self._as_float(r[amt_idx]) if (amt_idx is not None and amt_idx < len(r)) else None

            if (q_ok is not None) or (rt_ok is not None):
                denom += 1
                if (q_ok is not None) and (rt_ok is not None):
                    hit += 1
            if amt_ok is not None:
                total += amt_ok

        return (hit, denom), total

    def _first_index(self, cols: List[str], keys: List[str]) -> Optional[int]:
        for i, c in enumerate(cols):
            for k in keys:
                if k in c:
                    return i
        return None

    def _as_float(self, val: Any) -> Optional[float]:
        if val is None:
            return None
        s = str(val)
        s = s.replace(",", "").replace("₹", "").replace("INR", "").strip()
        m = re.search(r"-?\d+(?:\.\d+)?", s)
        if not m:
            return None
        try:
            return float(m.group(0))
        except Exception:
            return None

    def pages_with_keywords(self, pages: List[Dict[str, Any]], keywords: List[str]) -> List[int]:
        if not pages:
            return []
        out: List[int] = []
        for pg in pages:
            txt = (pg.get("text") or "").lower()
            if any(k.lower() in txt for k in keywords):
                idx = int(pg.get("index") or 0)
                if idx not in out:
                    out.append(idx)
        return out
