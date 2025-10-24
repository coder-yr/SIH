"""
PDF processor utilities for full-text and table extraction.

Design goals:
- Prefer free/open-source libs with graceful optional fallbacks.
- Avoid hard dependencies: import Camelot/Tabula only if present.
- Normalize table outputs for downstream processing (CSV/JSON export-ready).
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple
import logging
import os

logger = logging.getLogger(__name__)


def _normalize_table_from_dataframe(
    df,
    page: Optional[int],
    engine: str,
    table_index: int,
) -> Dict[str, Any]:
    """
    Normalize a pandas DataFrame into a generic table structure.
    Heuristic: if first row looks like a header (mostly non-numeric), use it as columns.
    Otherwise, keep default columns and treat all rows as data.
    """
    try:
        import pandas as pd  # type: ignore
    except Exception:
        pd = None  # type: ignore

    columns: List[str] = []
    rows: List[List[str]] = []

    if df is None:
        return {
            "page": page,
            "columns": columns,
            "rows": rows,
            "table_index": table_index,
            "extraction_engine": engine,
        }

    # Ensure DataFrame
    try:
        if pd is not None and not isinstance(df, pd.DataFrame):
            df = pd.DataFrame(df)
    except Exception:
        pass

    try:
        # Convert to strings, fill NaNs
        df = df.fillna("")
    except Exception:
        pass

    # Heuristic header detection
    try:
        header_candidates = df.iloc[0].astype(str).tolist() if len(df.index) > 0 else []
        non_numeric_count = sum(1 for v in header_candidates if not str(v).replace(".", "", 1).isdigit())
        use_header = len(header_candidates) > 0 and non_numeric_count >= max(1, len(header_candidates) // 2)
    except Exception:
        use_header = False
        header_candidates = []

    if use_header:
        columns = [str(c).strip() for c in header_candidates]
        data_df = df.iloc[1:]
    else:
        columns = [str(c) for c in getattr(df, "columns", [])]
        data_df = df

    try:
        for _, row in data_df.iterrows():
            rows.append([str(v).strip() for v in row.tolist()])
    except Exception:
        # Fallback if iterrows fails
        try:
            values = getattr(df, "values", [])
            for r in values:
                rows.append([str(v).strip() for v in list(r)])
        except Exception:
            rows = []

    return {
        "page": page,
        "columns": columns,
        "rows": rows,
        "table_index": table_index,
        "extraction_engine": engine,
    }


def _extract_text_pdfplumber(file_path: str) -> Tuple[str, int, Dict[str, Any], List[Dict[str, Any]]]:
    text = ""
    page_count = 0
    metadata: Dict[str, Any] = {}
    pages: List[Dict[str, Any]] = []
    import pdfplumber  # type: ignore

    with pdfplumber.open(file_path) as pdf:
        page_count = len(pdf.pages)
        metadata = pdf.metadata or {}
        offset = 0
        for idx, page in enumerate(pdf.pages, start=1):
            try:
                page_text = page.extract_text() or ""
            except Exception:
                page_text = ""
            start = offset
            # +1 newline appended below
            end = start + len(page_text) + 1
            text += (page_text + "\n")
            pages.append({
                "index": idx,
                "char_start": start,
                "char_end": end,
                "text": page_text,
            })
            offset = end

    return text, page_count, metadata, pages


def _extract_text_pypdf(file_path: str) -> Tuple[str, int, Dict[str, Any], List[Dict[str, Any]]]:
    from pypdf import PdfReader  # type: ignore

    reader = PdfReader(file_path)
    text_parts: List[str] = []
    pages: List[Dict[str, Any]] = []
    offset = 0
    for i, page in enumerate(reader.pages, start=1):
        try:
            ptxt = page.extract_text() or ""
        except Exception:
            ptxt = ""
        start = offset
        end = start + len(ptxt)
        text_parts.append(ptxt)
        pages.append({
            "index": i,
            "char_start": start,
            "char_end": end,
            "text": ptxt,
        })
        offset = end + 1  # account for newline join
    text = "\n".join(text_parts)
    page_count = len(reader.pages)
    metadata = reader.metadata or {}
    return text, page_count, metadata, pages


def _extract_tables_camelot(file_path: str) -> List[Dict[str, Any]]:
    tables_out: List[Dict[str, Any]] = []
    try:
        import camelot  # type: ignore
    except Exception as e:
        logger.debug(f"Camelot not available: {e}")
        return tables_out

    def collect_tables(flavor: str) -> None:
        try:
            tlist = camelot.read_pdf(file_path, pages="all", flavor=flavor)
            for idx, t in enumerate(tlist):
                try:
                    df = t.df
                    page_num = None
                    try:
                        page_num = int(getattr(t, "page", None) or t.parsing_report.get("page", None))
                    except Exception:
                        page_num = None
                    tables_out.append(
                        _normalize_table_from_dataframe(df, page=page_num, engine=f"camelot-{flavor}", table_index=len(tables_out))
                    )
                except Exception:
                    continue
        except Exception as e:
            logger.debug(f"Camelot {flavor} extraction failed: {e}")

    # Try lattice then stream
    collect_tables("lattice")
    collect_tables("stream")
    return tables_out


def _extract_tables_tabula(file_path: str) -> List[Dict[str, Any]]:
    tables_out: List[Dict[str, Any]] = []
    try:
        from tabula import read_pdf  # type: ignore
    except Exception as e:
        logger.debug(f"Tabula not available: {e}")
        return tables_out

    try:
        dfs = read_pdf(file_path, pages="all", multiple_tables=True)
        for df in dfs or []:
            tables_out.append(
                _normalize_table_from_dataframe(df, page=None, engine="tabula", table_index=len(tables_out))
            )
    except Exception as e:
        logger.debug(f"Tabula extraction failed: {e}")

    return tables_out


def _extract_tables_pdfplumber(file_path: str) -> List[Dict[str, Any]]:
    tables_out: List[Dict[str, Any]] = []
    try:
        import pdfplumber  # type: ignore
    except Exception as e:
        logger.debug(f"pdfplumber not available for table extraction: {e}")
        return tables_out

    try:
        with pdfplumber.open(file_path) as pdf:
            for p_idx, page in enumerate(pdf.pages, start=1):
                try:
                    raw_tables = page.extract_tables() or []
                except Exception:
                    raw_tables = []
                for tbl in raw_tables:
                    # pdfplumber returns list of rows (list of cells)
                    try:
                        columns = [str(c).strip() for c in (tbl[0] or [])]
                        data_rows = [
                            [str(c).strip() for c in (r or [])]
                            for r in (tbl[1:] if len(tbl) > 1 else [])
                        ]
                    except Exception:
                        columns = []
                        data_rows = []
                    tables_out.append(
                        {
                            "page": p_idx,
                            "columns": columns,
                            "rows": data_rows,
                            "table_index": len(tables_out),
                            "extraction_engine": "pdfplumber",
                        }
                    )
    except Exception as e:
        logger.debug(f"pdfplumber table extraction failed: {e}")

    return tables_out


def extract_text_and_tables(file_path: str) -> Dict[str, Any]:
    """
    Extract full text from all pages and attempt to extract tables with multiple engines.
    Returns a dictionary with keys: text, page_count, metadata, tables, extraction_method(s).
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(file_path)

    errors: List[str] = []
    warnings: List[str] = []

    # Text extraction
    text: str = ""
    page_count: int = 0
    metadata: Dict[str, Any] = {}
    text_engine = None

    try:
        text, page_count, metadata, pages = _extract_text_pdfplumber(file_path)
        text_engine = "pdfplumber"
    except Exception as e1:
        warnings.append(f"pdfplumber text failed: {e1}")
        try:
            text, page_count, metadata, pages = _extract_text_pypdf(file_path)
            text_engine = "pypdf"
        except Exception as e2:
            errors.append(f"pypdf text failed: {e2}")
            text = ""
            page_count = 0
            metadata = {}
            pages = []

    # Table extraction (try multiple engines)
    tables: List[Dict[str, Any]] = []
    try:
        tables = _extract_tables_camelot(file_path)
        if tables:
            table_engine = "camelot"
        else:
            raise RuntimeError("no tables via camelot")
    except Exception as e:
        warnings.append(f"camelot tables failed: {e}")
        try:
            tables = _extract_tables_tabula(file_path)
            if tables:
                table_engine = "tabula"
            else:
                raise RuntimeError("no tables via tabula")
        except Exception as e2:
            warnings.append(f"tabula tables failed: {e2}")
            try:
                tables = _extract_tables_pdfplumber(file_path)
                table_engine = "pdfplumber"
            except Exception as e3:
                warnings.append(f"pdfplumber tables failed: {e3}")
                table_engine = None
                tables = []

    return {
        "text": text or "",
        "page_count": page_count,
        "metadata": metadata or {},
        "tables": tables,
        "extraction_method": text_engine,
        "table_extraction_method": table_engine,
        "warnings": warnings,
        "errors": errors,
        "pages": pages,
    }

