"""
Enhanced DPR Parser for MDoNER Project Reports
Extracts and validates key sections from Detailed Project Reports
"""
import re
from typing import Dict, List, Optional
from dataclasses import dataclass
import logging

logger = logging.getLogger(__name__)

@dataclass
class DPRExtractedData:
    """Structured data extracted from DPR"""
    project_title: str = ""
    project_type: str = ""
    location: str = ""
    total_cost: float = 0.0
    duration_months: int = 0
    start_date: str = ""
    end_date: str = ""
    key_resources: Dict[str, int] = None  # e.g., {"labor": 10, "equipment": 5}
    sections: Dict[str, str] = None  # Raw section content
    risk_factors: List[Dict] = None

class EnhancedDPRParser:
    """Enhanced parser for MDoNER DPR documents"""
    
    # Common section headers in DPRs
    SECTION_HEADERS = [
        ("executive summary|summary", "executive_summary"),
        ("project background|introduction", "introduction"),
        ("project description|project overview", "project_description"),
        ("scope of work|scope", "scope"),
        ("methodology|implementation plan", "methodology"),
        ("budget|financial|cost estimate", "budget"),
        ("timeline|schedule|implementation schedule", "timeline"),
        ("risk analysis|risk assessment", "risk_analysis"),
        ("environmental impact", "environmental_impact"),
        ("conclusion|recommendation", "conclusion")
    ]

    def __init__(self):
        self.data = DPRExtractedData()
        self.data.sections = {}
        self.data.risk_factors = []
        self.data.key_resources = {}

    def parse_text(self, text: str) -> DPRExtractedData:
        """Main method to parse DPR text"""
        try:
            # Normalize text for easier parsing
            text = self._normalize_text(text)
            
            # Extract sections first
            self._extract_sections(text)
            
            # Extract structured data from sections
            if "project_description" in self.data.sections:
                self._extract_project_info(self.data.sections["project_description"])
            
            if "budget" in self.data.sections:
                self._extract_budget(self.data.sections["budget"])
            
            if "timeline" in self.data.sections:
                self._extract_timeline(self.data.sections["timeline"])
            
            if "risk_analysis" in self.data.sections:
                self._extract_risks(self.data.sections["risk_analysis"])
            
            return self.data
            
        except Exception as e:
            logger.error(f"Error parsing DPR: {str(e)}", exc_info=True)
            return self.data

    def _normalize_text(self, text: str) -> str:
        """Normalize text for consistent parsing"""
        # Convert to lowercase and normalize whitespace
        text = ' '.join(text.lower().split())
        # Remove special characters except those needed for section detection
        text = re.sub(r'[^\w\s\-\:\n]', ' ', text)
        return text

    def _extract_sections(self, text: str):
        """Split text into sections based on common headers"""
        # Find all section headers and their positions
        section_markers = []
        for pattern, section_id in self.SECTION_HEADERS:
            for match in re.finditer(rf'(?:^|\n)\s*({pattern})\s*[\n:]', text):
                section_markers.append((match.start(1), match.end(1), section_id))
        
        # Sort sections by their position in the document
        section_markers.sort()
        
        # Extract section contents
        for i, (start, end, section_id) in enumerate(section_markers):
            next_start = section_markers[i+1][0] if i+1 < len(section_markers) else len(text)
            self.data.sections[section_id] = text[end:next_start].strip()

    def _extract_project_info(self, text: str):
        """Extract project metadata from project description"""
        # Extract project title (first line or after "project title:")
        title_match = re.search(r'project[\s\-]?title[\s\-:]+([^\n]+)', text)
        if title_match:
            self.data.project_title = title_match.group(1).strip()
        
        # Extract project type (e.g., infrastructure, healthcare, education)
        type_match = re.search(r'project[\s\-]?type[\s\-:]+([^\n]+)', text)
        if type_match:
            self.data.project_type = type_match.group(1).strip()
        
        # Extract location (state/district)
        location_match = re.search(r'location[\s\-:]+([^\n]+)', text)
        if location_match:
            self.data.location = location_match.group(1).strip()

    def _extract_budget(self, text: str):
        """Extract budget information"""
        # Look for total cost (in INR)
        cost_matches = re.findall(
            r'(?:total[\s\-]?(?:project[\s\-]?)?cost|budget)[\s\-:]*[\w\s]*?(?:rs\.?|inr)[\s\-:]*([\d,.]+)',
            text
        )
        if cost_matches:
            try:
                self.data.total_cost = float(cost_matches[0].replace(',', ''))
            except (ValueError, IndexError):
                pass

    def _extract_timeline(self, text: str):
        """Extract project timeline"""
        # Extract duration (in months)
        duration_match = re.search(
            r'(?:duration|project[\s\-]?period)[\s\-:]*[\w\s]*(\d+)[\s\-]*(?:months?|years?)',
            text
        )
        if duration_match:
            try:
                self.data.duration_months = int(duration_match.group(1))
                # If years, convert to months
                if 'year' in duration_match.group(0).lower():
                    self.data.duration_months *= 12
            except (ValueError, IndexError):
                pass

    def _extract_risks(self, text: str):
        """Extract identified risks and mitigation strategies"""
        # Simple pattern matching for risk factors
        risk_patterns = [
            (r'(?:risk|challenge)s?[\s\-]*(?:and|or)[\s\-]*(?:mitigation|solution)', self._parse_risk_section),
            (r'risk[\s\-]*(?:assessment|analysis)', self._parse_risk_table)
        ]
        
        for pattern, parser in risk_patterns:
            if re.search(pattern, text, re.IGNORECASE):
                parser(text)
                break

    def _parse_risk_section(self, text: str):
        """Parse risks from a structured section"""
        # Look for risk descriptions followed by mitigation
        risk_blocks = re.split(r'\n\s*\d+[\s\.]', text)
        for block in risk_blocks[1:]:  # Skip first split
            risk_match = re.search(r'([^\n]+?)(?:mitigation|solution)[\s\-:]+([^\n]+)', block, re.DOTALL)
            if risk_match:
                self.data.risk_factors.append({
                    'description': risk_match.group(1).strip(),
                    'mitigation': risk_match.group(2).strip(),
                    'severity': 'medium'  # Default, can be updated by risk model
                })

    def _parse_risk_table(self, text: str):
        """Parse risks from a table format"""
        # Simple table parsing - looks for risk and mitigation columns
        lines = text.split('\n')
        for i, line in enumerate(lines):
            if 'risk' in line.lower() and 'mitigation' in line.lower():
                # Found header row, check next rows for data
                for data_line in lines[i+1:i+10]:  # Check next 10 lines
                    parts = [p.strip() for p in re.split(r'\|', data_line) if p.strip()]
                    if len(parts) >= 2:  # At least risk and mitigation
                        self.data.risk_factors.append({
                            'description': parts[0],
                            'mitigation': parts[1],
                            'severity': parts[2] if len(parts) > 2 else 'medium'
                        })
                break
