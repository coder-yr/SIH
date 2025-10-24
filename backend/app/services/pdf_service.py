"""
PDFService: extract basic information from PDF files.
"""
from typing import Dict, Any, Optional
import logging
import os
from app.utils.pdf_processor import extract_text_and_tables

logger = logging.getLogger(__name__)

def _safe_text_preview(text: str, limit: int = 400) -> str:
    return text[:limit]


class PDFService:
    async def extract_basic_info(self, file_path: str) -> Dict[str, Any]:
        """
        Extract basic info: page_count, text_preview, metadata.
        Uses pdfplumber when available, falls back to pypdf.
        Returns an info dictionary with extraction results.
        """
        info: Dict[str, Any] = {
            "page_count": 0,
            "text_preview": "",
            "metadata": {},
            "extraction_method": None,
        }

        # Lazy imports to avoid hard deps in environments without these libs
        text_content = ""
        page_count = 0
        metadata = {}

        # First attempt: pdfplumber (better text extraction)
        try:
            import pdfplumber  # type: ignore
            with pdfplumber.open(file_path) as pdf:
                page_count = len(pdf.pages)
                metadata = pdf.metadata
                # Extract the first page text as preview if available
                if page_count > 0:
                    first_page = pdf.pages[0]
                    text_content = first_page.extract_text() or ""
                info["extraction_method"] = "pdfplumber"
                logger.info(f"Successfully extracted PDF using pdfplumber: {os.path.basename(file_path)}")
        except Exception as e:
            # Fallback to pypdf (more widely compatible)
            logger.warning(f"pdfplumber extraction failed: {str(e)}, trying pypdf")
            try:
                # Use newer pypdf library instead of deprecated PyPDF2
                from pypdf import PdfReader
                reader = PdfReader(file_path)
                page_count = len(reader.pages)
                metadata = reader.metadata
                if page_count > 0:
                    first_page = reader.pages[0]
                    text_content = first_page.extract_text() or ""
                info["extraction_method"] = "pypdf"
                logger.info(f"Successfully extracted PDF using pypdf: {os.path.basename(file_path)}")
            except Exception as e:
                # Leave defaults (0 pages, empty preview)
                logger.error(f"All PDF extraction methods failed for {os.path.basename(file_path)}: {str(e)}")
                info["extraction_error"] = str(e)
                pass

        info["page_count"] = page_count
        info["text_preview"] = _safe_text_preview(text_content)
        info["metadata"] = metadata or {}
        return info

    async def extract_full_info(self, file_path: str) -> Dict[str, Any]:
        """
        Extract full-text and tables from the PDF using optional engines.
        Returns:
            Dict with keys: text, text_preview, page_count, metadata, tables,
            extraction_method, table_extraction_method, warnings, errors
        """
        try:
            result = extract_text_and_tables(file_path)
        except Exception as e:
            logger.error(f"Full PDF extraction failed for {os.path.basename(file_path)}: {e}")
            # Fallback to basic info when full extraction fails
            basic = await self.extract_basic_info(file_path)
            return {
                "text": "",
                "text_preview": basic.get("text_preview", ""),
                "page_count": basic.get("page_count", 0),
                "metadata": basic.get("metadata", {}),
                "tables": [],
                "extraction_method": basic.get("extraction_method"),
                "table_extraction_method": None,
                "warnings": ["full extraction failed; returned basic info"],
                "errors": [str(e)],
            }

        # Attach preview and return
        result["text_preview"] = _safe_text_preview(result.get("text", ""))
        return result
